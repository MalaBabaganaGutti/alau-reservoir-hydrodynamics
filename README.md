# Alau Dam Remote Sensing & Hydroclimatic Dynamics (1984–2026)

Reproducible Google Earth Engine (JavaScript) and Python analysis scripts accompanying the manuscript:

> **Gutti, M. B.** (2026). *Four Decades of Surface Water Dynamics, Evaporative Losses, and Hydroclimatic Regime Shifts in a Semi-Arid Reservoir: Multi-Sensor Remote Sensing Evidence from Alau Dam, Northeast Nigeria*. Department of Civil and Water Resources Engineering, University of Maiduguri, Nigeria.

---

## Local Project Path
```text
D:\My Documents\MalaGutti Exclusives\MalaGutti's Publications\Alau Remote Sensing Study Codes
```

## Repository Structure
```text
Alau Remote Sensing Study Codes/
├── README.md
├── requirements.txt
├── .gitignore
├── gee/
│   ├── 01_jrc_gsw_monthly_extraction.js
│   ├── 02_sentinel1_sar_monthly_extraction.js
│   └── 03_era5_land_monthly_climate_extraction.js
├── python/
│   ├── config.py
│   ├── 01_penman_evaporation_and_trends.py
│   ├── 02_spi_srai_lag_correlation.py
│   └── 03_sentinel1_seasonal_calibration.py
└── figures/
    └── Figure1_Alau_Study_Area_Spatial_Context_Final.png
```

## Setup & Execution
1. **Configure Paths (`python/config.py`)**: All Python scripts default to `D:\My Documents\MalaGutti Exclusives\MalaGutti's Publications\Alau Remote Sensing Study Codes` (with automatic fallback to the local working directory if CSVs are placed beside the scripts).
2. **Install Python Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Run Python Analysis Pipeline**:
   ```bash
   python python/01_penman_evaporation_and_trends.py
   python python/02_spi_srai_lag_correlation.py
   python python/03_sentinel1_seasonal_calibration.py
   ```

## Data Sources
- **JRC Global Surface Water v1.4** (`JRC/GSW1_4/MonthlyHistory`, 30 m, 1984–2021)
- **Copernicus Sentinel-1 GRD** (`COPERNICUS/S1_GRD`, 10 m IW VV, 2017–2026)
- **ERA5-Land Monthly Aggregated** (`ECMWF/ERA5_LAND/MONTHLY_AGGR`, 0.1°, 1984–2026)
- **HydroLAKES / FABDEM / SRTM 30 m** (basin boundaries & topographic context)
