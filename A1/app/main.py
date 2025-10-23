from typing import Union

# app/main.py
from fastapi import FastAPI
from pydantic import BaseModel
import joblib
import numpy as np
import os

app = FastAPI()

model_data = joblib.load("/code/model_params.pkl")
W = model_data["weights"]
B = model_data["bias"]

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

    prediction = np.dot(features, W) + B
    return {"prediction": float(prediction)}
    # return {"prediction": ""}
