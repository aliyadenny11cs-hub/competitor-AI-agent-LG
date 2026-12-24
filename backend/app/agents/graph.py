from langgraph.graph import StateGraph, END

from app.agents.state import CompetitorState
from app.agents.nodes import research_company, discover_competitors, analyze_competitors

def build_graph():
    g = StateGraph(CompetitorState)
    g.add_node("research", research_company)
    g.add_node("discover", discover_competitors)
    g.add_node("analyze", analyze_competitors)
    g.set_entry_point("research")
    g.add_edge("research", "discover")
    g.add_edge("discover", "analyze")
    g.add_edge("analyze", END)
    return g.compile()

graph = build_graph()