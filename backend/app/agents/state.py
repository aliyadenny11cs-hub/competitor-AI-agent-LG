from typing import TypedDict, List, Dict, Any

class CompetitorState(TypedDict, total=False):
    company: str
    company_info: str
    industry: str
    products: str
    search_results: List[Dict[str, Any]]
    competitors: List[Dict[str, Any]]
    analysis: str
    error: str