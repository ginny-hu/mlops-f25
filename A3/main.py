# app/main.py
from fastapi import FastAPI, Query
from pydantic import BaseModel, Field
import numpy as np
import mlflow
import mlflow.pyfunc
from datetime import datetime
from mlflow.tracking import MlflowClient
from prometheus_fastapi_instrumentator import Instrumentator
from prometheus_client import Counter, Histogram, Gauge
import os
from opentelemetry import trace
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.jaeger.thrift import JaegerExporter
from opentelemetry.sdk.resources import Resource
import logging

# Configure OpenTelemetry with proper service name
resource = Resource.create({
    "service.name": "boston-housing-predictor",
    "service.version": "0.1.0"
})
trace.set_tracer_provider(TracerProvider(resource=resource))

# Configure Jaeger exporter - try HTTP endpoint first (more reliable)
try:
    # Use HTTP collector endpoint (more reliable than UDP agent)
    jaeger_exporter = JaegerExporter(
        collector_endpoint="http://jaeger:14268/api/traces",
    )
    trace.get_tracer_provider().add_span_processor(BatchSpanProcessor(jaeger_exporter))
    logging.info("Jaeger exporter configured successfully with HTTP endpoint")
except Exception as e:
    # Fallback to UDP agent if HTTP fails
    try:
        jaeger_exporter = JaegerExporter(
            agent_host_name="jaeger",
            agent_port=6831,
        )
        trace.get_tracer_provider().add_span_processor(BatchSpanProcessor(jaeger_exporter))
        logging.info("Jaeger exporter configured with UDP agent")
    except Exception as e2:
        logging.warning(f"Failed to configure Jaeger exporter: {e2}")

APP_VERSION = "0.1.0"
# app = FastAPI()
app = FastAPI(
    title="Boston Housing Price Predictor",
    version=APP_VERSION,
    description="Predict housing prices using self-trained model with versioning support"
)

# Instrument FastAPI with OpenTelemetry
# This will automatically create spans for all HTTP requests
# The service name is set in the Resource above
FastAPIInstrumentor.instrument_app(app, tracer_provider=trace.get_tracer_provider())

# Setup Prometheus instrumentation
instrumentator = Instrumentator()
instrumentator.instrument(app).expose(app)

# Custom Prometheus metrics
prediction_counter = Counter(
    'model_predictions_total',
    'Total number of predictions made',
    ['model_version']
)

prediction_value = Gauge(
    'model_prediction_value',
    'The prediction value returned by the model',
    ['model_version']
)

prediction_histogram = Histogram(
    'model_prediction_value_histogram',
    'Histogram of prediction values',
    ['model_version'],
    buckets=[0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, float('inf')]
)

# MLflow configuration
mlflow.set_tracking_uri("http://127.0.0.1:5000")
MODEL_NAME = "mlops-practice-model"
client = MlflowClient()

class InputData(BaseModel):
    CRIM: float = Field(ge=0, description="crime rate")
    ZN: float = Field(ge=0)
    INDUS: float = Field(ge=0)
    CHAS: int = Field(ge=0, le=1)
    NOX: float = Field(ge=0, le=1)
    RM: float = Field(gt=0, description="room")
    AGE: float = Field(ge=0)
    DIS: float = Field(ge=0)
    RAD: int = Field(ge=0)
    TAX: float = Field(ge=0)
    PTRATIO: float = Field(ge=0)
    B: float = Field(ge=0)
    LSTAT: float = Field(ge=0)

def load_model_from_registry(version: str | None):
    """
    Load model from MLflow registry.
    Returns the loaded model and actual version string.
    """
    actual_version = version
    if version.lower() == "latest":
        try:
            version_info = client.get_latest_versions(MODEL_NAME, stages=["Production"])
            if not version_info:
                all_versions = client.search_model_versions(f"name='{MODEL_NAME}'")
                if all_versions:
                    all_versions.sort(key=lambda v: int(v.version), reverse=True)
                    actual_version = all_versions[0].version
                else:
                    raise ValueError(f"Model '{MODEL_NAME}' not found in registry.")
            else:
                actual_version = version_info[0].version
        except Exception as e:
            raise ValueError(f"Error resolving 'latest' version for {MODEL_NAME}: {e}")

    model_uri = f"models:/{MODEL_NAME}/{actual_version}"
    try:
        loaded_model = mlflow.pyfunc.load_model(model_uri)
    except Exception as e:
        raise RuntimeError(f"Failed to load model version {actual_version}: {e}")
    return loaded_model, actual_version

@app.post("/predict")
def predict_price(data: InputData, model_version: str = Query(default="latest", description="Model version to use")):
    tracer = trace.get_tracer(__name__)

    with tracer.start_as_current_span("predict_price") as span:
        span.set_attribute("model_version_requested", model_version)

        with tracer.start_as_current_span("load_model") as load_span:
            model, actual_version = load_model_from_registry(model_version)
            load_span.set_attribute("model_source", "mlflow")
            load_span.set_attribute("model_version_loaded", actual_version)
            load_span.set_attribute("model_name", MODEL_NAME)

        with tracer.start_as_current_span("compute_prediction") as compute_span:
            # Prepare features as numpy array
            features = np.array([[value for value in data.model_dump().values()]])
            # Use MLflow model to make prediction
            prediction = model.predict(features)
            # Handle both single value and array responses
            if isinstance(prediction, np.ndarray):
                prediction_float = float(prediction[0] if len(prediction) > 0 else prediction.item())
            else:
                prediction_float = float(prediction)

            # Warn if prediction is negative (unusual for housing prices)
            if prediction_float < 0:
                compute_span.set_attribute("prediction.warning", "negative_value")
                span.set_attribute("prediction.warning", "negative_value")
                logging.warning(f"Negative prediction value: {prediction_float}. This may indicate input data is outside training range.")

            # Add custom attributes to the span
            compute_span.set_attribute("prediction.value", prediction_float)
            compute_span.set_attribute("prediction.features_count", len(features[0]))

            # Update Prometheus metrics
            prediction_counter.labels(model_version=actual_version).inc()
            prediction_value.labels(model_version=actual_version).set(prediction_float)
            prediction_histogram.labels(model_version=actual_version).observe(prediction_float)

            # Add prediction value to the main span
            span.set_attribute("prediction.value", prediction_float)
            span.set_attribute("prediction.model_version", actual_version)

        return {"prediction": prediction_float,
                "metadata": {
                    "app_version": APP_VERSION,
                    "model_version": actual_version,
                    "datetime": datetime.now().isoformat()
                }
        }
