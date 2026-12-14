"""
01_penman_evaporation_and_trends.py
Computes FAO-56 Penman (1948) monthly open-water evaporation, observed-month
volumetric evaporative losses, Mann-Kendall / Theil-Sen monotonic trends, and
Pettitt (1979) non-parametric change-point diagnostics for Alau Dam.
"""
import calendar
import numpy as np
import pandas as pd
from scipy import stats
from config import OUTPUT_DIR, resolve_input_file


def penman_open_water_monthly(df: pd.DataFrame, elevation_m: float = 320.0) -> pd.Series:
    """
    Compute monthly open-water evaporation E_o (mm/month) via Penman (1948)
    / FAO-56 meteorological formulation (open-water albedo alpha = 0.08).
    """
    days = df.apply(lambda r: calendar.monthrange(int(r["year"]), int(r["month"]))[1], axis=1)
    t_c = df["temp_2m_c"].astype(float)
    td_c = df["dewpoint_2m_c"].astype(float)

    # Saturation and actual vapor pressures (kPa)
    e_s = 0.6108 * np.exp((17.27 * t_c) / (t_c + 237.3))
    e_a = 0.6108 * np.exp((17.27 * td_c) / (td_c + 237.3))

    # Slope of saturation vapor pressure curve (kPa / degC)
    delta = (4098.0 * e_s) / ((t_c + 237.3) ** 2)

    # Psychrometric constant (kPa / degC) at ~320 m elevation
    p_kpa = 101.3 * (((293.0 - 0.0065 * elevation_m) / 293.0) ** 5.26)
    gamma = 0.000665 * p_kpa

    # Wind speed adjusted from 10 m to 2 m height (m/s)
    u10 = np.sqrt(df["u10_ms"] ** 2 + df["v10_ms"] ** 2)
    u2 = u10 * (4.87 / np.log(67.8 * 10.0 - 5.42))

    # Net radiation over open water (MJ m^-2 day^-1)
    rs_daily = df["rs_down_mj_m2_month"] / days
    rns = (1.0 - 0.08) * rs_daily
    rnl = df.get("rnl_mj_m2_day", 0.0)
    rn = rns - rnl

    e_daily = (
        0.408 * delta * rn + gamma * (900.0 / (t_c + 273.0)) * u2 * (e_s - e_a)
    ) / (delta + gamma * (1.0 + 0.34 * u2))
    return e_daily * days


def pettitt_test(series: np.ndarray):
    """Non-parametric Pettitt (1979) single change-point test."""
    x = np.asarray(series, dtype=float)
    n = len(x)
    u = np.zeros(n - 1)
    for t in range(1, n):
        diff = np.sign(x[:t, None] - x[None, t:])
        u[t - 1] = np.sum(diff)
    abs_u = np.abs(u)
    idx = int(np.argmax(abs_u))
    k_stat = float(abs_u[idx])
    p_val = float(2.0 * np.exp((-6.0 * (k_stat ** 2)) / (n ** 3 + n ** 2)))
    return idx, k_stat, min(p_val, 1.0)


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    jrc_path = resolve_input_file("Alau_Dam_JRC_Monthly_1984_2021.csv")
    jrc = pd.read_csv(jrc_path)
    jrc["date"] = pd.to_datetime(jrc["date"])

    # Quality-filter JRC GSW (>= 85% valid pixels and positive open-water extent)
    jrc_qc = jrc[(jrc["valid_obs_pct"] >= 85.0) & (jrc["water_area_km2"] > 0)].copy()
    jrc_qc = jrc_qc.sort_values("date").reset_index(drop=True)

    # Monotonic trend (Theil-Sen slope & Kendall tau)
    t_years = (jrc_qc["date"] - jrc_qc["date"].iloc[0]).dt.days.values / 365.25
    area_vals = jrc_qc["water_area_km2"].values
    tau, mk_p = stats.kendalltau(t_years, area_vals)
    sen_slope, _, _, _ = stats.theilslopes(area_vals, t_years)

    # Abrupt regime shift (Pettitt test)
    cp_idx, k_stat, pettitt_p = pettitt_test(area_vals)
    shift_date = jrc_qc["date"].iloc[cp_idx].strftime("%Y-%m")
    pre_mean = area_vals[: cp_idx + 1].mean()
    post_mean = area_vals[cp_idx + 1 :].mean()

    print(f"Filtered JRC observations (valid_obs_pct >= 85%, area > 0): n = {len(jrc_qc)}")
    print(f"Mean water surface area: {area_vals.mean():.2f} km2 (SD = {area_vals.std(ddof=1):.2f} km2)")
    print(f"Theil-Sen slope: {sen_slope:+.4f} km2/yr | Kendall tau = {tau:.3f} (p = {mk_p:.3e})")
    print(
        f"Pettitt change point: {shift_date} (K = {k_stat:.0f}, p = {pettitt_p:.3e}) | "
        f"Pre-shift mean = {pre_mean:.2f} km2 -> Post-shift mean = {post_mean:.2f} km2"
    )

    jrc_qc.to_csv(OUTPUT_DIR / "Alau_JRC_QualityFiltered_1984_2021.csv", index=False)


if __name__ == "__main__":
    main()
