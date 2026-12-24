import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

DATASET_URL = "https://raw.githubusercontent.com/plotly/datasets/master/diabetes.csv"
FEATURES = ["Pregnancies", "Glucose", "BloodPressure", "BMI", "Age"]
TARGET = "Outcome"
MODEL_PATH = "diabetes_model.pkl"


def main():
    df = pd.read_csv(DATASET_URL)
    X = df[FEATURES]
    y = df[TARGET]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    accuracy = model.score(X_test, y_test)
    joblib.dump(model, MODEL_PATH)
    print(f"SrinuTechGuru MLOps: Model saved to {MODEL_PATH} (test accuracy: {accuracy:.3f})")


if __name__ == "__main__":
    main()
