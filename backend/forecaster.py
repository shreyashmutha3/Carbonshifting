"""
CarbonShiftAI — ML Forecasting Engine
Carbon intensity forecasting using XGBoost and LSTM ensemble.
Falls back gracefully if ML libraries are unavailable.
"""

from __future__ import annotations

import math
import warnings
from datetime import datetime, timedelta, timezone

import numpy as np

# --- Optional ML imports with fallbacks ---
try:
    import xgboost as xgb
    HAS_XGB = True
except ImportError:
    HAS_XGB = False

try:
    import torch
    import torch.nn as nn
    HAS_TORCH = True
except ImportError:
    HAS_TORCH = False

try:
    from sklearn.preprocessing import MinMaxScaler
    HAS_SKLEARN = True
except ImportError:
    HAS_SKLEARN = False

warnings.filterwarnings("ignore", category=UserWarning)


# ---------------------------------------------------------------------------
# Synthetic training data
# ---------------------------------------------------------------------------

def generate_training_data(zone: str = "IN", days: int = 7) -> list[dict]:
    """Generate synthetic hourly carbon intensity data for training."""
    now = datetime.now(timezone.utc)
    base = hash(zone) % 200 + 400
    amplitude = 100 + hash(zone) % 80
    data = []
    for i in range(days * 24):
        t = now - timedelta(hours=days * 24 - 1 - i)
        hour = t.hour
        dow = t.weekday()
        # Diurnal + weekly pattern + noise
        diurnal = amplitude * math.sin((hour - 6) * math.pi / 12)
        weekly = 30 * math.sin(dow * math.pi / 3.5)
        noise = (hash((zone, i, days)) % 60) - 30
        intensity = max(50, base + diurnal + weekly + noise)
        data.append({
            "datetime": t.isoformat(),
            "carbonIntensity": round(intensity, 1),
            "hour": hour,
            "day_of_week": dow,
        })
    return data


# ---------------------------------------------------------------------------
# Feature Engineering
# ---------------------------------------------------------------------------

def _build_features(data: list[dict]) -> tuple[np.ndarray, np.ndarray]:
    """Build feature matrix from timestamped intensity data.

    Features: hour_sin, hour_cos, dow_sin, dow_cos, lag_1, lag_3, lag_6,
    lag_12, rolling_mean_6, rolling_std_6
    """
    intensities = np.array([d["carbonIntensity"] for d in data], dtype=float)
    n = len(intensities)
    features = []

    for i in range(24, n):  # need at least 24 lags
        dt = datetime.fromisoformat(data[i]["datetime"].replace("Z", "+00:00"))
        hour = dt.hour
        dow = dt.weekday()

        feat = [
            math.sin(2 * math.pi * hour / 24),
            math.cos(2 * math.pi * hour / 24),
            math.sin(2 * math.pi * dow / 7),
            math.cos(2 * math.pi * dow / 7),
            intensities[i - 1],      # lag 1h
            intensities[i - 3],      # lag 3h
            intensities[i - 6],      # lag 6h
            intensities[i - 12],     # lag 12h
            intensities[i - 24],     # lag 24h
            np.mean(intensities[i - 6:i]),   # rolling mean 6h
            np.std(intensities[i - 6:i]),    # rolling std 6h
        ]
        features.append(feat)

    X = np.array(features, dtype=float)
    y = intensities[24:]
    return X, y


# ---------------------------------------------------------------------------
# XGBoost Model
# ---------------------------------------------------------------------------

class XGBoostForecaster:
    """XGBoost-based carbon intensity forecaster."""

    def __init__(self):
        self.model = None
        self.trained = False

    def train(self, data: list[dict]) -> dict:
        """Train XGBoost on historical data."""
        if not HAS_XGB:
            return {"status": "error", "message": "xgboost not installed"}

        X, y = _build_features(data)
        if len(X) < 10:
            return {"status": "error", "message": "Not enough data"}

        split = int(len(X) * 0.85)
        X_train, X_val = X[:split], X[split:]
        y_train, y_val = y[:split], y[split:]

        self.model = xgb.XGBRegressor(
            n_estimators=100,
            max_depth=5,
            learning_rate=0.1,
            subsample=0.8,
            random_state=42,
        )
        self.model.fit(
            X_train, y_train,
            eval_set=[(X_val, y_val)],
            verbose=False,
        )
        self.trained = True

        val_pred = self.model.predict(X_val)
        mae = float(np.mean(np.abs(val_pred - y_val)))
        rmse = float(np.sqrt(np.mean((val_pred - y_val) ** 2)))

        return {
            "status": "trained",
            "model": "XGBoost",
            "training_samples": len(X_train),
            "val_mae": round(mae, 2),
            "val_rmse": round(rmse, 2),
        }

    def predict_next(self, data: list[dict], hours: int = 24) -> list[dict]:
        """Predict next N hours using trained XGBoost."""
        if not self.trained or not self.model:
            return []

        intensities = [d["carbonIntensity"] for d in data]
        last_dt = datetime.fromisoformat(
            data[-1]["datetime"].replace("Z", "+00:00")
        )
        predictions = []

        working = list(intensities)
        for i in range(hours):
            future_dt = last_dt + timedelta(hours=i + 1)
            hour = future_dt.hour
            dow = future_dt.weekday()
            n = len(working)

            feat = np.array([[
                math.sin(2 * math.pi * hour / 24),
                math.cos(2 * math.pi * hour / 24),
                math.sin(2 * math.pi * dow / 7),
                math.cos(2 * math.pi * dow / 7),
                working[-1],
                working[-3] if n >= 3 else working[-1],
                working[-6] if n >= 6 else working[-1],
                working[-12] if n >= 12 else working[-1],
                working[-24] if n >= 24 else working[-1],
                float(np.mean(working[-6:])),
                float(np.std(working[-6:])),
            ]])

            pred = float(self.model.predict(feat)[0])
            pred = max(30, pred)
            working.append(pred)
            predictions.append({
                "datetime": future_dt.isoformat(),
                "predicted_intensity": round(pred, 1),
                "model": "XGBoost",
            })

        return predictions


