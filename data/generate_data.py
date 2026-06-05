"""
generate_data.py
----------------
Generates realistic synthetic data for the Bengaluru Urban Mobility project.
Based on published BMRCL ridership reports, BBMP traffic studies,
and known Bengaluru corridor patterns.

Run: python data/generate_data.py
"""

import pandas as pd
import numpy as np
import os

np.random.seed(42)
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "raw")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ─────────────────────────────────────────────
# CORRIDOR CONFIG
# Based on real Bengaluru road corridors
# ─────────────────────────────────────────────
CORRIDORS = [
    # name, zone, metro_line, metro_phase2_year, base_congestion, improvement_expected
    ("Whitefield-Baiyappanahalli",  "East",       "Purple", 2023, 8.2, 0.22),
    ("Silk Board-KR Puram (ORR)",   "South-East", "Yellow", 2024, 9.1, 0.12),
    ("MG Road-Trinity",             "Central",    "Purple", 2011, 6.5, 0.30),
    ("Hebbal-Nagawara",             "North",      "Blue",   2025, 7.8, 0.15),
    ("Mysore Road-Kengeri",         "West",       "Green",  2015, 6.2, 0.25),
    ("Koramangala-BTM Layout",      "South",      None,     None, 8.5, 0.05),
    ("Bannerghatta Road",           "South",      None,     None, 7.9, 0.04),
    ("Hosur Road-Electronic City",  "South-East", "Yellow", 2024, 8.8, 0.18),
    ("Outer Ring Road (Marathahalli)","East",      "Yellow", 2024, 9.3, 0.10),
    ("Bellary Road-Hebbal",         "North",      "Blue",   2025, 7.1, 0.20),
    ("Old Airport Road",            "East",       "Purple", 2023, 7.6, 0.18),
    ("Tumkur Road",                 "North-West", "Green",  2021, 7.0, 0.22),
    ("Sarjapur Road",               "South-East", None,     None, 8.6, 0.03),
    ("Yelahanka-Hebbal",            "North",      "Blue",   2025, 6.8, 0.14),
    ("JP Nagar-Jayanagar",          "South",      "Green",  2021, 6.9, 0.20),
]

MONTHS = list(range(1, 13))
YEARS  = list(range(2019, 2026))  # 2019–2025
HOUR_BANDS = ["Morning Peak (7-10AM)", "Evening Peak (5-9PM)", "Off-Peak"]

# ─────────────────────────────────────────────
# 1. TRAFFIC VOLUME DATA
# ─────────────────────────────────────────────
traffic_records = []
record_id = 1

for corridor, zone, metro_line, phase2_year, base_congestion, improvement in CORRIDORS:
    for year in YEARS:
        for month in MONTHS:
            for hour_band in HOUR_BANDS:

                # COVID dip in 2020-21
                covid_factor = 0.45 if year == 2020 else (0.70 if year == 2021 else 1.0)

                # General traffic growth ~5% YoY
                growth_factor = 1 + (year - 2019) * 0.05

                # Metro improvement after phase 2 launch
                metro_improvement = 0.0
                metro_phase = "Pre-Metro" if phase2_year is None else (
                    "Post-Phase2" if (phase2_year and year >= phase2_year) else "Pre-Phase2"
                )
                if phase2_year and year >= phase2_year:
                    years_since = year - phase2_year
                    metro_improvement = improvement * min(1.0, 0.4 + years_since * 0.3)

                # Seasonal variation — worse in monsoon (June-Sep)
                seasonal = 1.0 + (0.08 if month in [6, 7, 8, 9] else 0)

                # Hour band multiplier
                if "Morning Peak" in hour_band:
                    hour_mult = 1.4
                elif "Evening Peak" in hour_band:
                    hour_mult = 1.5
                else:
                    hour_mult = 0.7

                congestion = base_congestion * growth_factor * covid_factor * seasonal * hour_mult
                congestion *= (1 - metro_improvement)
                congestion = np.clip(congestion + np.random.normal(0, 0.3), 1, 10)

                # Vehicle count correlates with congestion
                base_vehicles = 2500 + base_congestion * 400
                vehicle_count = int(base_vehicles * growth_factor * covid_factor *
                                   hour_mult * (1 - metro_improvement * 0.5) +
                                   np.random.normal(0, 150))
                vehicle_count = max(200, vehicle_count)

                traffic_records.append({
                    "record_id":        record_id,
                    "corridor_name":    corridor,
                    "zone":             zone,
                    "metro_line":       metro_line if metro_line else "None",
                    "year":             year,
                    "month":            month,
                    "hour_band":        hour_band,
                    "vehicle_count":    vehicle_count,
                    "congestion_index": round(congestion, 2),
                    "metro_nearby":     metro_line is not None,
                    "metro_phase":      metro_phase,
                    "phase2_launch_year": phase2_year if phase2_year else 0,
                })
                record_id += 1

traffic_df = pd.DataFrame(traffic_records)
traffic_df.to_csv(os.path.join(OUTPUT_DIR, "traffic_volume.csv"), index=False)
print(f"✓ Traffic volume: {len(traffic_df):,} records saved")

