# train_model.py

import pandas as pd
import numpy as np
from sklearn.tree import DecisionTreeClassifier
import joblib
import os

# 1. Generate synthetic financial dataset
np.random.seed(42)
data = []

for _ in range(500):
    income = np.random.randint(10000, 150000)
    expenses = np.random.randint(5000, income)
    savings_goal = np.random.randint(0.3 * income, 0.6 * income)  # 30-60% of income
    surplus = income - expenses

    # Rule to classify financial health
    if surplus >= savings_goal:
        label = "Good"
    elif surplus >= 0.5 * savings_goal:
        label = "At Risk"
    else:
        label = "Bad"

    data.append([income, expenses, savings_goal, surplus, label])

# 2. Create DataFrame
df = pd.DataFrame(data, columns=["income", "expenses", "savings_goal", "surplus", "label"])

# 3. Train Decision Tree Classifier
X = df[["income", "expenses", "savings_goal", "surplus"]]
y = df["label"]

model = DecisionTreeClassifier(max_depth=4, random_state=42)
model.fit(X, y)

models_dir = "models"
os.makedirs(models_dir, exist_ok=True)
model_path = os.path.join(models_dir, "financial_model.pkl")
joblib.dump(model, model_path)

print(f"✅ Model trained and saved as {model_path}")
