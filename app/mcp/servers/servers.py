import os
from mcp.server.fastmcp import FastMCP
# Inside E:\1Altimade_chatbot\app\mcp\servers\servers.py
import sys
import asyncio
from .tavily_webSearch import tavily_web_search
from .weather_mcp import get_weather_data
from .flightData_mcp import get_flight_details,search_flights_by_route
from .calculator_mcp import calculate_expression
from .email_mcp import send_email
from .currentTime_mcp import get_exact_time
from .sqLiteExicute_mcp import execute_sql_query


mcp=FastMCP()

mcp.tool()(tavily_web_search)
mcp.tool()(get_weather_data)
mcp.tool()(get_flight_details)
mcp.tool()(search_flights_by_route)     #not working perfectly============================>
mcp.tool()(calculate_expression)      
mcp.tool()(send_email)
mcp.tool()(get_exact_time)
mcp.tool()(execute_sql_query)

if __name__=="__main__":
    # FIX: Force the server to use SelectorEventLoop on Windows
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    # Run using the default stdio transport protocol required by MCP hosts
    mcp.run(
        transport="streamable-http"
    )