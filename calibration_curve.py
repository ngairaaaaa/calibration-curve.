"""
UV-Vis calibration curve analysis
---------------------------------
Fits a straight line (Beer-Lambert law: A = m*C + c) to standard solutions,
checks the fit quality, and uses it to estimate the concentration of
unknown samples. Also reports the limit of detection (LOD) and
limit of quantification (LOQ).

All data below is simulated, so no confidential lab data is used.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


def make_demo_data(seed=42):
    """Simulate absorbance readings for standards and unknown samples."""
    rng = np.random.default_rng(seed)
    concentrations = np.array([0, 2, 4, 6, 8, 10])        # mg/L
    true_slope, true_intercept = 0.052, 0.004
    absorbance = true_slope * concentrations + true_intercept
    absorbance += rng.normal(0, 0.004, size=len(concentrations))  # instrument noise
    standards = pd.DataFrame({"concentration_mg_L": concentrations,
                              "absorbance": absorbance.round(4)})
    unknowns = pd.DataFrame({"sample_id": ["Sample A", "Sample B", "Sample C", "Sample D"],
                             "absorbance": [0.153, 0.298, 0.412, 0.675]})
    return standards, unknowns


def fit_calibration(standards):
    """Least-squares line fit. Returns slope, intercept, R^2 and residual std dev."""
    x = standards["concentration_mg_L"].to_numpy()
    y = standards["absorbance"].to_numpy()
    slope, intercept = np.polyfit(x, y, 1)
    predicted = slope * x + intercept
    ss_res = np.sum((y - predicted) ** 2)
    ss_tot = np.sum((y - y.mean()) ** 2)
    r_squared = 1 - ss_res / ss_tot
    residual_sd = np.sqrt(ss_res / (len(x) - 2))   # n - 2 degrees of freedom
    return slope, intercept, r_squared, residual_sd


def predict_concentration(absorbance, slope, intercept):
    """Invert the calibration line: C = (A - c) / m."""
    return (absorbance - intercept) / slope


def main():
    standards, unknowns = make_demo_data()
    slope, intercept, r2, sd = fit_calibration(standards)

    # Detection limits (ICH convention): LOD = 3.3*sd/slope, LOQ = 10*sd/slope
    lod = 3.3 * sd / slope
    loq = 10 * sd / slope

    # Estimate unknowns and flag any that fall outside the calibrated range
    unknowns["concentration_mg_L"] = predict_concentration(
        unknowns["absorbance"], slope, intercept).round(2)
    low, high = standards["concentration_mg_L"].min(), standards["concentration_mg_L"].max()
    unknowns["in_range"] = unknowns["concentration_mg_L"].between(low, high)

    print(f"Equation: A = {slope:.4f} * C + {intercept:.4f}")
    print(f"R^2 = {r2:.4f} | LOD = {lod:.2f} mg/L | LOQ = {loq:.2f} mg/L\n")
    print(unknowns.to_string(index=False))

    unknowns.to_csv("results.csv", index=False)

    # Plot
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.scatter(standards["concentration_mg_L"], standards["absorbance"],
               label="Standards", zorder=3)
    xs = np.linspace(low, high, 100)
    ax.plot(xs, slope * xs + intercept, color="black",
            label=f"Fit: A = {slope:.3f}C + {intercept:.3f} (R² = {r2:.4f})")
    ax.scatter(unknowns["concentration_mg_L"], unknowns["absorbance"],
               marker="x", color="red", label="Unknown samples", zorder=3)
    ax.set_xlabel("Concentration (mg/L)")
    ax.set_ylabel("Absorbance")
    ax.set_title("UV-Vis calibration curve")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig("calibration_curve.png", dpi=150)


if __name__ == "__main__":
    main()
