# art_mapper.py

def map_environmental_to_art_rule_based(env_data):
    """
    Maps raw environmental data to normalized art parameters using rule-based logic.
    This function's output format is designed to be consistent with what an LLM (Ollama)
    would ideally provide in a future iteration.
    """
    # Define default art parameters. These also serve as fallbacks.
    art_parameters = {
        'hue': 120,          # HSB: 0-360 (e.g., green for default good conditions)
        'lineThickness': 2.0, # Float: 0.5 to 10.0
        'lineOpacity': 80,   # Integer: 10 to 100 (p5.js alpha expects 0-100 in HSB mode)
        'chaosFactor': 0.1,  # Float: 0.0 to 1.0
        'saturation': 80,    # Integer: 0 to 100
        'brightness': 80     # Integer: 0 to 100
    }

    # Extract environmental data with safe defaults
    temp = env_data.get('temperature', 20)
    humidity = env_data.get('humidity', 50)
    pm25 = env_data.get('pm2_5', 10)
    # wind_speed = env_data.get('wind_speed', 5) # Currently not used in p5.js sketch, but good to have

    print(f"Mapping data (rule-based): Temp={temp}°C, Humidity={humidity}%, PM2.5={pm25}")

    # --- Mapping Logic ---
    # 1. Temperature to Hue (HSB)
    # Map temperature from -10°C (blue) to 40°C (red)
    temp_norm = max(0, min(1, (temp + 10) / 50)) # Normalize -10 to 40 to 0-1
    art_parameters['hue'] = int(240 - temp_norm * 240) # 240 (blue) to 0 (red)

    # 2. Humidity to Line Thickness and Opacity
    # Map humidity from 0-100%
    humidity_norm = humidity / 100
    art_parameters['lineThickness'] = max(0.5, min(10.0, 0.5 + humidity_norm * 9.5)) # Range 0.5 to 10.0
    art_parameters['lineOpacity'] = int(max(10, min(100, 10 + humidity_norm * 90)))   # Range 10 to 100

    # 3. PM2.5 to Chaos Factor, Saturation, and Brightness
    # PM2.5 (Air Quality): Map from 0-150 µg/m³
    pm25_norm = max(0, min(1, pm25 / 150)) # Normalize 0-150 to 0-1
    art_parameters['chaosFactor'] = max(0.0, min(1.0, 0.0 + pm25_norm * 1.0)) # Range 0.0 to 1.0
    art_parameters['saturation'] = int(max(0, min(100, 100 - pm25_norm * 100))) # Range 0 to 100 (more pollution = less saturation)
    art_parameters['brightness'] = int(max(0, min(100, 100 - pm25_norm * 70)))  # Range 30 to 100 (more pollution = darker)

    # Ensure integer values where required by p5.js and correct ranges
    art_parameters['hue'] = art_parameters['hue'] % 360 # Wrap hue if it goes beyond 360
    art_parameters['lineOpacity'] = int(art_parameters['lineOpacity'])
    art_parameters['saturation'] = int(art_parameters['saturation'])
    art_parameters['brightness'] = int(art_parameters['brightness'])

    print(f"Calculated art parameters: {art_parameters}")
    return art_parameters

# For future Ollama integration:
# You would create a function like:
# def map_environmental_to_art_ollama(env_data, ollama_model_name='llama3'):
#    # ... (Ollama API call logic here, similar to what was discussed) ...
#    # This function would also return the same art_parameters dictionary format.
#    pass