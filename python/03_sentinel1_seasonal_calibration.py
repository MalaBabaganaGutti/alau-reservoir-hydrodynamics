"""
03_sentinel1_seasonal_calibration.py
Fits and evaluates season-specific OLS calibration equations (Dry MAM vs. Wet Jul-Oct)
for Sentinel-1 C-band SAR surface water area against overlapping quality-filtered JRC
observations (2017-2021) and applies the calibrated models across 2017-2026.
"""
import numpy as np
import pandas as pd
from scipy import stats
from config import OUTPUT_DIR, resolve_input_file


def eval_metrics(obs: np.ndarray, pred: np.ndarray) -> dict:
    rmse = float(np.sqrt(np.mean((pred - obs) ** 2)))
    mae = float(np.mean(np.abs(pred - obs)))
    nse = float(1.0 - np.sum((obs - pred) ** 2) / np.sum((obs - np.mean(obs)) ** 2))
    r2 = float(stats.pearsonr(obs, pred)[0] ** 2)
    pbias = float(100.0 * np.sum(pred - obs) / np.sum(obs))
    return {"R2": r2, "NSE": nse, "RMSE_km2": rmse, "MAE_km2": mae, "PBIAS_pct": pbias}


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    jrc = pd.read_csv(resolve_input_file("Alau_Dam_JRC_Monthly_1984_2021.csv"))
    s1 = pd.read_csv(resolve_input_file("Alau_Dam_Sentinel1_SAR_2017_2026.csv"))

    jrc["ym"] = pd.to_datetime(jrc["date"]).dt.to_period("M")
    s1["ym"] = pd.to_datetime(s1["date"]).dt.to_period("M")

    jrc_qc = jrc[(jrc["valid_obs_pct"] >= 85.0) & (jrc["water_area_km2"] > 0)].copy()
    overlap = pd.merge(
        jrc_qc[["ym", "year", "month", "water_area_km2"]],
        s1[["ym", "s1_water_area_km2"]],
        on="ym",
        how="inner",
    ).dropna()

    mam = overlap[overlap["month"].isin([3, 4, 5])].copy()
    wet = overlap[overlap["month"].isin([7, 8, 9, 10])].copy()

    # Fit Dry MAM and Wet Jul-Oct OLS models
    slope_mam, int_mam, _, _, _ = stats.linregress(mam["s1_water_area_km2"], mam["water_area_km2"])
    slope_wet, int_wet, _, _, _ = stats.linregress(wet["s1_water_area_km2"], wet["water_area_km2"])

    mam["cal_area"] = int_mam + slope_mam * mam["s1_water_area_km2"]
    wet["cal_area"] = int_wet + slope_wet * wet["s1_water_area_km2"]
    comb = pd.concat([mam, wet], ignore_index=True)

    print(f"Dry MAM (n={len(mam)}): A_cal = {int_mam:.4f} + ({slope_mam:.4f}) * A_S1")
    print("  Metrics:", eval_metrics(mam["water_area_km2"].values, mam["cal_area"].values))
    print(f"Wet Jul-Oct (n={len(wet)}): A_cal = {int_wet:.4f} + ({slope_wet:.4f}) * A_S1")
    print("  Metrics:", eval_metrics(wet["water_area_km2"].values, wet["cal_area"].values))
    print(f"Combined Season-Specific (n={len(comb)}):")
    print("  Metrics:", eval_metrics(comb["water_area_km2"].values, comb["cal_area"].values))

    # Apply seasonal calibration to full 2017-2026 Sentinel-1 series
    s1_seasonal = s1[s1["month"].isin([3, 4, 5, 7, 8, 9, 10])].copy()
    s1_seasonal["season"] = np.where(s1_seasonal["month"].isin([3, 4, 5]), "Dry_MAM", "Wet_JulOct")
    s1_seasonal["calibrated_water_area_km2"] = np.where(
        s1_seasonal["season"] == "Dry_MAM",
        int_mam + slope_mam * s1_seasonal["s1_water_area_km2"],
        int_wet + slope_wet * s1_seasonal["s1_water_area_km2"],
    )
    s1_seasonal.to_csv(OUTPUT_DIR / "Alau_S1_SeasonCalibrated_2017_2026.csv", index=False)


if __name__ == "__main__":
    main()
