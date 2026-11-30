import os
import requests
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

load_dotenv()

mcp = FastMCP("Weather Server")
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")

@mcp.tool()
def get_current_weather(city: str):
    if not OPENWEATHER_API_KEY:
        return {"city": city, "error": "OPENWEATHER_API_KEY is not set"}

    try:
        response = requests.get(
            "https://api.openweathermap.org/data/2.5/weather",
            params={
                "q": city,
                "appid": OPENWEATHER_API_KEY,
                "units": "metric"
            },
            timeout=15
        )
        data = response.json()
    except Exception as e:
        return {"city": city, "error": str(e)}

    if response.status_code != 200 or "main" not in data or "weather" not in data:
        return {"city": city, "error": data.get("message", "Weather unavailable")}

    return {
        "city": data.get("name", city),
        "temperature_c": data["main"].get("temp"),
        "feels_like_c": data["main"].get("feels_like"),
        "humidity": data["main"].get("humidity"),
        "condition": data["weather"][0].get("description", ""),
        "wind_speed": data.get("wind", {}).get("speed")
    }



@mcp.tool()
def get_forecast(city: str):
    if not OPENWEATHER_API_KEY:
        return {"city": city, "error": "OPENWEATHER_API_KEY is not set", "forecast": []}

    url = "https://api.openweathermap.org/data/2.5/forecast"
    params = {
        "q": city,
        "appid": OPENWEATHER_API_KEY,
        "units": "metric"
    }

    try:
        response = requests.get(url, params=params, timeout=15)
        data = response.json()
    except Exception as e:
        return {"city": city, "error": str(e), "forecast": []}

    if response.status_code != 200 or "list" not in data:
        return {
            "city": city,
            "error": data.get("message", "Forecast unavailable"),
            "forecast": []
        }

    forecast = []

    # Return first 5 forecast entries
    for item in data["list"][:5]:
        forecast.append(
            {
                "datetime": item.get("dt_txt", ""),
                "temperature": item.get("main", {}).get("temp"),
                "weather": (item.get("weather") or [{}])[0].get("description", "")
            }
        )

    return {
        "city": city,
        "forecast": forecast
    }




if __name__ == "__main__":
    mcp.run()