"""
export_for_powerbi.py
---------------------
Exports all analysis results as clean CSVs ready to import into Power BI.
Run: python powerbi_prep/export_for_powerbi.py

Power BI Import Steps:
1. Open Power BI Desktop
2. Get Data → Text/CSV → select each file below
3. Build relationships: corridor_name is the key across all tables
4. Use the suggested visuals below for each page
"""

import pandas as pd
import numpy as np
import os, sys
sys.path.append('..')

PROCESSED = os.path.join('data', 'processed')
RAW       = os.path.join('data', 'raw')
OUTPUT    = os.path.join('powerbi_prep', 'exports')
os.makedirs(OUTPUT, exist_ok=True)

traffic  = pd.read_csv(os.path.join(PROCESSED, 'traffic_clean.csv'))
metro    = pd.read_csv(os.path.join(PROCESSED, 'metro_clean.csv'))
corridor = pd.read_csv(os.path.join(RAW, 'corridor_summary.csv'))
stations = pd.read_csv(os.path.join(RAW, 'metro_stations_geo.csv'))

# ── Export 1: Corridor Yearly Summary ──────────────────────────
corridor_yearly = traffic.groupby(['corridor_name','zone','metro_line','year','metro_phase']).agg(
    avg_congestion    = ('congestion_index', 'mean'),
    avg_vehicles      = ('vehicle_count',    'mean'),
    record_count      = ('record_id',        'count')
).reset_index().round(3)
corridor_yearly.to_csv(os.path.join(OUTPUT, 'pb_corridor_yearly.csv'), index=False)
print('✓ pb_corridor_yearly.csv')

# ── Export 2: Peak Hour Analysis ───────────────────────────────
peak = traffic.groupby(['corridor_name','hour_band','year']).agg(
    avg_congestion = ('congestion_index', 'mean'),
    avg_vehicles   = ('vehicle_count',    'mean')
).reset_index().round(3)
peak.to_csv(os.path.join(OUTPUT, 'pb_peak_hour.csv'), index=False)
print('✓ pb_peak_hour.csv')

# ── Export 3: Before vs After Metro Phase 2 ───────────────────
pre  = traffic[traffic.metro_phase == 'Pre-Phase2'].groupby('corridor_name')['congestion_index'].mean()
post = traffic[traffic.metro_phase == 'Post-Phase2'].groupby('corridor_name')['congestion_index'].mean()

before_after = pd.DataFrame({'pre_phase2': pre, 'post_phase2': post}).dropna()
before_after['change_pct'] = ((before_after['post_phase2'] - before_after['pre_phase2'])
                               / before_after['pre_phase2'] * 100).round(2)
before_after['verdict'] = before_after['change_pct'].apply(
    lambda x: 'Significant Improvement' if x < -15 else
              'Moderate Improvement'    if x < -5  else
              'Minimal Impact'          if x < 5   else 'Worsened'
)
before_after = before_after.merge(
    corridor[['corridor_name','zone','metro_line','phase2_year']],
    left_index=True, right_on='corridor_name', how='left'
)
before_after.to_csv(os.path.join(OUTPUT, 'pb_before_after.csv'), index=False)
print('✓ pb_before_after.csv')

# ── Export 4: Metro Ridership ──────────────────────────────────
metro_export = metro.groupby(['station_name','line','phase','year']).agg(
    total_ridership = ('daily_avg_ridership', 'sum'),
    avg_ridership   = ('daily_avg_ridership', 'mean'),
).reset_index()
metro_export.to_csv(os.path.join(OUTPUT, 'pb_metro_ridership.csv'), index=False)
print('✓ pb_metro_ridership.csv')

# ── Export 5: Metro Stations (for map visual) ──────────────────
stations.to_csv(os.path.join(OUTPUT, 'pb_stations_geo.csv'), index=False)
print('✓ pb_stations_geo.csv')

# ── Export 6: KPI Summary Table ───────────────────────────────
kpis = pd.DataFrame([
    {'metric': 'Total Corridors Analyzed',       'value': len(corridor)},
    {'metric': 'Corridors Improved Post-Metro',  'value': len(before_after[before_after.change_pct < -5])},
    {'metric': 'Avg Congestion 2024',            'value': round(traffic[traffic.year==2024]['congestion_index'].mean(), 2)},
    {'metric': 'Avg Congestion 2019 (Baseline)', 'value': round(traffic[traffic.year==2019]['congestion_index'].mean(), 2)},
    {'metric': 'Total Metro Stations (2025)',    'value': stations['station_name'].nunique()},
    {'metric': 'Max Daily Ridership (2024)',     'value': int(metro[metro.year==2024]['daily_avg_ridership'].max())},
])
kpis.to_csv(os.path.join(OUTPUT, 'pb_kpis.csv'), index=False)
print('✓ pb_kpis.csv')

print(f'\n✅ All Power BI exports ready in: {OUTPUT}/')
print('\n=== POWER BI DASHBOARD GUIDE ===')
print("""
PAGE 1 — Executive Overview
  • KPI Cards: pb_kpis.csv
  • Donut chart: Verdict distribution from pb_before_after.csv
  • Line chart: City-wide congestion trend from pb_corridor_yearly.csv

PAGE 2 — Corridor Comparison
  • Horizontal bar: change_pct from pb_before_after.csv (color by verdict)
  • Matrix table: pre vs post congestion per corridor
  • Slicer: metro_line, zone, verdict

PAGE 3 — Peak Hour Analysis
  • Heatmap/Matrix: avg_congestion by hour_band & corridor (pb_peak_hour.csv)
  • Bar chart: Top 5 worst corridors by peak hour
  • Slicer: year

PAGE 4 — Metro Ridership
  • Area chart: total_ridership by year & line (pb_metro_ridership.csv)
  • Scatter: ridership vs congestion change (combine tables)
  • Map: station lat/lon with ridership bubble (pb_stations_geo.csv)

RELATIONSHIPS TO SET IN POWER BI:
  pb_corridor_yearly[corridor_name] → pb_before_after[corridor_name]
  pb_peak_hour[corridor_name]       → pb_before_after[corridor_name]
  pb_metro_ridership[station_name]  → pb_stations_geo[station_name]
""")
