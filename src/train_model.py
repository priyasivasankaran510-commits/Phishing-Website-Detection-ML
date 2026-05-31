import os
import pandas as pd
import pickle
from xgboost import XGBClassifier
from feature_extraction import extract_features

def main():
    print("Loading dataset...")
    df = pd.read_csv("data/dataset.csv")
    
    # Standardize column names to lowercase
    df.columns = [col.lower().strip() for col in df.columns]
    print(f"Detected columns in CSV: {list(df.columns)}")
    
    url_col = 'url'
    status_col = 'status'
    
    print(f"Using '{url_col}' for websites and '{status_col}' for labels.")
    
    # --- HARDCODED ROBUST LABEL CONVERSION ---
    print("Converting text labels ('legitimate'/'phishing') directly into 0 and 1...")
    
    # Force clean strings: trim whitespace and lower case everything
    df[status_col] = df[status_col].astype(str).str.lower().str.strip()
    
    # Explicitly map text values to numerical categories
    mapping = {'legitimate': 0, 'phishing': 1}
    df[status_col] = df[status_col].map(mapping)
    
    # Check if there are any unmapped NaN values left over
    if df[status_col].isnull().any():
        print("Warning: Some rows didn't match 'legitimate' or 'phishing'. Defaulting them to 0.")
        df[status_col] = df[status_col].fillna(0).astype(int)
    else:
        df[status_col] = df[status_col].astype(int)
        
    print(f"Unique values now in label column: {df[status_col].unique()}")

    print("Extracting features from dataset URLs (this may take a few seconds)...")
    feature_list = []
    for url in df[url_col]:
        feature_list.append(extract_features(str(url)))
        
    X = pd.DataFrame(feature_list)
    y = df[status_col]
    
    print("Training XGBoost Classifier on the 10,000+ dataset...")
    model = XGBClassifier(n_estimators=50, max_depth=3, random_state=42)
    model.fit(X, y)
    
    os.makedirs("src", exist_ok=True)
    with open("src/model.pkl", "wb") as f:
        pickle.dump(model, f)
        
    print("\n🎉 Success! Model trained perfectly on the big dataset and saved as 'src/model.pkl'.")

if __name__ == "__main__":
    main()