# ---------------------------------------------------------------------------
# LSTM Model
# ---------------------------------------------------------------------------

class LSTMForecaster:
    """PyTorch LSTM-based carbon intensity forecaster."""

    def __init__(self, seq_length: int = 12, hidden_size: int = 32):
        self.seq_length = seq_length
        self.hidden_size = hidden_size
        self.model = None
        self.scaler_min = 0.0
        self.scaler_max = 1.0
        self.trained = False

    def _scale(self, arr: np.ndarray) -> np.ndarray:
        return (arr - self.scaler_min) / max(self.scaler_max - self.scaler_min, 1e-8)

    def _inverse_scale(self, arr: np.ndarray) -> np.ndarray:
        return arr * (self.scaler_max - self.scaler_min) + self.scaler_min

    def train(self, data: list[dict], epochs: int = 30) -> dict:
        """Train LSTM on historical intensity sequences."""
        if not HAS_TORCH:
            return {"status": "error", "message": "PyTorch not installed"}

        intensities = np.array(
            [d["carbonIntensity"] for d in data], dtype=np.float32
        )
        if len(intensities) < self.seq_length + 10:
            return {"status": "error", "message": "Not enough data"}

        # Scale data
        self.scaler_min = float(intensities.min())
        self.scaler_max = float(intensities.max())
        scaled = self._scale(intensities)

        # Create sequences
        X_seqs, y_seqs = [], []
        for i in range(len(scaled) - self.seq_length):
            X_seqs.append(scaled[i:i + self.seq_length])
            y_seqs.append(scaled[i + self.seq_length])

        X = torch.FloatTensor(np.array(X_seqs)).unsqueeze(-1)  # (N, seq, 1)
        y = torch.FloatTensor(np.array(y_seqs)).unsqueeze(-1)  # (N, 1)

        # Split
        split = int(len(X) * 0.85)
        X_train, X_val = X[:split], X[split:]
        y_train, y_val = y[:split], y[split:]

        # Build model
        self.model = _LSTMNet(
            input_size=1,
            hidden_size=self.hidden_size,
            output_size=1,
        )
        optimizer = torch.optim.Adam(self.model.parameters(), lr=0.005)
        loss_fn = nn.MSELoss()

        # Train
        self.model.train()
        for epoch in range(epochs):
            optimizer.zero_grad()
            output = self.model(X_train)
            loss = loss_fn(output, y_train)
            loss.backward()
            optimizer.step()

        # Validate
        self.model.eval()
        with torch.no_grad():
            val_pred = self.model(X_val).numpy().flatten()
            val_actual = y_val.numpy().flatten()
            val_pred_orig = self._inverse_scale(val_pred)
            val_actual_orig = self._inverse_scale(val_actual)
            mae = float(np.mean(np.abs(val_pred_orig - val_actual_orig)))
            rmse = float(np.sqrt(np.mean((val_pred_orig - val_actual_orig) ** 2)))

        self.trained = True
        return {
            "status": "trained",
            "model": "LSTM",
            "training_samples": len(X_train),
            "epochs": epochs,
            "val_mae": round(mae, 2),
            "val_rmse": round(rmse, 2),
        }

    def predict_next(self, data: list[dict], hours: int = 24) -> list[dict]:
        """Predict next N hours using trained LSTM."""
        if not self.trained or not self.model or not HAS_TORCH:
            return []

        intensities = np.array(
            [d["carbonIntensity"] for d in data], dtype=np.float32
        )
        last_dt = datetime.fromisoformat(
            data[-1]["datetime"].replace("Z", "+00:00")
        )

        scaled = self._scale(intensities)
        seq = list(scaled[-self.seq_length:])
        predictions = []

        self.model.eval()
        with torch.no_grad():
            for i in range(hours):
                x = torch.FloatTensor([seq[-self.seq_length:]]).unsqueeze(-1)
                pred_scaled = self.model(x).item()
                pred_value = float(self._inverse_scale(np.array([pred_scaled]))[0])
                pred_value = max(30, pred_value)
                seq.append(pred_scaled)

                future_dt = last_dt + timedelta(hours=i + 1)
                predictions.append({
                    "datetime": future_dt.isoformat(),
                    "predicted_intensity": round(pred_value, 1),
                    "model": "LSTM",
                })

        return predictions


