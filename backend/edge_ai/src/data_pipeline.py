"""Handles data ingestion and preprocessing for the AeroShield pipeline."""

import numpy as np
import pandas as pd

from config import (
    ENGINE_ID_COLUMN, CYCLE_COLUMN, RUL_COLUMN,
    SENSOR_COLUMNS, MAX_RUL,
    TRAIN_SPLIT, VAL_SPLIT
)


class DataPipeline:

    def load_raw(self, filepath: str) -> pd.DataFrame:
        df = pd.read_csv(filepath)
        print(f"Loaded: shape={df.shape}, columns={df.columns.tolist()}")
        return df

    def clean(self, df: pd.DataFrame) -> pd.DataFrame:
        # Drop near-zero variance columns
        sensor_cols_present = [c for c in SENSOR_COLUMNS if c in df.columns]
        low_var = [c for c in sensor_cols_present if df[c].var() < 0.01]
        df = df.drop(columns=low_var)

        # Forward fill missing values within each engine group
        df = df.sort_values([ENGINE_ID_COLUMN, CYCLE_COLUMN]).reset_index(drop=True)
        numeric_cols = df.select_dtypes(include="number").columns.tolist()
        df[numeric_cols] = df.groupby(ENGINE_ID_COLUMN, group_keys=False)[numeric_cols].transform(lambda x: x.ffill())

        # Drop duplicate rows by engine + cycle
        df = df.drop_duplicates(subset=[ENGINE_ID_COLUMN, CYCLE_COLUMN])

        # Cap sensor columns at 99th percentile
        active_sensors = [c for c in sensor_cols_present if c in df.columns]
        for col in active_sensors:
            cap = df[col].quantile(0.99)
            df[col] = df[col].clip(upper=cap)

        # Clip RUL at MAX_RUL
        if RUL_COLUMN in df.columns:
            df[RUL_COLUMN] = df[RUL_COLUMN].clip(upper=MAX_RUL)

        print(f"After cleaning: {len(df)} rows remain")
        return df

    def split_by_engine(self, df: pd.DataFrame) -> tuple:
        engines = df[ENGINE_ID_COLUMN].unique().tolist()
        rng = np.random.default_rng(42)
        rng.shuffle(engines)

        n = len(engines)
        n_train = int(n * TRAIN_SPLIT)
        n_val = int(n * VAL_SPLIT)

        train_engines = engines[:n_train]
        val_engines = engines[n_train:n_train + n_val]
        test_engines = engines[n_train + n_val:]

        train_df = df[df[ENGINE_ID_COLUMN].isin(train_engines)]
        val_df = df[df[ENGINE_ID_COLUMN].isin(val_engines)]
        test_df = df[df[ENGINE_ID_COLUMN].isin(test_engines)]

        print(f"Split: train={len(train_engines)} engines, val={len(val_engines)} engines, test={len(test_engines)} engines")
        return train_df, val_df, test_df
