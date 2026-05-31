import pickle
import pandas as pd
from feature_extraction import extract_features

def verify_url(url):
    # Load the trained model
    with open("src/model.pkl", "rb") as f:
        model = pickle.load(f)
        
    # Extract features and format as a single-row DataFrame
    features = extract_features(url)
    features_df = pd.DataFrame([features])
    
    # Predict
    prediction = model.predict(features_df)[0]
    probability = model.predict_proba(features_df)[0][1]
    
    print(f"\nURL: {url}")
    print(f"Result: {'⚠️ PHISHING DETECTED' if prediction == 1 else '✅ SAFE WEBSITE'}")
    print(f"Confidence: {probability * 100:.2f}%")

if __name__ == "__main__":
    # Test a target malicious URL format
    verify_url("http://amaz0n-shopping-deals-now.top/login.php")