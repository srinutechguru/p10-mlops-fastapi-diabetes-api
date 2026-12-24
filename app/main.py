import os
import joblib
import numpy as np
from fastapi import FastAPI, Response
from pydantic import BaseModel, Field
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST

APP_ENV = os.getenv("APP_ENV", "dev")

app = FastAPI(
    title="SrinuTechGuru MLOps Diabetes Prediction API",
    version="1.0.0",
)

model = joblib.load("diabetes_model.pkl")

PREDICTION_COUNTER = Counter(
    "srinutechguru_p10_predictions_total",
    "Total ML predictions served",
    ["result", "environment"],
)


class DiabetesInput(BaseModel):
    Pregnancies: int = Field(..., ge=0)
    Glucose: float = Field(..., ge=0)
    BloodPressure: float = Field(..., ge=0)
    BMI: float = Field(..., ge=0)
    Age: int = Field(..., ge=1)


@app.get("/")
def read_root():
    return {
        "service": "srinutechguru-p10-mlops-diabetes-api",
        "brand": "SrinuTechGuru",
        "environment": APP_ENV,
        "message": "Diabetes Prediction API is live",
    }


@app.get("/health")
def health():
    return {
        "status": "UP",
        "service": "srinutechguru-p10-mlops-diabetes-api",
        "environment": APP_ENV,
    }


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.post("/predict")
def predict(data: DiabetesInput):
    input_data = np.array(
        [[data.Pregnancies, data.Glucose, data.BloodPressure, data.BMI, data.Age]]
    )
    prediction = int(model.predict(input_data)[0])
    result_label = "diabetic" if prediction == 1 else "non_diabetic"
    PREDICTION_COUNTER.labels(result=result_label, environment=APP_ENV).inc()
    return {
        "diabetic": bool(prediction),
        "prediction": prediction,
        "environment": APP_ENV,
        "brand": "SrinuTechGuru",
    }
