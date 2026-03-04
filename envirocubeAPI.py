import geocoder
import openmeteo_requests
import requests_cache
from retry_requests import retry
import requests

def convert_to_fahrenheit(celsius):
    return (celsius * 9/5) + 32


# 1. Improved Location Function
def get_current_location():
    try:
        # Use ipapi.co (no API key needed for basic usage)
        g = geocoder.ip('me')
        lat, lon = g.latlng if g.latlng else (52.52, 13.41)
        
        # Check if we actually got valid numbers
        if isinstance(lat, (int, float)) and isinstance(lon, (int, float)):
            return lat, lon
    except Exception as e:
        print(f"Location detection failed: {e}")
    
    # Fallback to a default (e.g., Berlin) if detection fails
    return 52.52, 13.41

lat, lon = get_current_location()

# 2. Setup Client
cache_session = requests_cache.CachedSession('.cache', expire_after=3600)
retry_session = retry(cache_session, retries=5)
openmeteo = openmeteo_requests.Client(session=retry_session)

# 3. Request Data
url = "https://api.open-meteo.com/v1/forecast"
params = {
    "latitude": lat,
    "longitude": lon,
    "current": ["temperature_2m", "uv_index", "relative_humidity_2m", "precipitation"],
    "hourly": "uv_index",
    "forecast_days": 1,
}

try:
    responses = openmeteo.weather_api(url, params=params)
    
    if not responses:
        print("Error: No response received from the Weather API.")
    else:
        response = responses[0]
        current = response.Current()
        
        # Open-Meteo SDK stores variables in the order requested
        temp = current.Variables(0).Value()
        now_uv = current.Variables(1).Value()
        humidity = current.Variables(2).Value()
        precipitation = current.Variables(3).Value()

        print(f"Location: {lat}, {lon}")
        print(f"Current Temperature: {temp}°C ({convert_to_fahrenheit(temp)}°F)")
        print(f"Current UV Index: {now_uv}")
        print(f"Current Humidity: {humidity}%")
        print(f"Current Precipitation: {precipitation}mm")

except Exception as e:
    print(f"An error occurred while fetching weather: {e}")