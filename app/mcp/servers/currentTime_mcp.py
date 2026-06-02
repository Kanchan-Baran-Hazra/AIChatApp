import json
from datetime import datetime
try:
    from zoneinfo import ZoneInfo  # Python 3.9+
except ImportError:
    from backports.zoneinfo import ZoneInfo  # Fallback for older versions

async def get_exact_time(timezone: str = "Asia/Kolkata") -> str:
    """
    Get the exact current date, time, day of the week, and timezone offsets.

    Args:
        timezone: A valid IANA timezone string (e.g., 'Asia/Kolkata', 'UTC', 'America/New_York'). Defaults to 'Asia/Kolkata'.
    """
    try:
        # Load the requested timezone
        tz = ZoneInfo(timezone)
        now = datetime.now(tz)
        
        # Build a highly precise, clean JSON response payload
        time_payload = {
            "requested_timezone": timezone,
            "current_time": now.strftime("%H:%M:%S"),
            "current_date": now.strftime("%Y-%m-%d"),
            "day_of_week": now.strftime("%A"),
            "iso_8601": now.isoformat(),
            "is_dst": bool(now.dst())  # Daylight Saving Time flag
        }
        
        return json.dumps(time_payload, indent=2)
        
    except Exception as e:
        # If the LLM passes an invalid timezone name, fallback gracefully
        return json.dumps({
            "error": f"Unknown or invalid timezone '{timezone}'. Please use valid IANA identifiers.",
            "hint": "Examples: 'UTC', 'Asia/Kolkata', 'America/New_York', 'Europe/London'."
        }, indent=2)