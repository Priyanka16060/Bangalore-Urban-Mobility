# Data Sources & Download Guide

## 1. Bengaluru Traffic Volume Data

**Source:** data.gov.in  
**Search:** "Bengaluru traffic volume" or "Karnataka road traffic"  
**URL:** https://data.gov.in/search?title=bengaluru+traffic  
**What to download:** Annual traffic volume counts by road/junction  
**Key columns needed:** Road name, junction, vehicle count, year, time period

**Kaggle Supplement:**  
https://www.kaggle.com/datasets/nikhilkonkipudi/bangalore-traffic-dataset  
Contains hourly traffic data with congestion levels by area.

---

## 2. BMRCL Metro Ridership Data

**Source:** Bangalore Metro Rail Corporation Limited  
**URL:** https://bmrc.co.in/ridership  
**What to download:** Monthly ridership reports (PDF → extract tables)  
**Key data:** Station-wise daily ridership, line-wise totals, YoY growth

**Alternative:** RTI filings and press releases on BMRCL website  
contain station-level ridership data going back to 2017.

---

## 3. BMTC Bus Ridership

**Source:** BMTC official portal  
**URL:** https://bmtcinfo.com  
**What to use:** Annual report ridership tables,  
route-wise passenger data

---

## 4. Metro Station & Route Geospatial Data

**Source:** OpenStreetMap (free)  
**Tool:** Use `osmnx` Python library  
```python
import osmnx as ox
# Download Bengaluru metro network
G = ox.graph_from_place("Bangalore, India", network_type="all")
```
**Alternative:** Download GeoJSON from:  
https://github.com/datameet/bangalore-metro

---

## 5. Road Corridor Shapefiles

**Source:** BBMP / Karnataka GIS  
**URL:** https://bbmp.gov.in/gis-data  
**What to use:** Major road network shapefiles  
**Alternative:** Use OpenStreetMap via osmnx

---

## Synthetic Data

If real data access is restricted, run:
```bash
python data/generate_data.py
```
Generates realistic synthetic data based on:
- Published BMRCL ridership reports
- BBMP traffic study summaries
- Known Bengaluru corridor patterns

---

## Key Corridors to Analyze

| Corridor | Metro Line | Phase |
|---|---|---|
| Whitefield – Baiyappanahalli | Purple Line | Phase 2 |
| Silk Board – KR Puram (ORR) | Yellow Line | Phase 2 |
| Hebbal – Nagawara | Blue Line | Phase 2 |
| MG Road – Baiyappanahalli | Purple Line | Phase 1 |
| Nadaprabhu Kempegowda – Silk Board | Green Line | Phase 1 |
| Mysore Road | Green Line | Phase 1 |

---

## Data Dictionary

### traffic_volume.csv
| Column | Type | Description |
|---|---|---|
| record_id | INT | Unique record ID |
| corridor_name | VARCHAR | Road corridor name |
| junction | VARCHAR | Specific junction/point |
| year | INT | Year of measurement |
| month | INT | Month (1–12) |
| hour_band | VARCHAR | Morning peak/Evening peak/Off-peak |
| vehicle_count | INT | Vehicles per hour |
| congestion_index | FLOAT | 0–10 scale |
| metro_nearby | BOOLEAN | Metro station within 1km |
| metro_phase | VARCHAR | Pre-Phase2/Post-Phase2 |

### metro_ridership.csv
| Column | Type | Description |
|---|---|---|
| station_name | VARCHAR | Metro station name |
| line | VARCHAR | Purple/Green/Yellow/Blue |
| year | INT | Year |
| month | INT | Month |
| daily_avg_ridership | INT | Average daily passengers |
| phase | VARCHAR | Phase 1 / Phase 2 |
| lat | FLOAT | Station latitude |
| lon | FLOAT | Station longitude |
