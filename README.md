# Blood Flow and Vessel Resistance Analysis — Group 4

This project models the effects of vessel radius, length, viscosity and pressure difference on theoretical blood flow and resistance. No patient data are used.

## Run

Install dependencies with `pip install -r requirements.txt`, then run `python blood_flow_analysis.py` from this directory. The script generates two figures and two CSV output tables. The input CSV documents the constants defined in the script; it is not read by the script.

## Model and algorithm

Hagen–Poiseuille: Q = ΔP π r⁴ / (8 μ L). Resistance: R = 8 μ L / (π r⁴). For segments in series, total resistance is the sum of individual resistances. Percentage change = 100 × (value − baseline) / baseline.

The script uses NumPy to generate 50 values per parameter and calculate flow and resistance, pandas to organize results, and Matplotlib to plot them. The baseline is 2 mm radius, 10 cm length, 3.5 mPa·s viscosity and 4000 Pa pressure difference. The selected radius corresponds to a diameter of 4 mm, which is within the reported human coronary artery diameter range (2.6–5.0 mm) [9]. A blood viscosity of 3.5 mPa·s was selected based on the high-shear viscosity assumption in the literature [9]. The segment length and pressure difference are illustrative simulation assumptions, not measured patient data. These inputs do not establish a physiologically validated baseline. See [References](references.md).

## Files

- `blood_flow_analysis.py`: original team-member implementation, unchanged.
- `input_parameters.csv`: baseline and sweep ranges.
- `scenario_comparison.csv`: eight selected scenarios.
- `parameter_sweeps.csv`: 150 rows for radius, length and viscosity; pressure is plotted but not exported in this table.
- `fig1_radius_flow_resistance.png`: radius effects.
- `fig2_viscosity_length_pressure.png`: remaining effects and scenario comparison.
- `requirements.txt`: dependencies.
- `references.md`: scientific and software references.

## Limitations

The model assumes steady, fully developed laminar flow in rigid circular vessels with constant Newtonian viscosity. Some simulated conditions, including the baseline flow of 71.81 mL/s, may violate the laminar-flow assumption; the baseline is a theoretical reference, not a normal physiological flow measurement. The model is not clinically validated. 
