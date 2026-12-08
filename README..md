# UV-Vis Calibration Curve Analysis (Python)

## What it does
This script analyses UV-Vis spectrophotometer data the way a QC lab would:

1. Takes absorbance readings from standard solutions of known concentration.
2. Fits a straight line (Beer-Lambert law) and reports the equation and R².
3. Calculates the limit of detection (LOD) and limit of quantification (LOQ).
4. Uses the line to estimate the concentration of unknown samples.
5. Flags any result that falls outside the calibrated range, since it can't be trusted.
6. Saves a results table (`results.csv`) and a plot (`calibration_curve.png`).

The data is simulated, so no confidential lab data is used.

## How to run
```
pip install numpy pandas matplotlib
python calibration_curve.py
```
To use real data, replace `make_demo_data()` with `pd.read_csv("your_file.csv")`
(columns: `concentration_mg_L`, `absorbance`).

## What I learnt
- **Turning a lab routine into code.** I've done calibration curves by hand and in Excel.
  Writing it in Python made me spell out every step, and it's now repeatable on any dataset in seconds.
- **A high R² isn't enough.** Sample D came out at 13 mg/L, above my highest standard (10 mg/L).
  Extrapolating beyond the calibrated range is unreliable, so I added an `in_range` check.
- **Detection limits come from the fit.** LOD and LOQ are calculated from the residual standard
  deviation and the slope, using n − 2 degrees of freedom for a two-parameter line.
- **Small functions are easier to test.** Splitting the work into data, fitting, and prediction
  functions made bugs easier to find and the code easier to reuse.
- **Simulated data with a fixed random seed** gives the same output every run, which makes a
  project easy to share and reproduce.
