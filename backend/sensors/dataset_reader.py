import os

import numpy as np
import pandas as pd

from config import DEFAULT_DATASET_FILE, TELEMETRY_COLUMNS


class DatasetReader:
    def __init__(self, filepath: str = DEFAULT_DATASET_FILE):
        self.filepath = self._resolve_filepath(filepath)
        self.current_row = 0
        self.df = None

        os.makedirs(os.path.dirname(self.filepath), exist_ok=True)
        if not os.path.exists(self.filepath):
            self._generate_mock_dataset()

        self._load_dataset()

    def _resolve_filepath(self, filepath: str) -> str:
        if os.path.isabs(filepath):
            return filepath
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        return os.path.join(project_root, filepath)

    def _generate_mock_dataset(self):
        rows = []
        for cycle in range(1, 151):
            degradation = cycle / 150.0
            rows.append(
                {
                    "unit": 1,
                    "cycle": cycle,
                    "op1": 5000.0 + cycle * 8.0,
                    "op2": np.random.normal(0.0, 0.02),
                    "op3": 60.0 + np.random.normal(0.0, 1.0),
                    "T2": 518.67 + np.random.normal(0.0, 0.1),
                    "T24": 642.0 + degradation * 10.0 + np.random.normal(0.0, 0.6),
                    "T30": 1585.0 + degradation * 25.0 + np.random.normal(0.0, 2.0),
                    "T50": 1400.0 + degradation * 35.0 + np.random.normal(0.0, 1.5),
                    "P2": 14.62,
                    "P15": 21.61 + np.random.normal(0.0, 0.05),
                    "P30": 554.0 - degradation * 12.0 + np.random.normal(0.0, 1.0),
                    "Nf": 2388.0 + np.random.normal(0.0, 0.5),
                    "Nc": 9050.0 - degradation * 80.0 + np.random.normal(0.0, 5.0),
                    "epr": 1.02 + np.random.normal(0.0, 0.005),
                    "Ps30": 47.1 - degradation * 1.5 + np.random.normal(0.0, 0.2),
                    "phi": 521.0 - degradation * 4.0 + np.random.normal(0.0, 0.8),
                    "NRf": 2388.0 + np.random.normal(0.0, 0.5),
                    "NRc": 8120.0 - degradation * 60.0 + np.random.normal(0.0, 4.0),
                    "BPR": 8.41 + degradation * 0.15 + np.random.normal(0.0, 0.02),
                    "farB": 0.03 + np.random.normal(0.0, 0.001),
                    "htBleed": 330.0 + degradation * 6.0 + float(np.random.randint(-1, 2)),
                    "Nf_dmd": 2388.0,
                    "PCNfR_dmd": 100.0,
                    "W31": 38.5 - degradation * 0.8 + np.random.normal(0.0, 0.1),
                    "W32": 23.0 - degradation * 0.5 + np.random.normal(0.0, 0.08),
                }
            )
        pd.DataFrame(rows, columns=TELEMETRY_COLUMNS).to_csv(self.filepath, index=False)

    def _load_dataset(self):
        self.df = pd.read_csv(self.filepath)
        missing = [column for column in TELEMETRY_COLUMNS if column not in self.df.columns]
        if missing:
            fallback_path = self._resolve_filepath(DEFAULT_DATASET_FILE)
            if self.filepath != fallback_path and os.path.exists(fallback_path):
                self.filepath = fallback_path
                self.df = pd.read_csv(self.filepath)
                missing = [column for column in TELEMETRY_COLUMNS if column not in self.df.columns]
        if missing:
            raise ValueError(f"Dataset at {self.filepath} is missing canonical telemetry columns: {missing}")

        # RUL is an AeroShield ML label, not live telemetry — strip it if present.
        self.df = self.df[TELEMETRY_COLUMNS].copy()
        self.total_rows = len(self.df)

    def set_position(self, position: int):
        if self.total_rows == 0:
            self.current_row = 0
            return
        self.current_row = int(position) % self.total_rows

    def get_next_reading(self) -> dict:
        if self.df is None or self.total_rows == 0:
            return {}

        row_data = self.df.iloc[self.current_row].to_dict()
        self.current_row = (self.current_row + 1) % self.total_rows

        reading = {}
        for column in TELEMETRY_COLUMNS:
            value = row_data[column]
            if column in {"unit", "cycle"}:
                reading[column] = int(value)
            else:
                reading[column] = float(value)
        return reading

    def reset(self):
        self.current_row = 0
