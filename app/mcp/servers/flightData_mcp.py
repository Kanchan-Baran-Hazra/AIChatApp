import os
import json
import httpx
from ...core.config import Config

# Retrieve your Aviationstack API key from environment variables
AVIATIONSTACK_API_KEY = Config.AVIATIONSTACK_API_KEY

async def get_flight_details(flight_iata: str) -> str:
    """
    Fetch complete, raw real-time flight tracking data from Aviationstack for a given flight number.

    Args:
        flight_iata: The IATA flight number (e.g., 'EK570', 'AA100', '6E2021').
    """
    if not AVIATIONSTACK_API_KEY:
        return "Error: AVIATIONSTACK_API_KEY environment variable is not configured on the server."

    try:
        async with httpx.AsyncClient() as client:
            # Aviationstack's standard endpoint for active flights
            response = await client.get(
                "http://api.aviationstack.com/v1/flights",
                params={
                    "access_key": AVIATIONSTACK_API_KEY,
                    "flight_iata": flight_iata
                },
                timeout=15.0
            )
            
            response.raise_for_status()
            flight_payload = response.json()
            
            # Return the exact JSON structure formatted cleanly as a string
            return json.dumps(flight_payload, indent=2)

    except httpx.HTTPStatusError as e:
        try:
            error_data = e.response.json()
            error_msg = error_data.get("error", {}).get("message", "Unknown Aviationstack API error")
            return f"Aviationstack Error: {error_msg}"
        except Exception:
            return f"HTTP error occurred: {str(e)}"
            
    except Exception as e:
        return f"An error occurred while fetching flight details: {str(e)}"


# not working perfectly============================>
async def search_flights_by_route(dep_iata: str, arr_iata: str) -> str:
    """
    Search for scheduled flight routes between two cities using airport codes.

    Args:
        dep_iata: Departure airport IATA code (e.g., 'CCU' for Kolkata).
        arr_iata: Arrival airport IATA code (e.g., 'BOM' for Mumbai).
    """
    if not AVIATIONSTACK_API_KEY:
        return "Error: AVIATIONSTACK_API_KEY is not configured."

    try:
        async with httpx.AsyncClient() as client:
            # Using aviationstack's routes endpoint instead of flights
            response = await client.get(
                "http://api.aviationstack.com/v1/routes",
                params={
                    "access_key": AVIATIONSTACK_API_KEY,
                    "dep_iata": dep_iata,
                    "arr_iata": arr_iata
                },
                timeout=15.0
            )
            response.raise_for_status()
            return json.dumps(response.json(), indent=2)
            
    except Exception as e:
        return f"An error occurred while searching routes: {str(e)}"
# data=get_flight_details("EK570")

# print(data)