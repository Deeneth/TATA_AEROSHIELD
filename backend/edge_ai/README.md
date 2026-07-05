# AeroShield — Edge AI for Aircraft Engine Health Monitoring

AeroShield is an edge-deployable AI system for predictive maintenance of aircraft engines. It predicts **Remaining Useful Life (RUL)**, computes **health scores**, and detects **anomalies** in real time — all within strict edge constraints (≤50ms latency, ≤5 Kbps bandwidth).

---

## How It Works

1. Raw sensor data is ingested and cleaned (outlier capping, forward-fill, low-variance drop)
2. Features are engineered: rolling stats, cycle normalization, op-mode encoding, MinMax scaling
3. A **CNN-LSTM** model predicts RUL from 30-cycle sliding windows
4. An **LSTM Autoencoder** detects anomalies via reconstruction error
5. A **ConditionEvaluator** maps predictions to risk levels and triggers alerts

### Risk Levels

| Health Score | Risk Level |
|---|---|
| ≥ 85 | Low |
| 70 – 84 | Medium |
| 50 – 69 | High |
| < 50 | Critical |

An alert is triggered when health score < 70, risk is High/Critical, anomaly flags exist, or RUL < 30 cycles.

---

## Project Structure

```
edge_ai/
├── data/
│   ├── raw/              # NASA C-MAPPS raw text files (FD001–FD004)
│   └── processed/        # Converted CSVs with named columns
├── models/
│   └── edge/
│       ├── cnn_lstm.pt           # Trained RUL predictor
│       ├── autoencoder.pt        # Trained anomaly detector
│       ├── scaler.pkl            # Fitted MinMax scaler
│       └── anomaly_threshold.txt # 95th-percentile reconstruction threshold
├── src/
│   ├── config.py             # All hyperparameters and column definitions
│   ├── data_loader.py        # Raw → CSV conversion
│   ├── data_pipeline.py      # Cleaning and engine-based splits
│   ├── feature_engineering.py# Rolling features, scaling, sliding windows
│   ├── train_health_model.py # CNN-LSTM and LSTM Autoencoder definitions
│   ├── train_classifier.py   # Fault classifier training
│   ├── condition_logic.py    # Rule-based risk evaluation
│   ├── evaluate_model.py     # Metrics and evaluation
│   ├── inference.py          # Inference pipeline
│   └── run_training.py       # End-to-end training entry point
└── tests/
    └── test_pipeline.py
```

---

## Dataset

Uses the **NASA C-MAPPS** dataset (FD001–FD004) with 21 sensor channels:

- Temperatures: T2, T24, T30, T50
- Pressures: P2, P15, P30, Ps30
- Speeds & flows: Nf, Nc, NRf, NRc, BPR, W31, W32
- Others: epr, phi, farB, htBleed, Nf_dmd, PCNfR_dmd

RUL is clipped at **125 cycles**. Data is split 70/15/15 by engine ID.

---

## Setup

```bash
pip install -r requirements.txt
```

**Requirements:** `torch`, `scikit-learn`, `xgboost`, `onnx`, `onnxruntime`, `pandas`, `numpy`, `fastapi`, `uvicorn`, `streamlit`, `matplotlib`, `joblib`

---

## Training

```bash
python src/run_training.py
```

This will:
- Convert raw data to processed CSVs
- Train the CNN-LSTM (early stopping, patience=10, max 100 epochs)
- Train the LSTM Autoencoder on healthy samples (RUL > 50)
- Save all artifacts to `models/edge/`

### Key Hyperparameters

| Parameter | Value |
|---|---|
| Window size | 30 cycles |
| Max RUL | 125 |
| Train/Val/Test split | 70/15/15 |
| Health threshold | 70.0 |
| Anomaly threshold | 95th percentile reconstruction error |
| Edge latency budget | 50 ms |

---

## Models

### CNN-LSTM (RUL Predictor)
- Conv1D (64) → Conv1D (128) → LSTM (128, 2 layers) → FC(1)
- Loss: HuberLoss | Optimizer: Adam | LR scheduler: ReduceLROnPlateau

### LSTM Autoencoder (Anomaly Detector)
- Encoder LSTM (64) → Decoder LSTM (64) → Linear(num_features)
- Trained only on healthy engine data
- Anomaly flagged when reconstruction MSE > threshold

---

## Performance Targets

| Metric | Target |
|---|---|
| Model Accuracy | ≥ 92% |
| F1 Score | ≥ 0.90 |
| False Positive Rate | ≤ 5% |
