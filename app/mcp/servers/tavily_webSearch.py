# from .servers import mcp
from ...core.config import Config
from tavily import AsyncTavilyClient

tavily_client = AsyncTavilyClient(api_key=Config.TAVILY_API_KEY)

# 3. Define the Web Search Tool
# @mcp.tool()
async def tavily_web_search(query: str, depth: str = "basic") -> str:
    """
    Search the live web using Tavily to retrieve up-to-date real-time information.

    Args:
        query: The specific search terms or question to look up.
        depth: The search depth mode. Can be 'basic' or 'advanced'.
    """
    # Enforce safe defaults just in case Groq passes unexpected types
    search_depth = str(depth) if depth else "basic"
    try:
        # Perform the search
        response =await tavily_client.search(
            query=query, 
            search_depth=search_depth,
            max_results=5
        )
        
        # Format the results into a clean text block for the LLM chatbot
        results = []
        for result in response.get("results", []):
            results.append(
                f"Title: {result.get('title')}\n"
                # f"URL: {result.get('url')}\n"
                f"Snippet: {result.get('content')}\n"
                f"---"
            )
            
        if not results:
            return "No relevant web results found."
            
        return "\n\n".join(results)[:2000]  # Truncate to fit within token limits

    except Exception as e:
        return f"An error occurred during the web search: {str(e)}"