"""Training script for the aircraft health monitoring model."""

import torch
import torch.nn as nn

from config import NUM_SENSORS, WINDOW_SIZE


class CNNLSTMModel(nn.Module):

    def __init__(self, num_features: int = NUM_SENSORS):
        super().__init__()
        self.conv1 = nn.Conv1d(num_features, 64, kernel_size=3, padding=1)
        self.conv2 = nn.Conv1d(64, 128, kernel_size=3, padding=1)
        self.relu = nn.ReLU()
        self.lstm = nn.LSTM(input_size=128, hidden_size=128, num_layers=2,
                            batch_first=True, dropout=0.2)
        self.dropout = nn.Dropout(0.2)
        self.fc = nn.Linear(128, 1)

    def forward(self, x):
        # x: (batch, WINDOW_SIZE, num_features)
        x = x.permute(0, 2, 1)                  # (batch, num_features, WINDOW_SIZE)
        x = self.relu(self.conv1(x))             # (batch, 64, WINDOW_SIZE)
        x = self.relu(self.conv2(x))             # (batch, 128, WINDOW_SIZE)
        x = x.permute(0, 2, 1)                  # (batch, WINDOW_SIZE, 128)
        x, _ = self.lstm(x)                      # (batch, WINDOW_SIZE, 128)
        x = self.dropout(x[:, -1, :])            # (batch, 128) — last timestep
        return self.fc(x).squeeze(-1)            # (batch,)


def train_epoch(model, dataloader, optimizer, criterion, device) -> float:
    model.train()
    total_loss = 0.0
    for X_batch, y_batch in dataloader:
        X_batch, y_batch = X_batch.to(device), y_batch.to(device)
        optimizer.zero_grad()
        preds = model(X_batch)
        loss = criterion(preds, y_batch)
        loss.backward()
        optimizer.step()
        total_loss += loss.item()
    return total_loss / len(dataloader)


def evaluate(model, dataloader, criterion, device) -> float:
    model.eval()
    total_loss = 0.0
    with torch.no_grad():
        for X_batch, y_batch in dataloader:
            X_batch, y_batch = X_batch.to(device), y_batch.to(device)
            preds = model(X_batch)
            total_loss += criterion(preds, y_batch).item()
    return total_loss / len(dataloader)


def compute_health_score(rul_pred: float, max_rul: float = 125) -> float:
    return min(100.0, (rul_pred / max_rul) * 100)


def save_model(model, path: str):
    torch.save(model.state_dict(), path)


def load_model(model, path: str):
    model.load_state_dict(torch.load(path))


class LSTMAutoencoder(nn.Module):

    def __init__(self, num_features: int = NUM_SENSORS):
        super().__init__()
        self.num_features = num_features
        self.encoder_lstm = nn.LSTM(input_size=num_features, hidden_size=64,
                                    num_layers=1, batch_first=True)
        self.decoder_lstm = nn.LSTM(input_size=64, hidden_size=64,
                                    num_layers=1, batch_first=True)
        self.output_layer = nn.Linear(64, num_features)

    def forward(self, x):
        # x: (batch, WINDOW_SIZE, NUM_SENSORS)
        _, (h_n, _) = self.encoder_lstm(x)          # h_n: (1, batch, 64)
        latent = h_n.squeeze(0)                      # (batch, 64)
        repeated = latent.unsqueeze(1).expand(-1, WINDOW_SIZE, -1)  # (batch, WINDOW_SIZE, 64)
        decoded, _ = self.decoder_lstm(repeated)     # (batch, WINDOW_SIZE, 64)
        return self.output_layer(decoded)            # (batch, WINDOW_SIZE, NUM_SENSORS)


def train_autoencoder(model, normal_dataloader, optimizer, epochs: int, device) -> list:
    criterion = nn.MSELoss()
    model.train()
    epoch_losses = []
    for epoch in range(epochs):
        total_loss = 0.0
        for X_batch, in normal_dataloader:
            X_batch = X_batch.to(device)
            optimizer.zero_grad()
            recon = model(X_batch)
            loss = criterion(recon, X_batch)
            loss.backward()
            optimizer.step()
            total_loss += loss.item()
        epoch_losses.append(total_loss / len(normal_dataloader))
    return epoch_losses


def compute_reconstruction_error(model, sample: torch.Tensor, device) -> float:
    model.eval()
    with torch.no_grad():
        sample = sample.to(device)
        recon = model(sample)
        return nn.MSELoss()(recon, sample).item()


def set_anomaly_threshold(model, normal_dataloader, device, percentile: float = 95.0) -> float:
    errors = []
    model.eval()
    with torch.no_grad():
        for X_batch, in normal_dataloader:
            X_batch = X_batch.to(device)
            recon = model(X_batch)
            batch_errors = nn.MSELoss(reduction="none")(recon, X_batch)
            errors.extend(batch_errors.mean(dim=(1, 2)).cpu().tolist())
    return float(torch.tensor(errors).quantile(percentile / 100.0).item())


def detect_anomaly(recon_error: float, threshold: float) -> bool:
    return recon_error > threshold
