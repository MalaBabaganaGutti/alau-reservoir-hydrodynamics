"""
02_spi_srai_lag_correlation.py
Computes monthly-stratified Standardized Precipitation Indices (SPI-3, SPI-12)
via Gamma distribution fitting and evaluates Spearman rank correlations against
the Standardized Reservoir Area Index (SRAI) across 0-6 month lags.
"""
import numpy as np
import pandas as pd
from scipy import stats
from config import OUTPUT_DIR, resolve_input_file


def compute_spi(precip_series: pd.Series, scale: int) -> pd.Series:
    """Compute Gamma-based Standardized Precipitation Index (SPI-k)."""
    roll = precip_series.rolling(window=scale, min_periods=scale).sum()
    spi = pd.Series(np.nan, index=precip_series.index, dtype=float)
    for m in range(1, 13):
        idx = roll.index[roll.index.month == m]
        vals = roll.loc[idx].dropna()
        pos = vals[vals > 0]
        if len(pos) < 10:
            continue
        q_zero = (vals == 0).mean()
        shape, _, scale_param = stats.gamma.fit(pos, floc=0)
        cdf = q_zero + (1.0 - q_zero) * stats.gamma.cdf(vals, shape, loc=0, scale=scale_param)
        cdf = np.clip(cdf, 1e-6, 1.0 - 1e-6)
        spi.loc[vals.index] = stats.norm.ppf(cdf)
    return spi


def compute_srai(jrc_qc: pd.DataFrame) -> pd.Series:
    """Compute month-stratified Standardized Reservoir Area Index (SRAI)."""
    srai = pd.Series(np.nan, index=jrc_qc.index, dtype=float)
    for m, grp in jrc_qc.groupby("month"):
        if len(grp) >= 3 and grp["water_area_km2"].std(ddof=1) > 0:
            srai.loc[grp.index] = (
                grp["water_area_km2"] - grp["water_area_km2"].mean()
            ) / grp["water_area_km2"].std(ddof=1)
    return srai


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    jrc = pd.read_csv(resolve_input_file("Alau_Dam_JRC_Monthly_1984_2021.csv"))
    jrc["date"] = pd.to_datetime(jrc["date"])
    jrc_qc = jrc[(jrc["valid_obs_pct"] >= 85.0) & (jrc["water_area_km2"] > 0)].copy()
    jrc_qc["srai"] = compute_srai(jrc_qc)

    era5_file = resolve_input_file("Alau_Dam_ERA5_Land_Monthly_1984_2026.csv")
    era5 = pd.read_csv(era5_file)
    era5["date"] = pd.to_datetime(era5["date"])
    era5 = era5.sort_values("date").set_index("date")
    era5["spi_3"] = compute_spi(era5["precip_mm"], scale=3)
    era5["spi_12"] = compute_spi(era5["precip_mm"], scale=12)

    records = []
    for lag in range(0, 7):
        shifted = era5[["spi_3", "spi_12"]].shift(lag).reset_index()
        merged = pd.merge(jrc_qc[["date", "srai"]], shifted, on="date", how="inner").dropna()
        r3, p3 = stats.spearmanr(merged["spi_3"], merged["srai"])
        r12, p12 = stats.spearmanr(merged["spi_12"], merged["srai"])
        records.append({
            "lag_months": lag,
            "n": len(merged),
            "spi3_spearman_rho": round(r3, 4),
            "spi3_p_value": round(p3, 4),
            "spi12_spearman_rho": round(r12, 4),
            "spi12_p_value": round(p12, 4),
        })

    out_df = pd.DataFrame(records)
    print(out_df.to_string(index=False))
    out_df.to_csv(OUTPUT_DIR / "Alau_SPI_SRAI_Lag_Correlations.csv", index=False)


if __name__ == "__main__":
    main()
