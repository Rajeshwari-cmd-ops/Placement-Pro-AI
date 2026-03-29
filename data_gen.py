import pandas as pd
import numpy as np
import os

os.makedirs("dataset", exist_ok=True)

def generate_professional_data():
    n = 1000 
    cgpa = np.random.uniform(6.0, 9.8, n)
    aptitude = np.random.randint(50, 100, n)
    technical = np.random.randint(40, 100, n)
    comm = np.random.randint(3, 10, n)
    internships = np.random.randint(0, 3, n)
    projects = np.random.randint(1, 6, n)
    certs = np.random.randint(0, 5, n)

    # Professional Logic: A mix of skills determines placement
    score = (cgpa * 10) + (technical * 0.5) + (aptitude * 0.3) + (internships * 10) + (comm * 2)
    placed = [1 if s > 125 else 0 for s in score]

    df = pd.DataFrame({
        'CGPA': np.round(cgpa, 2), 'Aptitude': aptitude, 'Technical': technical,
        'Communication': comm, 'Internships': internships, 'Projects': projects,
        'Certifications': certs, 'Placed': placed
    })
    df.to_csv("dataset/placement_data.csv", index=False)
    print("✅ Step 1: Professional Dataset Created!")

if __name__ == "__main__":
    generate_professional_data()