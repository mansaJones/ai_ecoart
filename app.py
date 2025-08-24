# app.py

import os
from flask import Flask, render_template, request, jsonify
from data_collector import get_environmental_data
from art_mapper import map_environmental_to_art_rule_based
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__, static_folder='static', template_folder='static')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/get_art_parameters', methods=['POST'])
def get_art_parameters_endpoint():
    user_location_str = request.json.get('location', '')
    if not user_location_str:
        return jsonify({'error': 'Location not specified.'}), 400

    print(f"Received request for location: {user_location_str}")
    
    environmental_data = get_environmental_data(user_location_str)

    if environmental_data:
        art_parameters = map_environmental_to_art_rule_based(environmental_data)
        if art_parameters:
            return jsonify({
                'environmental_data': environmental_data,
                'art_parameters': art_parameters
            })
        else:
            return jsonify({'error': 'Failed to generate art parameters.'}), 500
    else:
        return jsonify({'error': 'Could not retrieve environmental data for that location.'}), 500

if __name__ == '__main__':
    app.run(debug=True)