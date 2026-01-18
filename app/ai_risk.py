import numpy as np
from sklearn.linear_model import LogisticRegression
import random

# Dummy model - in real production you'd train/load a real model
model = LogisticRegression()
X_dummy = np.array([[1, 0.5], [2, 1.5], [0.5, 0.1], [10, 5]])
y_dummy = np.array([0, 0, 0, 1])
model.fit(X_dummy, y_dummy)

def calculate_risk_score(user_id: int, action: str) -> float:
    # Simulate features (in real app: from logs, frequency, IP anomaly, etc.)
    access_freq = random.uniform(0.1, 10)
    anomaly = random.uniform(0, 5) if action == "access" else random.uniform(0, 2)
    features = np.array([[access_freq, anomaly]])
    prob = model.predict_proba(features)[0][1]
    return round(prob * 100, 2)

# © 2026 CyberDudeBivash Pvt. Ltd.