import sys
import os
import asyncio
from contextlib import asynccontextmanager

import numpy as np
import pandas as pd
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

# Dynamically append project root to sys.path so config and other modules can be found
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.append(parent_dir)

from config import DEFAULT_SYNC_INTERVAL
from digital_twin.twin import DigitalTwin
from sensors.sensor_manager import SensorManager
from sensors.simulator import SensorSimulator
from storage.database import Database
from storage.logger import FileLogger
from digital_twin.synchronization import Synchronizer

# Initialize components
db = Database()
logger = FileLogger()
twin = DigitalTwin()
sensor_mgr = SensorManager()
simulator = SensorSimulator()

# Create the coordinator
synchronizer = Synchronizer(
    twin=twin,
    sensor_mgr=sensor_mgr,
    db=db,
    logger=logger
)

# Active connections for WebSocket broadcasting
active_connections = set()
latest_state = {}

def convert_to_json_safe(data):
    """Recursively convert numpy/pandas types and NaN/Inf to JSON-safe Python types."""
    if isinstance(data, pd.DataFrame):
        df_clean = data.replace({np.nan: None, np.inf: None, -np.inf: None})
        records = df_clean.to_dict(orient="records")
        return [convert_to_json_safe(r) for r in records]
    elif isinstance(data, dict):
        return {k: convert_to_json_safe(v) for k, v in data.items()}
    elif isinstance(data, list):
        return [convert_to_json_safe(v) for v in data]
    elif isinstance(data, (np.integer, np.int64, np.int32, np.int16, np.int8)):
        return int(data)
    elif isinstance(data, (np.floating, np.float64, np.float32, np.float16)):
        if np.isnan(data) or np.isinf(data):
            return None
        return float(data)
    elif isinstance(data, np.bool_):
        return bool(data)
    elif isinstance(data, np.ndarray):
        return convert_to_json_safe(data.tolist())
    elif isinstance(data, float) and (np.isnan(data) or np.isinf(data)):
        return None
    elif isinstance(data, pd.Series):
        return convert_to_json_safe(data.to_dict())
    else:
        return data

async def sync_loop():
    """Background loop that runs once per second to compute the next sync step and broadcast telemetry."""
    global latest_state
    
    while True:
        try:
            # Replicate main.py's step logic
            raw_sensors = simulator.get_raw_readings(twin.engine.running_hours)
            
            # Run sync_step in the executor pool to avoid blocking the event loop
            loop = asyncio.get_running_loop()
            step_result = await loop.run_in_executor(
                None,
                lambda: synchronizer.sync_step(raw_sensors, delta_seconds=DEFAULT_SYNC_INTERVAL)
            )
            
            state = step_result["state"]
            safe_state = convert_to_json_safe(state)
            latest_state = safe_state
            
            # Broadcast to all connected WebSocket clients
            if active_connections:
                disconnected = []
                for websocket in list(active_connections):
                    try:
                        await websocket.send_json(safe_state)
                    except Exception:
                        disconnected.append(websocket)
                for ws in disconnected:
                    active_connections.discard(ws)
                    
        except Exception as e:
            print(f"Error in background sync loop: {e}", file=sys.stderr)
            
        await asyncio.sleep(1.0)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Clear old simulation runs from DB and log initialization
    db.clear_data()
    logger.log_info("Digital twin database cleared and initialized.")
    
    # Start the background sync loop task
    sync_task = asyncio.create_task(sync_loop())
    yield
    # Cleanup task on shutdown
    sync_task.cancel()
    try:
        await sync_task
    except asyncio.CancelledError:
        pass

app = FastAPI(
    title="Aerospace Digital Twin Server",
    description="REST and WebSocket API for engine telemetry and digital twin synchronization.",
    lifespan=lifespan
)

# CORS middleware configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:4173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/state/latest")
def get_latest_state():
    state = db.get_latest_state()
    return convert_to_json_safe(state)

@app.get("/api/history")
def get_history(limit: int = 60):
    df = db.get_history(limit=limit)
    return convert_to_json_safe(df)

@app.get("/api/events")
def get_events(limit: int = 50):
    df = db.get_events(limit=limit)
    return convert_to_json_safe(df)

@app.get("/api/runtime")
def get_runtime():
    runtime = db.get_runtime_state()
    return convert_to_json_safe(runtime)

@app.websocket("/ws/telemetry")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    active_connections.add(websocket)
    try:
        # Keep WebSocket connection open; messages are broadcasted via sync_loop
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        pass
    except Exception:
        pass
    finally:
        active_connections.discard(websocket)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
