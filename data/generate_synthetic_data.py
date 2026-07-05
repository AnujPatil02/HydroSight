"""
HydroSight — Synthetic Data Generator
======================================
Generates realistic synthetic data for all 8 modules.
Run: python data/generate_synthetic_data.py

Output files (saved to data/processed/ and data/synthetic/):
  - reservoir_data.csv          -> Modules 1, 2, 3, 4
  - turbine_profiles.csv        -> Module 2
  - groundwater_data.csv        -> Module 5 (AquaLens)
  - corporate_water_risk.csv    -> Module 5 (AquaLens)
  - district_rainfall.csv       -> Modules 1, 4
  - reservoir_metadata.csv      -> All modules
"""

import pandas as pd
import numpy as np
import os
from datetime import datetime

# Reproducibility
np.random.seed(42)

# Output paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROC_DIR = os.path.join(BASE_DIR, "processed")
SYN_DIR  = os.path.join(BASE_DIR, "synthetic")
os.makedirs(PROC_DIR, exist_ok=True)
os.makedirs(SYN_DIR,  exist_ok=True)


# ─────────────────────────────────────────────────────────────────────────────
# RESERVOIR METADATA
# ─────────────────────────────────────────────────────────────────────────────

RESERVOIRS = [
    # (name, state, lat, lon, capacity_mcm, installed_mw, spillway_mcm_day)
    ("Bhakra Nangal",   "Punjab",       31.41, 76.43,  9340,  1325, 850),
    ("Sardar Sarovar",  "Gujarat",      21.83, 73.75,  9500,  1450, 900),
    ("Tehri Dam",       "Uttarakhand",  30.38, 78.48,  3540,  2400, 620),
    ("Hirakud",         "Odisha",       21.52, 83.87,  5818,   347, 500),
    ("Nagarjuna Sagar", "Telangana",    16.57, 79.32, 11472,   816, 980),
    ("Tungabhadra",     "Karnataka",    15.26, 76.33,  3722,   127, 320),
    ("Rihand",          "UP",           24.19, 83.02, 10600,   300, 750),
    ("Koyna",           "Maharashtra",  17.40, 73.75,  2797,  1960, 420),
    ("Srisailam",       "AP",           16.08, 78.88,  8722,  1670, 800),
    ("Indira Sagar",    "MP",           22.28, 76.47, 12165,  1000, 900),
]


# ─────────────────────────────────────────────────────────────────────────────
# HELPER FUNCTIONS
# ─────────────────────────────────────────────────────────────────────────────

def monsoon_factor(doy):
    """Seasonal multiplier based on Indian monsoon pattern (0.05 to 1.0)."""
    primary  = 0.5 + 0.5 * np.sin(2 * np.pi * (doy - 60) / 365)
    snowmelt = 0.15 * np.sin(2 * np.pi * (doy - 280) / 365)
    return np.clip(primary + snowmelt, 0.05, 1.0)


def add_noise(arr, pct=0.08):
    """Add Gaussian noise proportional to signal."""
    return arr * (1 + np.random.normal(0, pct, len(arr)))


def hydraulic_head(storage, capacity, max_head=100.0):
    """Net head (m) from storage level. sqrt curve = typical reservoir shape."""
    fill = np.clip(storage / capacity, 0.01, 1.0)
    return max_head * np.sqrt(fill)


def turbine_eta(flow_frac):
    """Turbine efficiency from flow fraction. Peaks at 0.85 (Francis turbine)."""
    eta = 0.90 - 2.5 * (np.clip(flow_frac, 0, 1.2) - 0.85) ** 2
    return float(np.clip(eta, 0.55, 0.92))


def compute_mw(storage, capacity, flow_mcm_day, installed_mw, max_head=100.0):
    """P = eta * rho * g * Q * H  (simplified, clamped to installed MW)."""
    head      = hydraulic_head(storage, capacity, max_head)
    flow_m3s  = (flow_mcm_day * 1e6) / 86400.0
    rated_m3s = installed_mw * 0.12
    ff        = np.clip(flow_m3s / (rated_m3s + 1e-6), 0.0, 1.2)
    eta       = turbine_eta(min(ff, 1.0))
    raw_mw    = eta * 9.81 * flow_m3s * head / 1000.0
    return float(np.clip(raw_mw, 0, installed_mw))


