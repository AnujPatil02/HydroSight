"""
Prompt templates for LangChain + Gemini operations brief generation.
"""

DAILY_BRIEF_TEMPLATE = """
You are an expert hydropower dam operations analyst for India.
Generate a concise Daily Operations Brief for dam operators.

Dam: {reservoir_name}
Date: {date}
State: {state}

CURRENT STATUS:
- Storage: {storage_pct:.1f}% of {capacity_mcm:,} MCM capacity
- Generation: {generation_mw:.0f} MW (Installed: {installed_mw} MW)
- Load Factor: {load_factor:.1%}
- Inflow: {inflow_mcm:.1f} MCM/day
- Outflow: {outflow_mcm:.1f} MCM/day

90-DAY FORECAST:
- Forecast storage range: {forecast_min:.1f}% to {forecast_max:.1f}%
- Trend: {storage_trend}

RISK ALERTS:
- Overall Risk: {overall_risk}
- Drought Alert: {drought_alert}
- Flood Alert: {flood_alert}

OPTIMIZATION SCENARIO:
- Recommended: {recommended_scenario}
- 30-day generation (Power Priority): {power_gen_gwh:.2f} GWh
- 30-day generation (Water Security): {water_gen_gwh:.2f} GWh
- Revenue difference: ₹{revenue_diff_cr:.2f} Cr

Generate a structured brief with:
1. Today's Operational Summary (2 sentences)
2. Key Risk to Monitor (1 sentence)
3. Recommended Release Action (1 sentence with MCM/day figure)
4. 7-Day Outlook (2 sentences)

Be specific, use numbers, write for a dam operator not an analyst.
Keep total response under 200 words.
"""

RISK_ALERT_TEMPLATE = """
You are a water resource risk officer.
Summarize this risk alert for a dam operator in 3 bullet points.

Reservoir: {reservoir_name}
Alert Type: {alert_type}
Severity: {severity}
Details: {details}
Days until event: {days}
Recommended action: {recommendation}

Format:
- SITUATION: (what is happening)
- IMPACT: (generation/revenue/water security impact)
- ACTION: (specific immediate action with numbers)
"""

AQUALENS_REPORT_TEMPLATE = """
You are a corporate ESG water risk analyst.
Generate a brief water risk assessment for this company.

Company: {company_name}
Sector: {sector}
Basin: {basin}
Water Risk Score: {risk_score:.1f}/100
Risk Category: {risk_category}

Risk Drivers:
- Basin Stress: {basin_stress:.1f}/10
- Groundwater Depletion: {gw_depletion:.1f}/10
- Rainfall Deficit: {rainfall_deficit:.1f}/10
- Disclosure Quality: {disclosure:.1f}/10

BRSR Filed: {brsr_filed}
Annual Water Withdrawal: {withdrawal:.1f} MCM

Write a 3-paragraph assessment:
1. Overall risk profile and primary driver
2. Peer comparison within {sector} sector
3. Two specific recommendations to reduce water risk score

Keep it under 150 words. Use INR and Indian regulatory context.
"""