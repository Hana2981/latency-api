from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pandas as pd
import numpy as np

# Load telemetry CSV
data = pd.read_csv("telemetry.csv")  # CSV will be in project root

# FastAPI app
app = FastAPI()

# Enable CORS for POST requests from any origin
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["POST"],
    allow_headers=["*"]
)

# Request body model
class RequestBody(BaseModel):
    regions: list[str]
    threshold_ms: float

@app.post("/metrics")
def compute_metrics(req: RequestBody):
    response = {}
    for region in req.regions:
        df_region = data[data['region'] == region]
        if df_region.empty:
            response[region] = {
                "avg_latency": None,
                "p95_latency": None,
                "avg_uptime": None,
                "breaches": 0
            }
            continue

        avg_latency = df_region['latency_ms'].mean()
        p95_latency = np.percentile(df_region['latency_ms'], 95)
        avg_uptime = df_region['uptime'].mean()
        breaches = (df_region['latency_ms'] > req.threshold_ms).sum()

        response[region] = {
            "avg_latency": round(avg_latency, 2),
            "p95_latency": round(p95_latency, 2),
            "avg_uptime": round(avg_uptime, 4),
            "breaches": int(breaches)
        }

    return response