# ─────────────────────────────────────────────────────────────────────────────
# 1. RESERVOIR TIME-SERIES  (10 reservoirs × 3652 days)
# ─────────────────────────────────────────────────────────────────────────────

def gen_reservoir_data():
    dates   = pd.date_range("2015-01-01", "2024-12-31", freq="D")
    n       = len(dates)
    doy     = np.array([d.timetuple().tm_yday for d in dates])
    yr_idx  = np.array([d.year - 2015 for d in dates])

    print(f"  {n} days x {len(RESERVOIRS)} reservoirs = {n*len(RESERVOIRS):,} rows")
    all_dfs = []

    for name, state, lat, lon, cap, mw, spillway in RESERVOIRS:
        # Inflow: monsoon + 6-yr cycle + noise
        base_inflow = cap * 0.018 * monsoon_factor(doy)
        cycle       = 0.15 * np.sin(2 * np.pi * yr_idx / 6)
        inflow      = np.clip(add_noise(base_inflow * (1 + cycle), 0.12), 0, spillway * 1.2)

        rainfall    = np.clip(add_noise(40 * monsoon_factor(doy), 0.25), 0, 250)
        temperature = add_noise(25 + 10 * np.sin(2 * np.pi * (doy - 30) / 365), 0.05)

        # Storage simulation
        storage  = np.zeros(n)
        outflow  = np.zeros(n)
        evap     = np.zeros(n)
        storage[0] = cap * np.random.uniform(0.60, 0.80)

        for i in range(1, n):
            pct   = storage[i-1] / cap
            ev    = max(0, 0.0003 * temperature[i] * storage[i-1])
            evap[i] = ev

            if pct > 0.90:
                rel = inflow[i] + (storage[i-1] - 0.85*cap) * 0.3
            elif pct < 0.40:
                rel = max(0, inflow[i] * 0.3)
            else:
                rel = inflow[i] * np.random.uniform(0.50, 0.75)

            outflow[i] = np.clip(rel, 0, spillway)
            ns = storage[i-1] + inflow[i] - outflow[i] - ev
            storage[i] = np.clip(ns, cap*0.05, cap*0.98)

        flow_rate  = outflow * 0.6
        net_head   = hydraulic_head(storage, cap)
        gen_mw_raw = np.array([compute_mw(storage[i], cap, flow_rate[i], mw) for i in range(n)])
# Planned outages, grid curtailment, maintenance — realistic noise
        outage_mask = np.random.random(n) < 0.03   # 3% days with outage
        maint_mask  = np.random.random(n) < 0.05   # 5% days partial maintenance
        noise       = np.random.normal(1.0, 0.04, n)   # ±4% operational variance
        gen_mw      = gen_mw_raw * noise
        gen_mw[outage_mask] *= np.random.uniform(0, 0.1, outage_mask.sum())
        gen_mw[maint_mask]  *= np.random.uniform(0.5, 0.8, maint_mask.sum())
        gen_mw = np.clip(gen_mw, 0, mw)
        gen_mwh    = gen_mw * 24
        eta_arr    = np.array([
            turbine_eta(min(flow_rate[i]*1e6/86400 / (mw*0.12+1), 1.0)) for i in range(n)
        ])

        all_dfs.append(pd.DataFrame({
            "date":                    dates,
            "reservoir_name":          name,
            "state":                   state,
            "latitude":                lat,
            "longitude":               lon,
            "capacity_mcm":            cap,
            "installed_mw":            mw,
            "spillway_capacity_mcm_day": spillway,
            "storage_mcm":             np.round(storage, 2),
            "storage_pct":             np.round(storage/cap*100, 2),
            "inflow_mcm":              np.round(np.clip(inflow, 0, None), 2),
            "outflow_mcm":             np.round(outflow, 2),
            "evaporation_mcm":         np.round(evap, 2),
            "rainfall_mm":             np.round(np.clip(rainfall, 0, None), 1),
            "temperature_c":           np.round(temperature, 1),
            "water_level_m":           np.round(50 + 60*(storage/cap), 2),
            "net_head_m":              np.round(net_head, 2),
            "flow_rate_mcm_day":       np.round(flow_rate, 2),
            "turbine_efficiency":      np.round(eta_arr, 4),
            "generation_mw":           np.round(gen_mw, 2),
            "generation_mwh":          np.round(gen_mwh, 2),
            "cumulative_generation_gwh": np.round(np.cumsum(gen_mwh)/1000, 3),
        }))
        print(f"    ✓ {name:25s} avg_gen={gen_mw.mean():.0f}MW  avg_storage={storage.mean()/cap*100:.1f}%")

    return pd.concat(all_dfs, ignore_index=True)