# ─────────────────────────────────────────────
# 2. METRO RIDERSHIP DATA
# ─────────────────────────────────────────────
METRO_STATIONS = [
    # station, line, phase, lat, lon, launch_year, base_ridership
    ("Baiyappanahalli",        "Purple", 1, 12.9855, 77.6603, 2011, 18000),
    ("MG Road",                "Purple", 1, 12.9762, 77.6078, 2011, 35000),
    ("Indiranagar",            "Purple", 1, 12.9784, 77.6408, 2011, 28000),
    ("Whitefield (Kadugodi)",  "Purple", 2, 12.9698, 77.7499, 2023, 22000),
    ("Hope Farm",              "Purple", 2, 12.9752, 77.7229, 2023, 14000),
    ("Majestic (KBS)",         "Both",   1, 12.9773, 77.5716, 2011, 65000),
    ("Rajajinagar",            "Green",  1, 12.9911, 77.5521, 2015, 19000),
    ("Kengeri",                "Green",  1, 12.9055, 77.4822, 2015, 21000),
    ("Mysore Road",            "Green",  1, 12.9527, 77.5238, 2015, 16000),
    ("JP Nagar",               "Green",  2, 12.9077, 77.5832, 2021, 17000),
    ("Silk Board",             "Yellow", 2, 12.9176, 77.6229, 2024, 25000),
    ("Electronic City",        "Yellow", 2, 12.8399, 77.6770, 2024, 28000),
    ("Hebbal",                 "Blue",   2, 13.0354, 77.5971, 2025, 20000),
    ("Nagawara",               "Blue",   2, 13.0436, 77.6195, 2025, 15000),
    ("Tumkur Road",            "Green",  2, 13.0194, 77.5345, 2021, 13000),
]

metro_records = []
for station, line, phase, lat, lon, launch_year, base_ridership in METRO_STATIONS:
    for year in YEARS:
        for month in MONTHS:
            if year < launch_year:
                continue
            years_since = year - launch_year
            # Ridership grows as metro matures
            growth = 1 + years_since * 0.18
            # COVID impact
            covid = 0.15 if year == 2020 else (0.45 if year == 2021 else 1.0)
            # Seasonal — slightly lower in monsoon
            seasonal = 0.94 if month in [6, 7, 8, 9] else 1.0

            ridership = int(base_ridership * growth * covid * seasonal +
                           np.random.normal(0, base_ridership * 0.05))
            ridership = max(500, ridership)

            metro_records.append({
                "station_name":        station,
                "line":                line,
                "phase":               f"Phase {phase}",
                "year":                year,
                "month":               month,
                "daily_avg_ridership": ridership,
                "lat":                 lat + np.random.normal(0, 0.001),
                "lon":                 lon + np.random.normal(0, 0.001),
                "launch_year":         launch_year,
            })

metro_df = pd.DataFrame(metro_records)
metro_df.to_csv(os.path.join(OUTPUT_DIR, "metro_ridership.csv"), index=False)
print(f"✓ Metro ridership: {len(metro_df):,} records saved")

# ─────────────────────────────────────────────
# 3. CORRIDOR SUMMARY (for Power BI)
# ─────────────────────────────────────────────
# Pre vs Post Phase 2 average congestion per corridor
pre  = traffic_df[traffic_df.metro_phase == "Pre-Phase2"].groupby("corridor_name")["congestion_index"].mean()
post = traffic_df[traffic_df.metro_phase == "Post-Phase2"].groupby("corridor_name")["congestion_index"].mean()

corridor_info = pd.DataFrame(CORRIDORS,
    columns=["corridor_name","zone","metro_line","phase2_year","base_congestion","improvement_pct"])

summary = corridor_info.merge(
    pd.DataFrame({"corridor_name": pre.index, "pre_phase2_congestion": pre.values}),
    on="corridor_name", how="left"
).merge(
    pd.DataFrame({"corridor_name": post.index, "post_phase2_congestion": post.values}),
    on="corridor_name", how="left"
)
summary["congestion_change_pct"] = (
    (summary["post_phase2_congestion"] - summary["pre_phase2_congestion"]) /
    summary["pre_phase2_congestion"] * 100
).round(2)
summary["verdict"] = summary["congestion_change_pct"].apply(
    lambda x: "Significant Improvement" if x < -15 else (
              "Moderate Improvement"    if x < -5  else (
              "Minimal Impact"          if x < 5   else "Worsened"))
    if pd.notna(x) else "Phase 1 — Pre-dates Analysis"
)

summary.to_csv(os.path.join(OUTPUT_DIR, "corridor_summary.csv"), index=False)
print(f"✓ Corridor summary: {len(summary)} corridors saved")

# ─────────────────────────────────────────────
# 4. STATION LOCATIONS (for map)
# ─────────────────────────────────────────────
stations_geo = pd.DataFrame(METRO_STATIONS,
    columns=["station_name","line","phase","lat","lon","launch_year","base_ridership"])
stations_geo.to_csv(os.path.join(OUTPUT_DIR, "metro_stations_geo.csv"), index=False)
print(f"✓ Metro station geo: {len(stations_geo)} stations saved")

print("\n✅ All data generated in data/raw/")
print(f"   Traffic records : {len(traffic_df):,}")
print(f"   Metro records   : {len(metro_df):,}")
print(f"   Corridors       : {len(summary)}")