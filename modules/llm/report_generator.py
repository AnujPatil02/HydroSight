import os, sys, textwrap
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from modules.llm.prompt_templates import AQUALENS_REPORT_TEMPLATE
from modules.llm.operations_brief import OperationsBriefGenerator
from config.settings import GEMINI_API_KEY


class ReportGenerator:
    """
    Generates AquaLens corporate water risk reports.
    Uses same Gemini LLM instance as OperationsBriefGenerator.
    """

    def __init__(self):
        self.brief_gen = OperationsBriefGenerator()

    def generate_company_report(self, risk_scorecard: dict) -> str:
        """
        risk_scorecard: output of WaterRiskScorer.score_company()
        """
        c = risk_scorecard
        comp = c.get("components", {})

        prompt = AQUALENS_REPORT_TEMPLATE.format(
            company_name     = c["company"],
            sector           = c["sector"],
            basin            = c["basin"],
            risk_score       = c["water_risk_score"],
            risk_category    = c["risk_category"],
            basin_stress     = comp.get("basin_stress", 5),
            gw_depletion     = comp.get("gw_depletion", 5),
            rainfall_deficit = comp.get("rainfall_deficit", 5),
            disclosure       = comp.get("disclosure", 5),
            brsr_filed       = c.get("brsr_disclosed", False),
            withdrawal       = c.get("annual_withdrawal", 0),
        )

        if self.brief_gen.has_llm:
            try:
                return self.brief_gen.llm.invoke(prompt).content
            except Exception as e:
                print(f"  LLM failed: {e}")

        return self._fallback_company_report(c)

    def _fallback_company_report(self, c: dict) -> str:
        comp = c.get("components", {})
        return textwrap.dedent(f"""
        WATER RISK ASSESSMENT — {c['company']}

        RISK PROFILE
        {c['company']} ({c['sector']}) scores {c['water_risk_score']:.1f}/100
        ({c['risk_category']} risk) operating in the {c['basin']} basin.
        Primary driver: basin stress score of {comp.get('basin_stress',0):.1f}/10.

        PEER COMPARISON
        Within the {c['sector']} sector, this company shows
        {'above' if c['water_risk_score'] > 50 else 'below'}-average water risk.
        BRSR disclosure: {'Filed' if c.get('brsr_disclosed') else 'Not Filed'}.

        RECOMMENDATIONS
        1. Reduce water withdrawal intensity through recycling and ZLD systems.
        2. Improve BRSR water section with withdrawal, recycling, and intensity data.
        """).strip()

    def export_pdf_report(self, content: str,
                           company_name: str,
                           out_dir: str = "data/processed") -> str:
        """
        Saves report as .txt (PDF generation requires additional libs).
        For PDF: pip install reportlab
        """
        os.makedirs(out_dir, exist_ok=True)
        slug = company_name.lower().replace(" ", "_")
        path = os.path.join(out_dir, f"water_risk_report_{slug}.txt")
        with open(path, "w") as f:
            f.write(content)
        print(f"  Report saved → {path}")
        return path