# ─────────────────────────────────────────────────────────────────────────────
# 2. TURBINE EFFICIENCY PROFILES
# ─────────────────────────────────────────────────────────────────────────────

def gen_turbine_profiles():
    records = []
    for name, _, _, _, cap, mw, _ in RESERVOIRS:
        ffs = np.linspace(0.10, 1.20, 100)
        hfs = np.random.uniform(0.70, 1.05, 100)
        for ff, hf in zip(ffs, hfs):
            eta   = float(np.clip(turbine_eta(ff) + 0.03*(hf-1.0), 0.50, 0.93))
            pfrac = ff * hf * eta
            records.append({
                "reservoir_name":    name,
                "installed_mw":      mw,
                "flow_fraction":     round(ff, 3),
                "head_fraction":     round(hf, 3),
                "turbine_efficiency": round(eta, 4),
                "power_fraction":    round(pfrac, 4),
                "output_mw":         round(pfrac * mw, 2),
            })
    df = pd.DataFrame(records)
    print(f"    ✓ Turbine profiles: {len(df):,} rows")
    return df


# ─────────────────────────────────────────────────────────────────────────────
# 3. GROUNDWATER DATA  (30 districts × 2010-2024 quarterly)
# ─────────────────────────────────────────────────────────────────────────────

def gen_groundwater():
    districts = [
        ("Ludhiana","Punjab","Indus",12,0.45), ("Amritsar","Punjab","Indus",14,0.52),
        ("Hisar","Haryana","Indus",18,0.68),   ("Rohtak","Haryana","Indus",15,0.55),
        ("Jaipur","Rajasthan","Banas",25,0.72),("Jodhpur","Rajasthan","Luni",38,0.85),
        ("Ahmedabad","Gujarat","Sabarmati",20,0.48),("Surat","Gujarat","Tapi",8,0.22),
        ("Nashik","Maharashtra","Godavari",12,0.35),("Pune","Maharashtra","Krishna",10,0.28),
        ("Aurangabad","Maharashtra","Godavari",18,0.55),
        ("Hyderabad","Telangana","Krishna",22,0.62),
        ("Warangal","Telangana","Godavari",15,0.40),("Guntur","AP","Krishna",14,0.38),
        ("Kurnool","AP","Tungabhadra",20,0.58),
        ("Bengaluru Rural","Karnataka","Cauvery",25,0.70),
        ("Tumkur","Karnataka","Cauvery",20,0.52),
        ("Madurai","Tamil Nadu","Vaigai",18,0.45),
        ("Coimbatore","Tamil Nadu","Cauvery",22,0.60),
        ("Bhopal","MP","Narmada",14,0.35), ("Indore","MP","Narmada",16,0.42),
        ("Jabalpur","MP","Narmada",12,0.30),("Lucknow","UP","Ganga",10,0.25),
        ("Agra","UP","Yamuna",15,0.48),    ("Kanpur","UP","Ganga",12,0.38),
        ("Patna","Bihar","Ganga",8,0.18),  ("Ranchi","Jharkhand","Damodar",15,0.32),
        ("Bhubaneswar","Odisha","Mahanadi",10,0.22),
        ("Raipur","Chhattisgarh","Mahanadi",12,0.28),
        ("Nagpur","Maharashtra","Wainganga",16,0.42),
    ]
    records = []
    for dist, state, basin, base, rate in districts:
        for year in range(2010, 2025):
            for q in range(1, 5):
                elapsed  = (year-2010) + (q-1)/4.0
                depth    = base + rate*elapsed + np.random.normal(0, 0.5)
                seasonal = -1.5 if q==3 else (0.8 if q==1 else 0)
                depth    = max(1.0, depth+seasonal)
                recharge = 120*(1.5 if q==3 else 0.4)*np.random.uniform(0.8,1.2)
                records.append({
                    "year": year, "quarter": q,
                    "district": dist, "state": state, "basin": basin,
                    "groundwater_depth_mbgl":  round(depth, 2),
                    "depletion_rate_m_per_year": rate,
                    "recharge_mm":             round(recharge, 1),
                    "extraction_mcm":          round(base*1.2+np.random.uniform(-2,2), 2),
                    "stress_level": "Critical" if depth>30 else ("High" if depth>20 else
                                   ("Moderate" if depth>12 else "Low")),
                })
    df = pd.DataFrame(records)
    print(f"    ✓ Groundwater: {len(df):,} rows | {df['district'].nunique()} districts")
    return df


