from typing import Union

# app/main.py
from fastapi import FastAPI
from pydantic import BaseModel
import joblib
import numpy as np
import os

app = FastAPI()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
model_path = os.path.join(BASE_DIR, "..", "trained_model.pkl")
model = joblib.load(model_path)

class InputData(BaseModel):
    CRIM: float
    ZN: float
    INDUS: float
    CHAS: int
    NOX: float
    RM: float
    AGE: float
    DIS: float
    RAD: int
    TAX: float
    PTRATIO: float
    B: float
    LSTAT: float

# 定義預測端點
@app.post("/predict")
def predict_price(data: InputData):
    features = np.array([
        [
            data.CRIM, data.ZN, data.INDUS, data.CHAS, data.NOX,
            data.RM, data.AGE, data.DIS, data.RAD, data.TAX,
            data.PTRATIO, data.B, data.LSTAT
        ]
    ])

    prediction = model.predict(features)[0]
    # return {"prediction": float(prediction)}
    return {"prediction": ""}
