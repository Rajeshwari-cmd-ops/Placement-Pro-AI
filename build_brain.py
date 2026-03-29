import pandas as pd
import numpy as np
from sklearn.linear_model import LogisticRegression
import joblib
import os

print("🧠 Starting AI Brain Construction...")

# 1. Generate 1,000 rows of Realistic, "Noisy" Data
np.random.seed(42) # Keeps the random numbers consistent
n = 1000

cgpa = np.random.uniform(6.0, 10.0, n)
aptitude = np.random.uniform(40, 100, n)
technical = np.random.uniform(40, 100, n)
comm = np.random.uniform(4, 10, n)
internships = np.random.randint(0, 4, n)
projects = np.random.randint(1, 6, n)
certs = np.random.randint(0, 5, n)

# 2. Create a realistic "Readiness Score" with random human error
base_score = (cgpa * 10) + (aptitude * 0.2) + (technical * 0.3) + (comm * 2) + (internships * 5) + (projects * 3) + (certs * 2)

# Add random "interview day nerves" (noise) so the AI isn't 100% confident
noise = np.random.normal(0, 15, n) 
final_score = base_score + noise

# Top 50% get the job (1 = Placed, 0 = Not Placed)
threshold = np.percentile(final_score, 50)
placed = (final_score >= threshold).astype(int)

# Create the Dataset
df = pd.DataFrame({
    'CGPA': cgpa, 'Aptitude': aptitude, 'Technical': technical,
    'Communication': comm, 'Internships': internships,
    'Projects': projects, 'Certifications': certs, 'Placed': placed
})

# 3. Train the Logistic Regression Model
print("📊 Training the Logistic Regression Model...")
X = df.drop('Placed', axis=1)
y = df['Placed']

model = LogisticRegression(max_iter=1000)
model.fit(X, y)

# 4. Save the New, Smart Brain
os.makedirs('model', exist_ok=True)
joblib.dump(model, 'model/placement_model.pkl')

print("✅ SUCCESS: Realistic AI Brain built and saved to model/placement_model.pkl!")