# ─────────────────────────────────────────────────────────────────────────────
# 4. CORPORATE WATER RISK  (50 companies × 7 years)
# ─────────────────────────────────────────────────────────────────────────────

def gen_corporate_water_risk():
    data = {
        "Textile":       (["Arvind Ltd","Raymond Ltd","Welspun India","Trident Ltd",
                           "Vardhman Textiles","KPR Mill","Siyaram Silk"],       (80,200),(6,9)),
        "Steel":         (["Tata Steel","JSW Steel","SAIL","Jindal Steel",
                           "NMDC Steel","Shyam Metalics"],                       (20,60), (5,8)),
        "Cement":        (["UltraTech","Ambuja Cement","ACC Ltd","Shree Cement",
                           "Dalmia Bharat","JK Cement"],                         (0.2,0.8),(4,8)),
        "Thermal Power": (["NTPC Ltd","Adani Power","Tata Power","CESC Ltd",
                           "Torrent Power"],                                     (2,6),   (5,9)),
        "Pharma":        (["Sun Pharma","Cipla","Dr Reddys","Aurobindo",
                           "Divis Labs","Lupin"],                                (40,120),(4,7)),
        "Agri-Food":     (["ITC Ltd","Britannia","Nestle India","Godrej Agrovet",
                           "Kaveri Seeds","Rallis India"],                       (100,500),(6,9)),
        "Chemicals":     (["Pidilite","SRF Ltd","Aarti Industries","Navin Fluorine",
                           "Vinati Organics","Deepak Nitrite"],                  (30,90), (5,8)),
        "IT / Services": (["Infosys","TCS","Wipro","HCL Tech","LTIMindtree"],    (0.5,2), (2,5)),
    }
    basins  = ["Indus","Ganga","Godavari","Krishna","Cauvery","Narmada","Tapi","Sabarmati"]
    states  = ["Gujarat","Rajasthan","Maharashtra","Telangana",
               "Karnataka","Tamil Nadu","Punjab","UP","MP","Odisha"]
    records = []

    for sector, (companies, wi_range, bs_range) in data.items():
        for company in companies:
            basin         = np.random.choice(basins)
            state         = np.random.choice(states)
            wi            = np.random.uniform(*wi_range)
            bs            = np.random.uniform(*bs_range)
            gw            = np.random.uniform(3, 9)
            base_disc     = np.random.uniform(3, 8)
            for year in range(2018, 2025):
                disc  = min(10, base_disc + (year-2018)*0.2 + np.random.normal(0,0.3))
                rdef  = np.random.uniform(2, 8)
                score = (bs*0.30 + gw*0.25 + rdef*0.20 +
                         (10-disc)*0.15 + min(wi/wi_range[1]*10,10)*0.10) * 10
                cat   = ("Critical" if score>=70 else "High" if score>=55 else
                         "Moderate" if score>=40 else "Low" if score>=25 else "Minimal")
                rev   = np.random.uniform(500, 50000)
                records.append({
                    "year": year, "company_name": company, "sector": sector,
                    "state": state, "basin": basin,
                    "water_intensity_m3_cr":      round(wi, 2),
                    "basin_stress_score":          round(bs, 2),
                    "groundwater_depletion_score": round(gw, 2),
                    "rainfall_deficit_score":      round(rdef, 2),
                    "disclosure_quality_score":    round(disc, 2),
                    "water_risk_score":            round(score, 2),
                    "risk_category":               cat,
                    "annual_withdrawal_mcm":       round(wi*rev/10000, 2),
                    "revenue_inr_cr":              round(rev, 0),
                    "brsr_disclosed":              disc > 6,
                })

    df = pd.DataFrame(records)
    print(f"    ✓ Corporate water risk: {len(df):,} rows | "
          f"{df['company_name'].nunique()} companies")
    return df


# ─────────────────────────────────────────────────────────────────────────────
# 5. DISTRICT RAINFALL  (20 districts × 2015-2024 monthly)
# ─────────────────────────────────────────────────────────────────────────────

