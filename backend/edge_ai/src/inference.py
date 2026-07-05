import os
import sys
import joblib
import numpy as np
import pandas as pd
import torch
import torch.nn as nn

import importlib

# Temporarily isolate config in sys.modules and sys.path to avoid collisions
original_path = list(sys.path)
src_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, src_dir)

cached_config = sys.modules.pop("config", None)

try:
    try:
        import edge_ai.src.config as config
    except ImportError:
        config = importlib.import_module("config")
    try:
        from edge_ai.src.train_health_model import CNNLSTMModel, LSTMAutoencoder, compute_health_score
        from edge_ai.src.condition_logic import ConditionEvaluator
    except ImportError:
        thm = importlib.import_module("train_health_model")
        CNNLSTMModel = thm.CNNLSTMModel
        LSTMAutoencoder = thm.LSTMAutoencoder
        compute_health_score = thm.compute_health_score
        
        cl = importlib.import_module("condition_logic")
        ConditionEvaluator = cl.ConditionEvaluator
finally:
    sys.path = original_path
    if cached_config is not None:
        sys.modules["config"] = cached_config
    else:
        sys.modules.pop("config", None)



class InferencePipeline:
    def __init__(self, models_dir: str | None = None):
        if models_dir is None:
            # Resolve to the absolute path of edge_ai/models/edge
            src_dir = os.path.dirname(os.path.abspath(__file__))
            models_dir = os.path.join(os.path.dirname(src_dir), "models", "edge")

        self.models_dir = models_dir
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.evaluator = ConditionEvaluator()
        
        # Load scaler
        scaler_path = os.path.join(models_dir, "scaler.pkl")
        self.scaler = joblib.load(scaler_path)
        
        # Dynamically extract fitted feature names from the scaler
        if hasattr(self.scaler, "feature_names_in_"):
            self.feature_cols = list(self.scaler.feature_names_in_)
        else:
            raise RuntimeError("StandardScaler in scaler.pkl must contain fitted feature_names_in_.")
            
        self.num_features = len(self.feature_cols)
        
        # Load anomaly threshold
        threshold_path = os.path.join(models_dir, "anomaly_threshold.txt")
        with open(threshold_path, "r") as f:
            self.anomaly_threshold = float(f.read().strip())
            
        # Instantiate models with 61 features to match saved .pt files
        self.cnn_lstm = CNNLSTMModel(num_features=61).to(self.device)
        self.cnn_lstm.load_state_dict(torch.load(
            os.path.join(models_dir, "cnn_lstm.pt"),
            map_location=self.device
        ))
        self.cnn_lstm.eval()
        
        self.autoencoder = LSTMAutoencoder(num_features=61).to(self.device)
        self.autoencoder.load_state_dict(torch.load(
            os.path.join(models_dir, "autoencoder.pt"),
            map_location=self.device
        ))
        self.autoencoder.eval()
        
        self.history = []

    def reset(self):
        """Clears raw sensor history."""
        self.history = []

    def predict(self, raw_reading: dict) -> dict:
        """
        Ingests a raw sensor reading dictionary, computes rolling features, 
        scales, and returns RUL prediction, health score, reconstruction error, 
        risk level, and the twin activation status.
        """
        # Store only configured sensor columns
        sensor_data = {col: float(raw_reading.get(col, 0.0)) for col in config.SENSOR_COLUMNS}
        sensor_data["unit"] = int(raw_reading.get("unit", 1))
        sensor_data["cycle"] = int(raw_reading.get("cycle", 1))
        
        self.history.append(sensor_data)
        
        # Sliding window requires 30 timesteps. 
        # Rolling features require 10 historical timesteps for the first timestep in the sliding window.
        # Thus, we require a minimum history of 40 elements. 
        # If we have less, we left-pad by repeating the very first reading.
        history_len = len(self.history)
        if history_len < 40:
            pad_count = 40 - history_len
            padded_history = [self.history[0]] * pad_count + self.history
        else:
            padded_history = self.history[-40:]
            
        # Convert to DataFrame to calculate rolling features
        df = pd.DataFrame(padded_history)
        
        # Calculate rolling features (mean & std)
        for col in config.SENSOR_COLUMNS:
            df[f"{col}_mean"] = df[col].rolling(window=10, min_periods=1).mean().fillna(0)
            df[f"{col}_std"] = df[col].rolling(window=10, min_periods=1).std().fillna(0)
            
        # Scale features using only the specific columns that the scaler was trained on
        scaled_features = self.scaler.transform(df[self.feature_cols])
        
        # Slice the last 30 timesteps as the sliding window
        window_features = scaled_features[-30:] # shape: (30, num_features)
        
        # Pad features to 61 if needed to match model expectations
        if window_features.shape[1] < 61:
            window_features = np.pad(window_features, ((0, 0), (0, 61 - window_features.shape[1])), mode="constant")
            
        # Convert to tensor and add batch dimension -> shape: (1, 30, 61)
        tensor = torch.tensor(window_features, dtype=torch.float32).unsqueeze(0).to(self.device)
        
        with torch.no_grad():
            # CNN-LSTM prediction (RUL)
            rul_pred = self.cnn_lstm(tensor).squeeze(-1).item()
            rul_pred = max(0.0, min(float(config.MAX_RUL), rul_pred))
            
            # Autoencoder prediction (anomaly score)
            recon = self.autoencoder(tensor)
            recon_error = nn.MSELoss()(recon, tensor).item()
            
            # Anomaly checks on individual sensors for last cycle
            input_last = tensor[0, -1]
            recon_last = recon[0, -1]
            
            sensor_errors = {}
            for i, col in enumerate(self.feature_cols):
                # Only check raw sensors (not rolling means/stds) for individual alerts
                if not col.endswith("_mean") and not col.endswith("_std"):
                    sensor_errors[col] = float((input_last[i] - recon_last[i]) ** 2)
                
        # Compute outputs
        health_score = float(compute_health_score(rul_pred, config.MAX_RUL))
        risk_level = self.evaluator.get_risk_level(health_score)
        anomaly_flags = self.evaluator.build_anomaly_flags(sensor_errors, self.anomaly_threshold)
        
        # Overall anomaly trigger
        is_anomaly = recon_error > self.anomaly_threshold
        
        # If average MSE flags an anomaly but no individual flag is registered (rare),
        # add the highest error sensor to the flags.
        if is_anomaly and not anomaly_flags:
            highest_error_sensor = max(sensor_errors, key=lambda k: sensor_errors[k])
            anomaly_flags.append(highest_error_sensor)
            
        # Evaluate digital twin activation
        activate_dt = self.evaluator.evaluate(
            health_score=health_score,
            risk_level=risk_level,
            anomaly_flags=anomaly_flags,
            rul_pred=rul_pred
        )
        
        return {
            "health_score": health_score,
            "rul_pred": rul_pred,
            "reconstruction_error": recon_error,
            "anomaly": 1 if is_anomaly else 0,
            "risk_level": risk_level,
            "anomaly_flags": anomaly_flags,
            "activate_digital_twin": 1 if activate_dt else 0
        }
