"""Extracts and transforms features from raw sensor data."""

import os

import joblib
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler

from config import (
    ENGINE_ID_COLUMN, CYCLE_COLUMN, RUL_COLUMN,
    SENSOR_COLUMNS
)


class FeatureEngineer:

    def __init__(self):
        self.scaler = StandardScaler()
        self.fitted = False

    def scale_features(self, df: pd.DataFrame, fit: bool = False) -> pd.DataFrame:
        scale_cols = [c for c in SENSOR_COLUMNS if c in df.columns]
        scale_cols += [c for c in df.columns if c.endswith("_mean") or c.endswith("_std")]
        if fit:
            self.scaler.fit(df[scale_cols])
            self.fitted = True
        df[scale_cols] = self.scaler.transform(df[scale_cols])
        return df

    def save_scaler(self, path: str = "models/edge/scaler.pkl"):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        joblib.dump(self.scaler, path)
        print(f"Scaler saved to {path}")

    def load_scaler(self, path: str = "models/edge/scaler.pkl"):
        self.scaler = joblib.load(path)
        self.fitted = True

    def rolling_features(self, df: pd.DataFrame, window: int = 10) -> pd.DataFrame:
        present = [c for c in SENSOR_COLUMNS if c in df.columns]
        for col in present:
            grouped = df.groupby(ENGINE_ID_COLUMN)[col]
            df[f"{col}_mean"] = grouped.transform(lambda x: x.rolling(window, min_periods=1).mean()).fillna(0)
            df[f"{col}_std"] = grouped.transform(lambda x: x.rolling(window, min_periods=1).std()).fillna(0)
        return df

    def normalize_cycle(self, df: pd.DataFrame) -> pd.DataFrame:
        max_cycles = df.groupby(ENGINE_ID_COLUMN)[CYCLE_COLUMN].transform("max")
        df["cycle_norm"] = df[CYCLE_COLUMN] / max_cycles
        return df

    def encode_op_mode(self, df: pd.DataFrame) -> pd.DataFrame:
        from config import OP_MODE_COLUMN
        df[OP_MODE_COLUMN] = df[OP_MODE_COLUMN].astype("category").cat.codes
        return df

    def create_sliding_windows(self, df: pd.DataFrame, window_size: int = 30) -> tuple:
        rolling_cols = [f"{c}{suffix}" for c in SENSOR_COLUMNS for suffix in ("_mean", "_std") if f"{c}{suffix}" in df.columns]
        feature_cols = [c for c in SENSOR_COLUMNS if c in df.columns] + rolling_cols

        X, y = [], []
        for _, engine_df in df.groupby(ENGINE_ID_COLUMN):
            engine_df = engine_df.sort_values(CYCLE_COLUMN)
            features = engine_df[feature_cols].values
            labels = engine_df[RUL_COLUMN].values
            for i in range(len(engine_df) - window_size + 1):
                X.append(features[i:i + window_size])
                y.append(labels[i + window_size - 1])

        X = np.array(X)
        y = np.array(y)
        print(f"Sliding windows: X={X.shape}, y={y.shape}")
        return X, y
