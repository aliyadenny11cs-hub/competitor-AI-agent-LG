import os
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel

load_dotenv()

from app.db import init_db, save_search, list_searches
from app.agents.graph import graph

app = FastAPI(title="Competitor Finder")

origins = [os.getenv("FRONTEND_ORIGIN", "http://localhost:5174")]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins + ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup():
    init_db()

class FindRequest(BaseModel):
    company: str

@app.get("/")
def root():
    return {"status": "ok", "message": "Competitor Finder API", "docs": "/docs"}

@app.get("/api/health")
def health():
    return {"status": "ok"}

@app.post("/api/find-competitors")
def find_competitors(req: FindRequest):
    company = req.company.strip()
    if not company:
        return {"error": "company is required"}
    try:
        result_state = graph.invoke({"company": company})
    except Exception as e:
        return {"error": str(e)}
    result = {
        "company": company,
        "company_info": result_state.get("company_info", ""),
        "industry": result_state.get("industry", ""),
        "products": result_state.get("products", ""),
        "competitors": result_state.get("competitors", []),
        "analysis": result_state.get("analysis", ""),
        "error": result_state.get("error"),
    }
    sid = save_search(company, result)
    result["search_id"] = sid
    return result

@app.get("/api/graph")
def graph_image():
    png = graph.get_graph().draw_mermaid_png()
    return Response(content=png, media_type="image/png")

@app.get("/api/graph/mermaid")
def graph_mermaid():
    return {"mermaid": graph.get_graph().draw_mermaid()}

@app.get("/api/history")
def history():
    return {"items": list_searches()}