import os
import json
import httpx
from ...core.config import Config

# Retrieve the API key from environment variables
WEATHER_API_KEY = Config.WEATHER_API_KEY

async def get_weather_data(location: str) -> str:
    """
    Fetch complete, raw current weather payload from weatherapi.com for a given location.

    Args:
        location: The city name, zip code, or coordinates (e.g., 'Kolkata', 'London').
    """
    try:
        # Use an async client to fetch the weather data
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "http://api.weatherapi.com/v1/current.json",
                params={
                    "key": WEATHER_API_KEY,
                    "q": location,
                    "aqi": "no"  # Change to "yes" if you want air quality indexes included
                },
                timeout=10.0
            )
            
            # Check if the HTTP request was successful
            response.raise_for_status()
            
            # Extract the raw JSON dictionary
            weather_payload = response.json()
            
            # Return the exact JSON structure formatted cleanly as a string
            return json.dumps(weather_payload, indent=2)

    except httpx.HTTPStatusError as e:
        # Capture specific API error messages from WeatherAPI if available
        try:
            error_data = e.response.json()
            error_msg = error_data.get("error", {}).get("message", "Unknown API error")
            return f"WeatherAPI Error: {error_msg}"
        except Exception:
            return f"HTTP error occurred: {str(e)}"
            
    except Exception as e:
        return f"An error occurred while fetching weather data: {str(e)}"