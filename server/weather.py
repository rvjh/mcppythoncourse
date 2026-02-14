from typing import Any
import httpx
from mcp.server.fastmcp import FastMCP

## initialize FastMCP Server
mcp = FastMCP("weather")

# COnstants
NWS_API_BASE = "https://api.weather.gov"
USER_AGENT = "weather-mcp/1.0"

async def make_nws_request(url: str) -> dict[str, Any] | None:
    """Make a request to the NWS API and return the response"""
    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "application/json"
    }
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, headers=headers)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            mcp.logger.error(f"HTTP error: {e}")
            return None
        except Exception as e:
            mcp.logger.error(f"Error making request: {e}")
            return None

def format_alert(feature: dict)-> str:
    """Format an NWS alert feature into a string"""
    props = feature["properties"]
    return f"""
        Event: {props.get("event", "Unknown")}
        Area: {props.get("areaDesc", "Unknown")}
        Severity: {props.get("severity", "Unknown")}
        Description: {props.get("description", "No description")}
        Instructions: {props.get("instruction", "No instructions")}
        """

@mcp.tool()
async def get_alerts(state: str) -> str:
    """Get the latest weather alerts for a given state.
    
    Args:
        state: The two-letter state code (e.g. "CA", "NY")

    Returns:
        A string containing the latest weather alerts for the given state.
    """

    url = f"{NWS_API_BASE}/alerts/active/area/{state}"
    data = await make_nws_request(url)

    if not data or "features" not in data:
        return "No alerts found for the given state."
    if not data["features"]:
        return "No alerts found for the given state."
    alerts = [format_alert(feature) for feature in data["features"]]
    return "\n\n".join(alerts)


@mcp.resource("echo://{message}")
def echo_resource(message: str) -> str:
    """Echo a message"""
    return f"Resource echo: {message}"

