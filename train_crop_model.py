import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from sklearn.ensemble import RandomForestClassifier
import matplotlib.pyplot as plt
import pickle

# ================= DATA PREPROCESSING ================= #

data = pd.read_csv("Crop_recommendation.csv")

X = data.drop("label", axis=1)
y = data["label"]

encoder = LabelEncoder()
y_encoded = encoder.fit_transform(y)

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

X_train, X_test, y_train, y_test = train_test_split(
    X_scaled, y_encoded, test_size=0.2, random_state=42
)

results = {}

# ================= RANDOM FOREST ================= #

rf = RandomForestClassifier(n_estimators=100, random_state=42)
rf.fit(X_train, y_train)

rf_pred = rf.predict(X_test)

results["Random Forest"] = {
    "Accuracy": accuracy_score(y_test, rf_pred),
    "Precision": precision_score(y_test, rf_pred, average='weighted'),
    "Recall": recall_score(y_test, rf_pred, average='weighted'),
    "F1": f1_score(y_test, rf_pred, average='weighted')
}

# ================= PRINT RESULTS ================= #

print("\nModel Performance:\n")
for model in results:
    print(model, "=>", results[model])

# ================= GRAPH ================= #

models = list(results.keys())
metrics = ["Accuracy", "Precision", "Recall", "F1"]

x = np.arange(len(models))
width = 0.2

plt.figure(figsize=(8,5))

for i, metric in enumerate(metrics):
    values = [results[model][metric] for model in models]
    plt.bar(x + i*width, values, width, label=metric)

plt.xticks(x + width*1.5, models)
plt.ylabel("Score")
plt.title("Random Forest Performance")
plt.legend()
plt.tight_layout()
plt.show()

# ================= SAVE MODEL ================= #

pickle.dump(rf, open("rf_model.pkl", "wb"))
pickle.dump(scaler, open("scaler.pkl", "wb"))
pickle.dump(encoder, open("encoder.pkl", "wb"))

print("Random Forest model saved successfully.")