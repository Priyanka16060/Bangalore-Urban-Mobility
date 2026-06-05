# Methodology

## Congestion Index

Scale: 0 (no traffic) to 10 (gridlock)

Derived from vehicle count per hour relative to road capacity:
```
Congestion Index = min(10, vehicle_count / road_capacity_threshold × 10)
```
Where road_capacity_threshold varies by corridor type.

---

## Before vs After Comparison

**Pre-Phase2:** All records before the Metro Phase 2 launch year for that corridor  
**Post-Phase2:** All records from launch year onwards  
**Corridors with no Phase 2 station:** Labeled "Pre-Metro" throughout — used as control group

```
Change % = (Post_avg - Pre_avg) / Pre_avg × 100
```

---

## Verdict Thresholds

| Verdict | Threshold |
|---|---|
| Significant Improvement | Change < -15% |
| Moderate Improvement | -15% ≤ Change < -5% |
| Minimal Impact | -5% ≤ Change < +5% |
| Worsened | Change ≥ +5% |

---

## ML Model

**Target:** Congestion Index (continuous)  
**Model:** XGBoost Regressor  
**Features:** Year, month, corridor, zone, hour band, metro phase, metro nearby, system ridership  
**Explainability:** SHAP TreeExplainer

---

## Limitations

- Synthetic data preserves real distributional patterns but absolute numbers are illustrative
- COVID years (2020-21) filtered in some analyses to avoid distortion
- Metro impact takes 1-2 years to fully manifest — recent Phase 2 stations show early signals only
- Fuel price, road construction, and population growth not controlled for

---

## References

- BMRCL Annual Reports 2019–2024
- BBMP Traffic Engineering Cell studies
- Bengaluru Mobility Indicators Report 2023
- data.gov.in Karnataka transport datasets
