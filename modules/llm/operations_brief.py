import os, sys
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from modules.llm.prompt_templates import DAILY_BRIEF_TEMPLATE, RISK_ALERT_TEMPLATE
from config.settings import GEMINI_API_KEY


class OperationsBriefGenerator:
    """
    LangChain + Gemini generates plain-English daily operations brief.
    Falls back to rule-based summary if API key not set.
    """

    def __init__(self):
        self.llm      = None
        self.has_llm  = False
        self._init_llm()

    def _init_llm(self):
        if not GEMINI_API_KEY:
            print("  No GEMINI_API_KEY — using rule-based fallback.")
            return
        try:
            from langchain_google_genai import ChatGoogleGenerativeAI
            self.llm     = ChatGoogleGenerativeAI(
                model="gemini-1.5-flash",
                google_api_key=GEMINI_API_KEY,
                temperature=0.3,
                max_output_tokens=400,
            )
            self.has_llm = True
            print("  Gemini LLM initialized.")
        except Exception as e:
            print(f"  LLM init failed: {e} — using fallback.")

    def generate_daily_brief(self,
                              reservoir_name: str,
                              current_row: pd.Series,
                              forecast_df: pd.DataFrame,
                              risk_report: dict,
                              scenario_result: dict) -> str:
        """
        Generate daily operations brief.
        current_row: latest row from reservoir_data
        forecast_df: 90-day storage forecast
        risk_report: from RiskAlertEngine.run_all()
        scenario_result: from run_both_scenarios()
        """
        # Determine storage trend
        if len(forecast_df) >= 7:
            trend_val = (forecast_df["storage_pct_forecast"].iloc[6] -
                         forecast_df["storage_pct_forecast"].iloc[0])
            storage_trend = (f"Rising (+{trend_val:.1f}% over 7 days)"
                             if trend_val > 1 else
                             f"Falling ({trend_val:.1f}% over 7 days)"
                             if trend_val < -1 else "Stable")
        else:
            storage_trend = "Stable"

        params = {
            "reservoir_name":    reservoir_name,
            "date":              pd.Timestamp.today().strftime("%d %b %Y"),
            "state":             current_row.get("state", "N/A"),
            "storage_pct":       float(current_row.get("storage_pct", 0)),
            "capacity_mcm":      int(current_row.get("capacity_mcm", 0)),
            "generation_mw":     float(current_row.get("generation_mw", 0)),
            "installed_mw":      int(current_row.get("installed_mw", 0)),
            "load_factor":       float(current_row.get("generation_mw", 0)) /
                                 max(1, float(current_row.get("installed_mw", 1))),
            "inflow_mcm":        float(current_row.get("inflow_mcm", 0)),
            "outflow_mcm":       float(current_row.get("outflow_mcm", 0)),
            "forecast_min":      forecast_df["storage_pct_forecast"].min(),
            "forecast_max":      forecast_df["storage_pct_forecast"].max(),
            "storage_trend":     storage_trend,
            "overall_risk":      risk_report.get("overall_risk", "Low"),
            "drought_alert":     str(risk_report["drought"]["triggered"]),
            "flood_alert":       str(risk_report["flood"]["triggered"]),
            "recommended_scenario": (
                "Power Priority" if risk_report["overall_risk"] in ["Low","Moderate"]
                else "Water Security"
            ),
            "power_gen_gwh":     scenario_result["power"]["total_generation_gwh"],
            "water_gen_gwh":     scenario_result["water"]["total_generation_gwh"],
            "revenue_diff_cr":   scenario_result["trade_off"]["extra_revenue_cr"],
        }

        prompt = DAILY_BRIEF_TEMPLATE.format(**params)

        if self.has_llm:
            try:
                response = self.llm.invoke(prompt)
                return response.content
            except Exception as e:
                print(f"  LLM call failed: {e} — using fallback.")

        return self._fallback_brief(params)

    def generate_risk_alert_summary(self, alert: dict) -> str:
        """Generate 3-bullet risk alert summary."""
        prompt = RISK_ALERT_TEMPLATE.format(
            reservoir_name=alert.get("reservoir", "N/A"),
            alert_type=alert.get("type", "N/A"),
            severity=alert.get("severity", "N/A"),
            details=alert.get("recommendation", "N/A"),
            days=alert.get("days_to_drought", alert.get("breach_date", "N/A")),
            recommendation=alert.get("recommendation", "Monitor closely."),
        )
        if self.has_llm:
            try:
                return self.llm.invoke(prompt).content
            except Exception:
                pass
        return alert.get("recommendation", "No recommendation available.")

    def _fallback_brief(self, p: dict) -> str:
        """Rule-based brief when LLM unavailable."""
        return f"""
DAILY OPERATIONS BRIEF — {p['reservoir_name']} | {p['date']}

1. OPERATIONAL SUMMARY
   Storage at {p['storage_pct']:.1f}% with {p['generation_mw']:.0f} MW generation
   ({p['load_factor']:.0%} load factor). Inflow: {p['inflow_mcm']:.1f} MCM/day.

2. KEY RISK
   Overall risk level: {p['overall_risk']}.
   Drought alert: {p['drought_alert']} | Flood alert: {p['flood_alert']}.

3. RECOMMENDED ACTION
   Run {p['recommended_scenario']} scenario.
   Target outflow: {p['inflow_mcm']*0.65:.1f} MCM/day to maintain storage band.

4. 7-DAY OUTLOOK
   Storage forecast: {p['forecast_min']:.1f}%–{p['forecast_max']:.1f}% range.
   Power Priority generates {p['power_gen_gwh']:.2f} GWh vs
   {p['water_gen_gwh']:.2f} GWh under Water Security over 30 days.
""".strip()