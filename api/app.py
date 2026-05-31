import os
import sys
import socket
from urllib.parse import urlparse
from flask import Flask, request, jsonify
from flask_cors import CORS
import pickle
import pandas as pd

# Add src to python path so it can find feature_extraction
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))
from feature_extraction import extract_features

app = Flask(__name__)
CORS(app)  # Enables communication with Chrome Extension

# Load the trained machine learning brain
with open("src/model.pkl", "rb") as f:
    model = pickle.load(f)

def is_website_exist(url):
    """Checks if the domain actually exists on the internet using DNS lookup"""
    try:
        parsed_url = urlparse(url)
        hostname = parsed_url.hostname or parsed_url.path
        
        # Fallback if parsing keeps parts of the path
        if hostname and "/" in hostname:
            hostname = hostname.split("/")[0]
            
        if not hostname:
            return False
            
        # Try to resolve the domain to an IP address
        socket.gethostbyname(hostname)
        return True
    except (socket.gaierror, Exception):
        return False

@app.route('/predict', methods=['POST'])
def predict():
    data = request.get_json()
    if not data or 'url' not in data:
        return jsonify({'error': 'No URL provided'}), 400
        
    url = data['url']
    print(f"Incoming scan request for: {url}")
    
    # Ignore internal chrome system pages
    if url.startswith("chrome://") or url.startswith("about:"):
        return jsonify({
            'status': 'system_page',
            'message': 'System Page'
        })

    # Check if website exists
    if not is_website_exist(url):
        return jsonify({
            'status': 'no_website',
            'message': 'No Website Found'
        })

    # If it exists, extract features and use the machine learning model
    features = extract_features(url)
    features_df = pd.DataFrame([features])
    
    # Run prediction
    prediction = int(model.predict(features_df)[0])
    probabilities = model.predict_proba(features_df)[0]
    confidence = float(probabilities[prediction]) * 100
    
    status_label = 'phishing' if prediction == 1 else 'safe'
    
    return jsonify({
        'status': status_label,
        'confidence': f"{confidence:.2f}%"
    })

if __name__ == '__main__':
    app.run(port=5000, debug=True)