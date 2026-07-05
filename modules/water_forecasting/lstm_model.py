"""
LSTM Water Level Forecaster
Uses 30-day look-back window to predict next-day storage_mcm.
Architecture: 2-layer stacked LSTM with dropout + dense output.
"""

import numpy as np
import pandas as pd
import os, sys, pickle
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from utils.preprocessor import (
    build_water_features, time_split,
    scale_features, scale_target, make_sequences,
)
from utils.metrics import evaluate_model
from config.settings import MODEL_DIR
from config.constants import TARGET_WATER

SEQ_LEN = 30  # look-back window in days

# Feature columns used by LSTM
LSTM_FEATURES = [
    "storage_mcm", "inflow_mcm", "outflow_mcm", "rainfall_mm",
    "temperature_c", "evaporation_mcm",
    "month_sin", "month_cos", "doy_sin", "doy_cos", "season",
    "storage_mcm_lag1", "storage_mcm_lag3", "storage_mcm_lag7",
    "inflow_mcm_lag1",  "inflow_mcm_lag3",  "inflow_mcm_lag7",
    "inflow_mcm_roll7_mean",  "inflow_mcm_roll14_mean",
    "rainfall_mm_roll7_mean", "rainfall_mm_roll14_mean",
]


class LSTMWaterForecaster:
    """
    Stacked LSTM for reservoir storage forecasting.

    Training:
        forecaster = LSTMWaterForecaster()
        forecaster.fit(df)
        forecaster.save("lstm_water.pkl")

    Inference:
        forecaster.load("lstm_water.pkl")
        preds = forecaster.predict(df_recent)
    """

    def __init__(self, seq_len=SEQ_LEN, epochs=30, batch_size=64,
                 lstm_units=(64, 32), dropout=0.2):
        self.seq_len    = seq_len
        self.epochs     = epochs
        self.batch_size = batch_size
        self.lstm_units = lstm_units
        self.dropout    = dropout
        self.model      = None
        self.feat_scaler = None
        self.tgt_scaler  = None
        self.feature_cols = None
        self.history_     = None

    def _build_model(self, n_features):
        """Build stacked LSTM. Import TF inside to make the file importable without TF."""
        from tensorflow.keras.models import Sequential
        from tensorflow.keras.layers import LSTM, Dense, Dropout
        from tensorflow.keras.optimizers import Adam

        model = Sequential([
            LSTM(self.lstm_units[0], return_sequences=True,
                 input_shape=(self.seq_len, n_features)),
            Dropout(self.dropout),
            LSTM(self.lstm_units[1], return_sequences=False),
            Dropout(self.dropout),
            Dense(16, activation="relu"),
            Dense(1),
        ])
        model.compile(optimizer=Adam(learning_rate=1e-3), loss="mse")
        return model

    def fit(self, df: pd.DataFrame, verbose=1):
        """
        Full pipeline:
        1. Feature engineering
        2. Train/val/test split
        3. Scale features + target
        4. Build sequences
        5. Train LSTM
        6. Evaluate on test set
        """
        from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau

        print("\n[LSTM] Building features ...")
        df_feat = build_water_features(df)

        # Keep only columns that exist after feature engineering
        self.feature_cols = [c for c in LSTM_FEATURES if c in df_feat.columns]
        print(f"  Features: {len(self.feature_cols)}")

        train, val, test = time_split(df_feat)

        # Scale — fit ONLY on train
        X_tr_s, X_v_s, X_te_s, self.feat_scaler = scale_features(
            train[self.feature_cols].values,
            val[self.feature_cols].values,
            test[self.feature_cols].values,
        )
        y_tr_s, y_v_s, y_te_s, self.tgt_scaler = scale_target(
            train[TARGET_WATER], val[TARGET_WATER], test[TARGET_WATER]
        )

        # Build sequences
        X_train, y_train = make_sequences(X_tr_s, y_tr_s, self.seq_len)
        X_val,   y_val   = make_sequences(X_v_s,  y_v_s,  self.seq_len)
        X_test,  y_test  = make_sequences(X_te_s, y_te_s, self.seq_len)

        print(f"  Sequences — train:{X_train.shape} val:{X_val.shape} test:{X_test.shape}")

        self.model = self._build_model(len(self.feature_cols))
        self.model.summary()

        callbacks = [
            EarlyStopping(patience=5, restore_best_weights=True, monitor="val_loss"),
            ReduceLROnPlateau(factor=0.5, patience=3, monitor="val_loss"),
        ]

        print("\n[LSTM] Training ...")
        self.history_ = self.model.fit(
            X_train, y_train,
            validation_data=(X_val, y_val),
            epochs=self.epochs,
            batch_size=self.batch_size,
            callbacks=callbacks,
            verbose=verbose,
        )

        # Evaluate
        y_pred_s = self.model.predict(X_test).flatten()
        y_pred   = self.tgt_scaler.inverse_transform(y_pred_s.reshape(-1,1)).flatten()
        y_true   = self.tgt_scaler.inverse_transform(y_te_s.reshape(-1,1)).flatten()
        self.test_metrics_ = evaluate_model(y_true, y_pred, "LSTM")
        return self

    def predict(self, df: pd.DataFrame) -> np.ndarray:
        """
        Predict storage_mcm for each day in df (after feature engineering).
        Returns raw predictions in original scale.
        """
        df_feat = build_water_features(df)
        X = self.feat_scaler.transform(df_feat[self.feature_cols].values)
        if len(X) < self.seq_len:
            raise ValueError(f"Need at least {self.seq_len} rows for prediction.")
        sequences = np.array([X[i-self.seq_len:i] for i in range(self.seq_len, len(X)+1)])
        pred_s = self.model.predict(sequences).flatten()
        return self.tgt_scaler.inverse_transform(pred_s.reshape(-1,1)).flatten()

    def forecast_future(self, df: pd.DataFrame, horizon=90) -> pd.DataFrame:
        """
        Autoregressively forecast `horizon` days beyond the last date in df.
        Returns DataFrame with columns: date, storage_mcm_forecast.

        Note: future rainfall/inflow are held at 30-day rolling mean (naive assumption).
        For production, replace with IMD forecast data.
        """
        df_feat = build_water_features(df)
        X_all   = self.feat_scaler.transform(df_feat[self.feature_cols].values)

        # Start from last SEQ_LEN rows
        window    = list(X_all[-self.seq_len:])
        forecasts = []
        last_date = df["date"].max()

        for d in range(horizon):
            seq       = np.array(window[-self.seq_len:]).reshape(1, self.seq_len, -1)
            pred_s    = self.model.predict(seq, verbose=0).flatten()[0]
            pred_val  = float(self.tgt_scaler.inverse_transform([[pred_s]])[0][0])
            forecasts.append({
                "date":                last_date + pd.Timedelta(days=d+1),
                "storage_mcm_forecast": round(pred_val, 2),
            })
            # Shift window: append prediction row (simplified — keeps other features constant)
            new_row = window[-1].copy()
            # Update storage_mcm position (index 0 in feature list)
            if "storage_mcm" in self.feature_cols:
                idx = self.feature_cols.index("storage_mcm")
                new_row[idx] = pred_s
            window.append(new_row)

        return pd.DataFrame(forecasts)

    def save(self, filename="lstm_water"):
        """Save model weights + scalers to MODEL_DIR."""
        os.makedirs(MODEL_DIR, exist_ok=True)
        model_path = os.path.join(MODEL_DIR, f"{filename}.keras")
        meta_path  = os.path.join(MODEL_DIR, f"{filename}_meta.pkl")
        self.model.save(model_path)
        with open(meta_path, "wb") as f:
            pickle.dump({
                "feat_scaler":  self.feat_scaler,
                "tgt_scaler":   self.tgt_scaler,
                "feature_cols": self.feature_cols,
                "seq_len":      self.seq_len,
                "test_metrics": self.test_metrics_,
            }, f)
        print(f"  Saved → {model_path}")
        print(f"  Saved → {meta_path}")

    def load(self, filename="lstm_water"):
        """Load model weights + scalers from MODEL_DIR."""
        from tensorflow.keras.models import load_model
        model_path = os.path.join(MODEL_DIR, f"{filename}.keras")
        meta_path  = os.path.join(MODEL_DIR, f"{filename}_meta.pkl")
        self.model = load_model(model_path)
        with open(meta_path, "rb") as f:
            meta = pickle.load(f)
        self.feat_scaler  = meta["feat_scaler"]
        self.tgt_scaler   = meta["tgt_scaler"]
        self.feature_cols = meta["feature_cols"]
        self.seq_len      = meta["seq_len"]
        self.test_metrics_= meta["test_metrics"]
        print(f"  Loaded LSTM from {model_path}")
        return self