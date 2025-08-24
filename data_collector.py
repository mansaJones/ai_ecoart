# data_collector.py

import requests
import os
import math
from datetime import datetime
from dotenv import load_dotenv
from geopy.geocoders import Nominatim # <--- New import for geocoding

load_dotenv()

# --- Configuration ---
OPENWEATHER_API_KEY = os.getenv('OPENWEATHER_API_KEY')
PURPLEAIR_API_KEY = os.getenv('PURPLEAIR_API_KEY')

# Geocoder to convert city name to coordinates
geolocator = Nominatim(user_agent="ai-ecoart-app")

def haversine(lat1, lon1, lat2, lon2):
    """
    Calculates the distance between two points on Earth using the Haversine formula.
    """
    R = 6371 # Radius of Earth in kilometers
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])

    dlon = lon2 - lon1
    dlat = lat2 - lat1

    a = math.sin(dlat / 2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2)**2
    c = 2 * math.asin(math.sqrt(a))
    return R * c

def get_nearest_purple_air_sensor(lat, lon):
    """
    Finds the nearest PurpleAir sensor to the given lat/lon.
    This requires a PurpleAir API call to get all sensors in a bounding box.
    """
    # Define a bounding box around the location (e.g., a 1-degree box)
    # This is a good starting point for a general search
    min_lat, max_lat = lat - 0.5, lat + 0.5
    min_lon, max_lon = lon - 0.5, lon + 0.5

    base_url = "https://api.purpleair.com/v1/sensors/"
    headers = {"X-API-Key": PURPLEAIR_API_KEY}
    params = {
        'fields': 'latitude,longitude', # Only fetch coordinates
        'location_type': 0, # Outdoor sensors only
        'nwlng': min_lon, # Northwest Longitude
        'nwlat': max_lat, # Northwest Latitude
        'selng': max_lon, # Southeast Longitude
        'selat': min_lat, # Southeast Latitude
    }

    try:
        response = requests.get(base_url, headers=headers, params=params)
        response.raise_for_status()
        data = response.json()
        
        sensors = data.get('data', [])
        if not sensors:
            print("No PurpleAir sensors found in the bounding box.")
            return None

        # Find the sensor with the minimum distance
        min_distance = float('inf')
        nearest_sensor_id = None
        
        # 'fields' gives the order of data in 'data' list
        lat_index = data['fields'].index('latitude')
        lon_index = data['fields'].index('longitude')
        id_index = data['fields'].index('sensor_index')
        
        for sensor in sensors:
            sensor_lat = sensor[lat_index]
            sensor_lon = sensor[lon_index]
            distance = haversine(lat, lon, sensor_lat, sensor_lon)
            
            if distance < min_distance:
                min_distance = distance
                nearest_sensor_id = sensor[id_index]

        print(f"Nearest PurpleAir sensor found: {nearest_sensor_id} ({min_distance:.2f} km away)")
        return nearest_sensor_id

    except requests.exceptions.RequestException as e:
        print(f"Error fetching PurpleAir sensor list: {e}")
        return None

def get_weather_data(lat, lon):
    # ... (No change from previous version) ...
    # This function is unchanged, it just needs to be included.
    if not OPENWEATHER_API_KEY:
        print("Error: OpenWeatherMap API key not set.")
        return None
    base_url = "http://api.openweathermap.org/data/2.5/weather"
    params = {'lat': lat, 'lon': lon, 'appid': OPENWEATHER_API_KEY, 'units': 'metric'}
    try:
        response = requests.get(base_url, params=params)
        response.raise_for_status()
        data = response.json()
        weather_info = {
            'temperature': data['main']['temp'],
            'humidity': data['main']['humidity'],
            'wind_speed': data['wind']['speed'],
            'weather_description': data['weather'][0]['description'] if data.get('weather') else 'N/A'
        }
        print(f"Fetched OpenWeatherMap data: {weather_info}")
        return weather_info
    except requests.exceptions.RequestException as e:
        print(f"Error fetching OpenWeatherMap data: {e}")
        return None

def get_air_quality_data(sensor_index):
    # ... (No change from previous version) ...
    # This function is unchanged, it just needs to be included.
    if not PURPLEAIR_API_KEY:
        print("Error: PurpleAir API key not set.")
        return None
    base_url = f"https://api.purpleair.com/v1/sensors/{sensor_index}/"
    headers = {"X-API-Key": PURPLEAIR_API_KEY}
    params = {'fields': 'pm2.5_atm'}
    try:
        response = requests.get(base_url, headers=headers)
        response.raise_for_status()
        data = response.json()
        pm25 = data.get('sensor', {}).get('pm2.5_atm')
        if pm25 is None:
            print(f"Warning: PM2.5 data not found for sensor {sensor_index}. Full response: {data}")
            return None
        air_quality_info = {'pm2_5': float(pm25)}
        print(f"Fetched PurpleAir data: {air_quality_info}")
        return air_quality_info
    except requests.exceptions.RequestException as e:
        print(f"Error fetching PurpleAir data for sensor {sensor_index}: {e}")
        return None

def get_environmental_data(location_str):
    """
    Combines environmental data based on a user-provided location string.
    """
    try:
        location = geolocator.geocode(location_str)
        if not location:
            print(f"Could not geocode location: {location_str}")
            return None
        
        lat, lon = location.latitude, location.longitude
        
        weather_data = get_weather_data(lat, lon)
        sensor_index = get_nearest_purple_air_sensor(lat, lon)
        
        combined_data = {}
        if weather_data:
            combined_data.update(weather_data)
        if sensor_index:
            air_quality_data = get_air_quality_data(sensor_index)
            if air_quality_data:
                combined_data.update(air_quality_data)
        
        combined_data['timestamp'] = datetime.now().isoformat()
        return combined_data

    except Exception as e:
        print(f"An error occurred during data fetching for {location_str}: {e}")
        return None