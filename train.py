import pandas as pd
import joblib
import os
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

def train_model():
    df = pd.read_csv("dataset/placement_data.csv")
    X = df.drop('Placed', axis=1)
    y = df['Placed']

    # Professional Pipeline: Scales data + Trains model together
    model = Pipeline([
        ('scaler', StandardScaler()),
        ('classifier', LogisticRegression())
    ])
    
    model.fit(X, y)
    os.makedirs("model", exist_ok=True)
    joblib.dump(model, "model/placement_model.pkl")
    print("✅ Step 2: AI Model Trained & Saved!")

if __name__ == "__main__":
    train_model()