class _LSTMNet(nn.Module if HAS_TORCH else object):
    """Simple single-layer LSTM for time series."""

    def __init__(self, input_size=1, hidden_size=32, output_size=1):
        if not HAS_TORCH:
            return
        super().__init__()
        self.lstm = nn.LSTM(input_size, hidden_size, batch_first=True)
        self.fc = nn.Linear(hidden_size, output_size)

    def forward(self, x):
        lstm_out, _ = self.lstm(x)
        last_hidden = lstm_out[:, -1, :]
        return self.fc(last_hidden)


# ---------------------------------------------------------------------------
# Ensemble Forecaster
# ---------------------------------------------------------------------------

class CarbonForecaster:
    """Ensemble forecaster combining XGBoost and LSTM predictions."""

    def __init__(self):
        self.xgb = XGBoostForecaster()
        self.lstm = LSTMForecaster(seq_length=12, hidden_size=32)
        self.xgb_weight = 0.5
        self.lstm_weight = 0.5
        self.training_metrics: dict = {}

    def train(self, history: list[dict], zone: str = "IN") -> dict:
        """Train both models. Augments with synthetic data if needed."""
        # Ensure enough data
        if len(history) < 48:
            synthetic = generate_training_data(zone, days=7)
            training_data = synthetic + history
        else:
            training_data = history

        results = {"zone": zone, "models": {}}

        # Train XGBoost
        xgb_result = self.xgb.train(training_data)
        results["models"]["xgboost"] = xgb_result

        # Train LSTM
        lstm_result = self.lstm.train(training_data)
        results["models"]["lstm"] = lstm_result

        # Adjust weights based on validation performance
        xgb_ok = xgb_result.get("status") == "trained"
        lstm_ok = lstm_result.get("status") == "trained"

        if xgb_ok and lstm_ok:
            xgb_mae = xgb_result.get("val_mae", 999)
            lstm_mae = lstm_result.get("val_mae", 999)
            total = xgb_mae + lstm_mae
            if total > 0:
                # Give more weight to better model
                self.xgb_weight = round(1 - xgb_mae / total, 3)
                self.lstm_weight = round(1 - lstm_mae / total, 3)
            results["ensemble_weights"] = {
                "xgboost": self.xgb_weight,
                "lstm": self.lstm_weight,
            }
        elif xgb_ok:
            self.xgb_weight = 1.0
            self.lstm_weight = 0.0
        elif lstm_ok:
            self.xgb_weight = 0.0
            self.lstm_weight = 1.0

        self.training_metrics = results
        return results

    def predict(self, history: list[dict], hours: int = 24) -> dict:
        """Generate ensemble forecast for next N hours."""
        xgb_preds = self.xgb.predict_next(history, hours) if self.xgb.trained else []
        lstm_preds = self.lstm.predict_next(history, hours) if self.lstm.trained else []

        # Ensemble blend
        ensemble = []
        last_dt = datetime.fromisoformat(
            history[-1]["datetime"].replace("Z", "+00:00")
        )

        for i in range(hours):
            future_dt = last_dt + timedelta(hours=i + 1)
            xgb_val = xgb_preds[i]["predicted_intensity"] if i < len(xgb_preds) else None
            lstm_val = lstm_preds[i]["predicted_intensity"] if i < len(lstm_preds) else None

            if xgb_val is not None and lstm_val is not None:
                blended = self.xgb_weight * xgb_val + self.lstm_weight * lstm_val
                model_used = "Ensemble"
                confidence = 0.85
            elif xgb_val is not None:
                blended = xgb_val
                model_used = "XGBoost"
                confidence = 0.70
            elif lstm_val is not None:
                blended = lstm_val
                model_used = "LSTM"
                confidence = 0.65
            else:
                # Fallback: use last known value with decay
                blended = history[-1]["carbonIntensity"]
                model_used = "Fallback"
                confidence = 0.3

            ensemble.append({
                "datetime": future_dt.isoformat(),
                "predicted_intensity": round(blended, 1),
                "model_used": model_used,
                "confidence": confidence,
            })

        return {
            "predictions": ensemble,
            "xgboost_predictions": xgb_preds,
            "lstm_predictions": lstm_preds,
            "models_available": {
                "xgboost": HAS_XGB and self.xgb.trained,
                "lstm": HAS_TORCH and self.lstm.trained,
            },
            "weights": {
                "xgboost": self.xgb_weight,
                "lstm": self.lstm_weight,
            },
            "training_metrics": self.training_metrics,
        }


# Module-level forecaster instance (shared across requests)
_forecaster: CarbonForecaster | None = None


def get_forecaster() -> CarbonForecaster:
    """Get or create the singleton forecaster."""
    global _forecaster
    if _forecaster is None:
        _forecaster = CarbonForecaster()
    return _forecaster
