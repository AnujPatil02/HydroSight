import pandas as pd
import numpy as np
import pickle, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from utils.data_loader import load_groundwater_data
from utils.metrics import evaluate_model
from config.settings import MODEL_DIR


class GroundwaterForecaster:
    """
    Forecasts district groundwater depth to 2030 using Prophet.
    One model per district.
    """

    def __init__(self):
        self.models   = {}   # district → fitted Prophet model
        self.metadata = {}

    def fit_all(self, districts: list = None):
        try:
            from prophet import Prophet
        except ImportError:
            raise ImportError("pip install prophet")

        df = load_groundwater_data()
        # Convert quarterly to approximate date
        df["date"] = pd.to_datetime(
            df["year"].astype(str) + "-" +
            (df["quarter"] * 3 - 2).astype(str) + "-01"
        )

        if districts is None:
            districts = df["district"].unique().tolist()

        for district in districts:
            ddf = df[df["district"] == district].sort_values("date")
            if len(ddf) < 8:
                continue

            prophet_df = ddf.rename(columns={
                "date": "ds",
                "groundwater_depth_mbgl": "y"
            })[["ds", "y", "recharge_mm", "extraction_mcm"]]

            m = Prophet(
                yearly_seasonality=True,
                changepoint_prior_scale=0.05,
                seasonality_mode="additive",
            )
            m.add_regressor("recharge_mm")
            m.add_regressor("extraction_mcm")
            m.fit(prophet_df)

            self.models[district] = m
            self.metadata[district] = {
                "basin":             ddf["basin"].iloc[0],
                "state":             ddf["state"].iloc[0],
                "current_depth":     ddf["groundwater_depth_mbgl"].iloc[-1],
                "depletion_rate":    ddf["depletion_rate_m_per_year"].iloc[0],
            }

        print(f"  Trained groundwater models for {len(self.models)} districts")
        return self

    def forecast_district(self, district: str,
                          until_year: int = 2030) -> pd.DataFrame:
        if district not in self.models:
            raise ValueError(f"No model for district: {district}")

        m     = self.models[district]
        today = pd.Timestamp.today()
        end   = pd.Timestamp(f"{until_year}-12-31")
        periods = max(1, (end - today).days // 90)  # quarterly

        future = m.make_future_dataframe(periods=periods, freq="QS")
        future["recharge_mm"]   = 80.0   # avg assumption
        future["extraction_mcm"]= self.metadata[district]["current_depth"] * 1.2

        fc = m.predict(future)
        result = fc[["ds", "yhat", "yhat_lower", "yhat_upper"]].copy()
        result.columns = ["date", "depth_forecast_mbgl",
                          "depth_lower", "depth_upper"]
        result["depth_forecast_mbgl"] = result["depth_forecast_mbgl"].clip(lower=0)
        result["district"] = district
        result["stress_level"] = result["depth_forecast_mbgl"].apply(
            lambda d: "Critical" if d > 30 else
                      "High"     if d > 20 else
                      "Moderate" if d > 12 else "Low"
        )
        return result[result["date"] >= today].reset_index(drop=True)

    def forecast_all(self, until_year: int = 2030) -> pd.DataFrame:
        frames = []
        for district in self.models:
            try:
                frames.append(self.forecast_district(district, until_year))
            except Exception as e:
                print(f"  Skipping {district}: {e}")
        return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()

    def get_critical_districts(self, by_year: int = 2030) -> pd.DataFrame:
        """Districts forecast to reach Critical stress by given year."""
        all_fc = self.forecast_all(until_year=by_year)
        if all_fc.empty:
            return pd.DataFrame()
        critical = all_fc[all_fc["stress_level"] == "Critical"].groupby("district").agg(
            first_critical_date=("date", "min"),
            max_depth=("depth_forecast_mbgl", "max"),
            basin=("district", lambda x: self.metadata[x.iloc[0]]["basin"]),
        ).reset_index()
        return critical.sort_values("first_critical_date")

    def save(self, filename="groundwater_models"):
        path = os.path.join(MODEL_DIR, f"{filename}.pkl")
        os.makedirs(MODEL_DIR, exist_ok=True)
        with open(path, "wb") as f:
            pickle.dump({"models": self.models, "metadata": self.metadata}, f)
        print(f"  Saved → {path}")

    def load(self, filename="groundwater_models"):
        path = os.path.join(MODEL_DIR, f"{filename}.pkl")
        with open(path, "rb") as f:
            d = pickle.load(f)
        self.models   = d["models"]
        self.metadata = d["metadata"]
        return self