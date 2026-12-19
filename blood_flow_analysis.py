"""
Project Team 4 - F26

Hagen-Poiseuille:  Q = (dP * pi * r^4) / (8 * eta * L)
Resistance:        R = (8 * eta * L) / (pi * r^4)   ->  Q = dP / R

units (SI): r [m], L [m], eta [Pa.s], dP [Pa], Q [m^3/s], R [Pa.s/m^3]
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


# parameter setup

BASELINE = {
    "radius": 2.0e-3,      # 2 mm
    "length": 0.10,        # 10 cm
    "viscosity": 3.5e-3,   # 3.5 mP.s (normal blood, ~3.5 cP)
    "pressure": 4000.0,    # 4000 Pa (~30 mmHg)
}

# param arrays for testing
# i used np linspace over np.arrange because a linear increment was more appropriate
radius_rng = np.linspace(0.5e-3, 4.0e-3, 50)      # 0.5 - 4 mm
length_rng = np.linspace(0.05, 0.50, 50)          # 5 - 50 cm
viscosity_rng = np.linspace(2.0e-3, 6.0e-3, 50)   # 2 - 6 mPa.s
pressure_rng = np.linspace(1000.0, 8000.0, 50)    # 1000 - 8000 Pa


# calculation routines
def flow_rate(radius, length, viscosity, pressure): # input can be scalar or np array
    return (pressure * np.pi * radius ** 4) / (8 * viscosity * length)

def flow_vs_parameter(name, values):
    # vary the input param, keep others at baseline
    flows = []
    for val in values:
        cur = BASELINE.copy()
        cur[name] = val
        flows.append(
            flow_rate(
                cur["radius"],
                cur["length"],
                cur["viscosity"],
                cur["pressure"],
            )
        )
    return np.array(flows, dtype=float)

Q_radius = flow_vs_parameter("radius", radius_rng)
Q_length = flow_vs_parameter("length", length_rng)
Q_viscosity = flow_vs_parameter("viscosity", viscosity_rng)
Q_pressure = flow_vs_parameter("pressure", pressure_rng)


def resistance(radius, length, viscosity):
    return (8 * viscosity * length) / (np.pi * radius ** 4)

def resistance_vs_parameter(name, values):
    # same logic
    flows_or_res = []
    for val in values:
        current = {k: v for k, v in BASELINE.items() if k != "pressure"} # pressure doesn't affect resistance
        current[name] = val
        flows_or_res.append(
            resistance(
                current["radius"],
                current["length"],
                current["viscosity"],
            )
        )
    return np.array(flows_or_res, dtype=float)


R_radius = resistance_vs_parameter("radius", radius_rng)
R_length = resistance_vs_parameter("length", length_rng)
R_viscosity = resistance_vs_parameter("viscosity", viscosity_rng)

# example of total resistance for consecutive segments
# we vary the segment length and radii while 
# keeping viscosity of the blood the same, self explanatory
seg_radius = np.array([2.0e-3, 1.5e-3, 1.0e-3])
seg_length = np.array([0.10, 0.08, 0.05])
seg_resistance = resistance(seg_radius, seg_length, BASELINE["viscosity"])
R_total_series = np.sum(seg_resistance)
Q_series = BASELINE["pressure"] / R_total_series

print("series segment resistances (Pa.s/m^3):", seg_resistance)
print(f"Total series resistance : {R_total_series:.3e} Pa.s/m^3")
print(f"Flow through the series : {Q_series * 1e6:.4f} mL/s\n")


# parameter comparison table
Q_base = flow_rate(**BASELINE)
R_base = resistance(BASELINE["radius"], BASELINE["length"], BASELINE["viscosity"])


def build_table(name: str, values: np.ndarray, flows: np.ndarray,
                resists: np.ndarray, unit_scale: int, unit_label: str):
    
    df = pd.DataFrame({
        "Parameter": name,
        f"Value ({unit_label})": values * unit_scale,
        "Flow Q (mL/s)": flows * 1e6,
        "Resistance R (Pa.s/mL)": resists * 1e-6,
    })
    df["Flow change (%)"] = (flows - Q_base) / Q_base * 100
    df["Resistance change (%)"] = (resists - R_base) / R_base * 100
    return df

# full param sweep tables
radius_df = build_table("radius", radius_rng, Q_radius, R_radius, 1e3, "mm")
length_df = build_table("length", length_rng, Q_length, R_length, 1e2, "cm")
viscosity_df = build_table("viscosity", viscosity_rng, Q_viscosity, R_viscosity, 1e3, "mPa.s")
sweep_df = pd.concat([radius_df, length_df, viscosity_df], ignore_index=True)

sweep_df.round(4).to_csv("parameter_sweeps.csv", index=False)


# scenario table: specific conditions vs baseline
scenarios = [
    ("Baseline", 1.0, 1.0, 1.0, 1.0),
    ("Radius -20% (stenosis)", 0.8, 1.0, 1.0, 1.0),
    ("Radius -50% (severe stenosis)", 0.5, 1.0, 1.0, 1.0),
    ("Radius +20% (dilation)", 1.2, 1.0, 1.0, 1.0),
    ("Length x2", 1.0, 2.0, 1.0, 1.0),
    ("Viscosity +50% (e.g. high hematocrit)", 1.0, 1.0, 1.5, 1.0),
    ("Viscosity -30%", 1.0, 1.0, 0.7, 1.0),
    ("Pressure x1.5", 1.0, 1.0, 1.0, 1.5),
]

rows = []
for label, fr, fl, fv, fp in scenarios:
    r = BASELINE["radius"] * fr
    L = BASELINE["length"] * fl
    eta = BASELINE["viscosity"] * fv
    dP = BASELINE["pressure"] * fp
    Q = flow_rate(r, L, eta, dP)
    R = resistance(r, L, eta)
    rows.append({
        "Condition": label,
        "Radius (mm)": r * 1e3,
        "Length (cm)": L * 1e2,
        "Viscosity (mPa.s)": eta * 1e3,
        "Pressure (Pa)": dP,
        "Flow Q (mL/s)": Q * 1e6,
        "Resistance R (Pa.s/mL)": R * 1e-6,
        "Flow change (%)": (Q - Q_base) / Q_base * 100,
        "Resistance change (%)": (R - R_base) / R_base * 100,
    })

scenario_df = pd.DataFrame(rows)
pd.set_option("display.width", 200)
pd.set_option("display.max_columns", None)
print("Scenario comparison table:")
print(scenario_df.round(3).to_string(index=False))

scenario_df.round(4).to_csv("scenario_comparison.csv", index=False)



# graph visualizations

# fig 1: radius vs flow rate and resistance
fig1, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.5))
ax1.plot(radius_rng * 1e3, Q_radius * 1e6, color="tab:red", label="Flow rate")
ax1.axvline(BASELINE["radius"] * 1e3, color="gray", ls="--", label="Baseline")
ax1.set_xlabel("Vessel radius (mm)")
ax1.set_ylabel("Flow rate (mL/s)")
ax1.set_title("Radius vs Flow Rate (Q ∝ r⁴)")
ax1.grid(alpha=0.3)
ax1.legend()

ax2.plot(radius_rng * 1e3, R_radius * 1e-6, color="tab:blue", label="Resistance")
ax2.axvline(BASELINE["radius"] * 1e3, color="gray", ls="--", label="Baseline")
ax2.set_xlabel("Vessel radius (mm)")
ax2.set_ylabel("Resistance (Pa·s/mL)")
ax2.set_title("Radius vs Resistance (R ∝ 1/r⁴)")
ax2.set_yscale("log")
ax2.grid(alpha=0.3, which="both")
ax2.legend()
fig1.tight_layout()
fig1.savefig("fig1_radius_flow_resistance.png", dpi=150)

# Figure 2: viscosity, length and pressure comparisons (subplots)
fig2, axes = plt.subplots(2, 2, figsize=(12, 9))

# (a) viscosity
a = axes[0, 0]
a.plot(viscosity_rng * 1e3, Q_viscosity * 1e6, color="tab:red", label="Flow rate (mL/s)")
a.set_xlabel("Viscosity (mPa·s)")
a.set_ylabel("Flow rate (mL/s)", color="tab:red")
a.set_title("Effect of Viscosity")
a.grid(alpha=0.3)
a2 = a.twinx()
a2.plot(viscosity_rng * 1e3, R_viscosity * 1e-6, color="tab:blue", label="Resistance (Pa·s/mL)")
a2.set_ylabel("Resistance (Pa·s/mL)", color="tab:blue")
h1, l1 = a.get_legend_handles_labels()
h2, l2 = a2.get_legend_handles_labels()
a.legend(h1 + h2, l1 + l2, loc="upper center")

# (b) length
b = axes[0, 1]
b.plot(length_rng * 1e2, Q_length * 1e6, color="tab:red", label="Flow rate (mL/s)")
b.set_xlabel("Vessel length (cm)")
b.set_ylabel("Flow rate (mL/s)", color="tab:red")
b.set_title("Effect of Vessel Length")
b.grid(alpha=0.3)
b2 = b.twinx()
b2.plot(length_rng * 1e2, R_length * 1e-6, color="tab:blue", label="Resistance (Pa·s/mL)")
b2.set_ylabel("Resistance (Pa·s/mL)", color="tab:blue")
h1, l1 = b.get_legend_handles_labels()
h2, l2 = b2.get_legend_handles_labels()
b.legend(h1 + h2, l1 + l2, loc="upper center")

# (c) pressure difference vs flow
c = axes[1, 0]
c.plot(pressure_rng, Q_pressure * 1e6, color="tab:green", label="Flow rate")
c.set_xlabel("Pressure difference (Pa)")
c.set_ylabel("Flow rate (mL/s)")
c.set_title("Effect of Pressure Difference (Q ∝ ΔP)")
c.grid(alpha=0.3)
c.legend()

# (d) percentage change comparison of scenarios
d = axes[1, 1]
y = np.arange(len(scenario_df))
d.barh(y, scenario_df["Flow change (%)"], color="tab:red", alpha=0.7, label="Flow change (%)")
d.set_yticks(y)
d.set_yticklabels(scenario_df["Condition"], fontsize=8)
d.axvline(0, color="black", lw=0.8)
d.set_xlabel("Change vs baseline (%)")
d.set_title("Scenario Comparison: Flow Change")
d.grid(alpha=0.3, axis="x")
d.legend()

fig2.tight_layout()
fig2.savefig("fig2_viscosity_length_pressure.png", dpi=150)

plt.show()
