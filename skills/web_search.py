"""
Skill: web_search
-----------------
Performs a web search and returns a list of results (title, URL, snippet).

In a real deployment, wire this to a search API such as:
  - Brave Search API  (https://brave.com/search/api/)
  - Tavily            (https://tavily.com/)
  - SerpAPI           (https://serpapi.com/)

This stub returns mock results so the framework runs end-to-end without
requiring an API key. Replace `_mock_search` with a real HTTP call.
"""

from __future__ import annotations

WEB_SEARCH_DEFINITION = {
    "name": "web_search",
    "description": (
        "Search the web for current information on a topic. "
        "Returns a list of results, each with a title, URL, and snippet."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "The search query to look up.",
            },
            "num_results": {
                "type": "integer",
                "description": "Number of results to return (default: 5, max: 10).",
                "default": 5,
            },
        },
        "required": ["query"],
    },
}


def web_search(query: str, num_results: int = 5) -> str:
    """
    Search the web and return formatted results.

    Replace the body of this function with a real API call when ready.
    Expected return format: a plain-text or JSON string the model can read.
    """
    # -----------------------------------------------------------------
    # STUB: Replace with a real search API call, e.g.:
    #
    #   import httpx
    #   resp = httpx.get(
    #       "https://api.search.brave.com/res/v1/web/search",
    #       headers={"Accept": "application/json", "X-Subscription-Token": API_KEY},
    #       params={"q": query, "count": num_results},
    #   )
    #   results = resp.json()["web"]["results"]
    #   return "\n\n".join(
    #       f"[{r['title']}]({r['url']})\n{r['description']}" for r in results
    #   )
    # -----------------------------------------------------------------

    mock_results = [
        {
            "title": f"Result {i + 1} for '{query}'",
            "url": f"https://example.com/result-{i + 1}",
            "snippet": f"This is a placeholder result {i + 1}. Replace web_search() with a real API call.",
        }
        for i in range(min(num_results, 10))
    ]

    lines = []
    for r in mock_results:
        lines.append(f"**{r['title']}**\n{r['url']}\n{r['snippet']}")
    return "\n\n".join(lines)