def gen_district_rainfall():
    districts = [
        ("Bhakra","Punjab","Indus",8),       ("Gangotri","Uttarakhand","Ganga",12),
        ("Hirakud","Odisha","Mahanadi",15),   ("Nagarjuna","Telangana","Krishna",10),
        ("Koyna","Maharashtra","Krishna",18), ("Srisailam","AP","Krishna",11),
        ("Sardar","Gujarat","Narmada",9),     ("Rihand","UP","Ganga",10),
        ("Tehri","Uttarakhand","Ganga",13),   ("Tungabhadra","Karnataka","Krishna",9),
        ("Indira","MP","Narmada",10),         ("Bhima","Maharashtra","Krishna",12),
        ("Chambal","MP","Yamuna",8),          ("Damodar","Jharkhand","Damodar",14),
        ("Baitarani","Odisha","Baitarani",13),("Penna","AP","Penna",7),
        ("Periyar","Kerala","Periyar",22),    ("Cauvery","Tamil Nadu","Cauvery",11),
        ("Sabarmati","Gujarat","Sabarmati",6),("Mahi","Gujarat","Mahi",8),
    ]
    mf = [0.05,0.04,0.05,0.06,0.08,0.30,0.45,0.40,0.25,0.12,0.07,0.05]
    records = []
    for dist, state, basin, base in districts:
        for year in range(2015, 2025):
            am = np.random.uniform(0.80, 1.20)
            for m in range(1, 13):
                rain = base*10 * mf[m-1]*12 * am * np.random.uniform(0.80,1.20)
                records.append({
                    "year": year, "month": m,
                    "district": dist, "state": state, "basin": basin,
                    "rainfall_mm":  round(max(0, rain), 1),
                    "deficit_pct":  round((1-am)*100, 1),
                })
    df = pd.DataFrame(records)
    print(f"    ✓ District rainfall: {len(df):,} rows")
    return df


# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────

def main():
    print("\n" + "="*60)
    print("  HydroSight — Synthetic Data Generator")
    print("="*60)

    print("\n[1/6] Reservoir time-series ...")
    res = gen_reservoir_data()
    res.to_csv(os.path.join(PROC_DIR, "reservoir_data.csv"), index=False)

    print("\n[2/6] Turbine profiles ...")
    gen_turbine_profiles().to_csv(
        os.path.join(SYN_DIR, "turbine_profiles.csv"), index=False)

    print("\n[3/6] Groundwater ...")
    gen_groundwater().to_csv(
        os.path.join(PROC_DIR, "groundwater_data.csv"), index=False)

    print("\n[4/6] Corporate water risk ...")
    gen_corporate_water_risk().to_csv(
        os.path.join(PROC_DIR, "corporate_water_risk.csv"), index=False)

    print("\n[5/6] District rainfall ...")
    gen_district_rainfall().to_csv(
        os.path.join(PROC_DIR, "district_rainfall.csv"), index=False)

    print("\n[6/6] Reservoir metadata ...")
    meta = pd.DataFrame(RESERVOIRS, columns=[
        "reservoir_name","state","latitude","longitude",
        "capacity_mcm","installed_mw","spillway_capacity_mcm_day"])
    meta.to_csv(os.path.join(PROC_DIR, "reservoir_metadata.csv"), index=False)
    print(f"    ✓ reservoir_metadata.csv  ({len(meta)} rows)")

    print("\n" + "="*60)
    print("  ALL DATA GENERATED SUCCESSFULLY")
    print("="*60)
    print(f"\n  processed/ : {PROC_DIR}")
    print(f"  synthetic/ : {SYN_DIR}\n")
    for root, _, files in os.walk(BASE_DIR):
        for f in sorted(files):
            if f.endswith(".csv"):
                fp   = os.path.join(root, f)
                size = os.path.getsize(fp) / 1e6
                print(f"  {f:45s}  {size:.2f} MB")

    print("\n  Validation — reservoir_data sample:")
    sample = res[["date","reservoir_name","storage_pct","generation_mw","rainfall_mm"]].head(5)
    print(sample.to_string(index=False))
    print(f"\n  Rows: {len(res):,} | Nulls: {res.isnull().sum().sum()} | "
          f"Date: {res.date.min().date()} to {res.date.max().date()}")


if __name__ == "__main__":
    main()
