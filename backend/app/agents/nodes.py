import json
import re
from langchain_core.messages import HumanMessage, SystemMessage

from app.llm import get_llm
from app.search import web_search
from app.agents.state import CompetitorState


def _extract_json(text: str):
    # try fenced block
    m = re.search(r"```(?:json)?\s*(.*?)```", text, re.S)
    if m:
        text = m.group(1)
    # find top-level JSON: prefer object if text starts with {, array if starts with [
    stripped = text.lstrip()
    if stripped.startswith("{"):
        pairs = [("{", "}")]
    elif stripped.startswith("["):
        pairs = [("[", "]")]
    else:
        pairs = [("{", "}"), ("[", "]")]
    for opener, closer in pairs + [("{", "}"), ("[", "]")]:
        i = text.find(opener)
        if i != -1:
            j = text.rfind(closer)
            if j != -1 and j > i:
                try:
                    return json.loads(text[i:j+1])
                except Exception:
                    pass
    try:
        return json.loads(text)
    except Exception:
        return None


def research_company(state: CompetitorState) -> CompetitorState:
    company = state["company"]
    results = web_search(f"{company} company overview", max_results=6)
    ctx = "\n".join(f"- {r.get('title')}: {r.get('snippet')} ({r.get('url')})" for r in results if "error" not in r)
    llm = get_llm()
    prompt = (
        f"You are a research agent. Using search results and your own knowledge about '{company}', "
        "summarize: industry, main products/services, and a short company description.\n"
        "Return ONLY a JSON object with keys: industry, products, description.\n\n"
        f"Search results:\n{ctx}"
    )
    try:
        resp = llm.invoke([HumanMessage(content=prompt)])
        data = _extract_json(resp.content)
        if isinstance(data, list):
            data = data[0] if data and isinstance(data[0], dict) else {}
        if not isinstance(data, dict):
            data = {}
    except Exception as e:
        return {"error": f"research failed: {e}", "search_results": results}
    return {
        "company_info": data.get("description", ""),
        "industry": data.get("industry", ""),
        "products": data.get("products", ""),
        "search_results": results,
    }


def discover_competitors(state: CompetitorState) -> CompetitorState:
    company = state["company"]
    industry = state.get("industry", "")
    products = state.get("products", "")
    results = web_search(f"{company} competitors alternatives", max_results=8)
    ctx = "\n".join(f"- {r.get('title')}: {r.get('snippet')} ({r.get('url')})" for r in results if "error" not in r)
    llm = get_llm()
    
    prompt = (
        f"You are a competitor discovery agent. List well-known direct competitors of '{company}' "
        f"in the '{industry}' industry (products: {products}).\n"
        "Use your own knowledge and any relevant search results. Return ONLY a JSON array of objects with keys: "
        "name, website, description. Include 5-8 competitors. No duplicates, exclude the company itself.\n\n"
        f"Search results:\n{ctx}"
    )
    try:
        resp = llm.invoke([HumanMessage(content=prompt)])
        data = _extract_json(resp.content)
        if not isinstance(data, list):
            data = []
    except Exception as e:
        return {"error": f"discovery failed: {e}"}
    comps = []
    for c in data:
        if isinstance(c, dict) and c.get("name"):
            comps.append({
                "name": c.get("name", ""),
                "website": c.get("website", ""),
                "description": c.get("description", ""),
            })
    return {"competitors": comps}


def analyze_competitors(state: CompetitorState) -> CompetitorState:
    company = state["company"]
    industry = state.get("industry", "")
    competitors = state.get("competitors", [])
    llm = get_llm()
    prompt = (
        f"You are an analysis agent. For company '{company}' ({industry}), "
        "score each competitor from 1-10 on how direct a competitor it is, "
        "and give a one-sentence reason.\n"
        "Return ONLY a JSON array of objects with keys: name, score, reason. "
        "Keep the same competitor names.\n\n"
        f"Competitors: {json.dumps(competitors)}"
    )
    try:
        resp = llm.invoke([HumanMessage(content=prompt)])
        data = _extract_json(resp.content)
        if not isinstance(data, list):
            data = []
    except Exception as e:
        return {"error": f"analysis failed: {e}"}
    # merge scores into competitors
    score_map = {d.get("name"): d for d in data if isinstance(d, dict)}
    merged = []
    for c in competitors:
        d = score_map.get(c["name"], {})
        merged.append({
            **c,
            "score": d.get("score", 5),
            "reason": d.get("reason", ""),
        })
    merged.sort(key=lambda x: x.get("score", 0), reverse=True)
    analysis_text = f"Found {len(merged)} competitors for {company} in {industry}."
    return {"competitors": merged, "analysis": analysis_text}