"""Full training pipeline for AeroShield — runs on FD001 by default."""

import os
import sys

import numpy as np
import torch
from torch.utils.data import DataLoader, TensorDataset

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.data_loader import convert_all
from src.data_pipeline import DataPipeline
from src.feature_engineering import FeatureEngineer
from src.train_health_model import (
    CNNLSTMModel, LSTMAutoencoder,
    compute_health_score, evaluate,
    save_model, set_anomaly_threshold,
    train_autoencoder, train_epoch,
)
import src.config as config

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(f"Using device: {DEVICE}")


def make_loader(X, y=None, batch_size=64, shuffle=False):
    X_t = torch.tensor(X, dtype=torch.float32)
    if y is not None:
        y_t = torch.tensor(y, dtype=torch.float32)
        return DataLoader(TensorDataset(X_t, y_t), batch_size=batch_size, shuffle=shuffle)
    return DataLoader(TensorDataset(X_t), batch_size=batch_size, shuffle=shuffle)


if __name__ == "__main__":
    try:
        # ── Step 0: Regenerate processed CSVs with correct column names ───────
        convert_all(raw_folder="data/raw", processed_folder="data/processed")

        # ── Step 1: Load and clean ────────────────────────────────────────────
        pipeline = DataPipeline()
        df = pipeline.load_raw("data/processed/train_FD001.csv")
        df = pipeline.clean(df)
        train_df, val_df, test_df = pipeline.split_by_engine(df)

        # ── Step 2: Feature engineering ───────────────────────────────────────
        fe = FeatureEngineer()
        train_df = fe.rolling_features(train_df)
        val_df   = fe.rolling_features(val_df)
        test_df  = fe.rolling_features(test_df)

        train_df = fe.normalize_cycle(train_df)
        val_df   = fe.normalize_cycle(val_df)
        test_df  = fe.normalize_cycle(test_df)

        train_df = fe.encode_op_mode(train_df)
        val_df   = fe.encode_op_mode(val_df)
        test_df  = fe.encode_op_mode(test_df)

        fe.scale_features(train_df, fit=True)
        fe.scale_features(val_df, fit=False)
        fe.scale_features(test_df, fit=False)
        fe.save_scaler("models/edge/scaler.pkl")
        print("Feature scaling applied and scaler saved")

        X_train, y_train = fe.create_sliding_windows(train_df)
        X_val,   y_val   = fe.create_sliding_windows(val_df)
        X_test,  y_test  = fe.create_sliding_windows(test_df)

        # ── Step 3: DataLoaders ───────────────────────────────────────────────
        train_loader = make_loader(X_train, y_train, batch_size=64, shuffle=True)
        val_loader   = make_loader(X_val,   y_val,   batch_size=64, shuffle=False)
        test_loader  = make_loader(X_test,  y_test,  batch_size=64, shuffle=False)

        # ── Step 4: Train CNN-LSTM ────────────────────────────────────────────
        num_features = X_train.shape[2]
        print(f"Feature count: {num_features}")
        model     = CNNLSTMModel(num_features=num_features).to(DEVICE)
        optimizer = torch.optim.Adam(model.parameters(), lr=0.001)
        criterion = torch.nn.HuberLoss()

        for epoch in range(1, 51):
            train_loss = train_epoch(model, train_loader, optimizer, criterion, DEVICE)
            if epoch % 5 == 0:
                val_loss = evaluate(model, val_loader, criterion, DEVICE)
                print(f"Epoch {epoch}/50 | Train Loss: {train_loss:.4f} | Val Loss: {val_loss:.4f}")

        os.makedirs("models/edge", exist_ok=True)
        save_model(model, "models/edge/cnn_lstm.pt")
        print("CNN-LSTM saved to models/edge/cnn_lstm.pt")

        # ── Step 5: Train Autoencoder ─────────────────────────────────────────
        autoencoder  = LSTMAutoencoder(num_features=num_features).to(DEVICE)
        ae_optimizer = torch.optim.Adam(autoencoder.parameters(), lr=0.001)

        healthy_mask = y_train > 50
        healthy_X    = X_train[healthy_mask]
        healthy_loader = make_loader(healthy_X, batch_size=64, shuffle=True)

        healthy_val_X      = X_val[y_val > 50]
        healthy_val_loader = make_loader(healthy_val_X, batch_size=64, shuffle=False)

        epoch_losses = train_autoencoder(autoencoder, healthy_loader, ae_optimizer,
                                         epochs=50, device=DEVICE)
        print(f"Autoencoder final epoch loss: {epoch_losses[-1]:.4f}")

        threshold = set_anomaly_threshold(autoencoder, healthy_val_loader, DEVICE)
        with open("models/edge/anomaly_threshold.txt", "w") as f:
            f.write(str(threshold))

        save_model(autoencoder, "models/edge/autoencoder.pt")
        print(f"Autoencoder saved. Anomaly threshold: {threshold:.4f}")

        # ── Step 6: Quick test ────────────────────────────────────────────────
        model.eval()
        indices = np.random.choice(len(X_test), size=5, replace=False)
        sample_X = torch.tensor(X_test[indices], dtype=torch.float32).to(DEVICE)

        with torch.no_grad():
            preds = model(sample_X).cpu().numpy()

        for i, (rul, idx) in enumerate(zip(preds, indices)):
            hs = compute_health_score(float(rul))
            print(f"Sample {i+1} | RUL predicted: {rul:.2f} | Health score: {hs:.2f}")

        print("Training complete. Check models/edge/ folder.")

    except Exception as e:
        print(f"[ERROR] Training failed: {e}")
        raise
