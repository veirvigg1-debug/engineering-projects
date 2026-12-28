# Airflow-network calculation report

Prepared December 21, 2026. This is a newly executed, illustrative Python study.
It is not recovered output from the user's original Aspen Plus model.

## Question

How does selecting duct diameters change branch flow distribution in a simple
four-branch air network at fixed total volume flow?

## Assumptions

| Item | Value |
|---|---|
| Network | Four parallel horizontal round ducts between an ideal plenum and equal-pressure outlets |
| Branch lengths | 5, 10, 15 and 20 m |
| Baseline inside diameters | 125 mm for each branch |
| Candidate inside diameters | 100, 125, 150 and 175 mm per branch |
| Configurations screened | 4^4 = 256 |
| Prescribed total volume flow | 0.12 m³/s (120 L/s) |
| Equal-flow target | 0.03 m³/s (30 L/s) per branch |
| Assumed density / viscosity | 1.204 kg/m³ / 1.81e-5 Pa s |
| Assumed roughness | 0.15 mm |
| Assumed lumped loss coefficient | K = 1.5 per branch |

These are chosen study inputs, not recovered measurements or original Aspen inputs.

## Method

For each branch, velocity V = Q/A and Reynolds number Re = rho V D / mu.
Pressure loss is calculated as (f L/D + K) rho V²/2 using the Darcy friction factor.
The turbulent friction factor is solved from the implicit Colebrook relation.
The primary solver finds a common plenum pressure such that the sum of the
four pressure-dependent branch flows equals the prescribed total flow.

The objective is to minimize the largest absolute percentage deviation of a
branch flow from 30 L/s. This screens flow balance, not installed cost or global
energy efficiency. No material-cost or duct-space constraint is included.

## Executed results

| Quantity | Baseline | Best flow balance among the 256 choices |
|---|---:|---:|
| Maximum deviation from equal flow | 25.039% | 13.296% |
| Common branch pressure loss | 14.5458 Pa | 4.5426 Pa |
| Branch 1 inside diameter | 125 mm | 150 mm |
| Branch 2 inside diameter | 125 mm | 150 mm |
| Branch 3 inside diameter | 125 mm | 175 mm |
| Branch 4 inside diameter | 125 mm | 175 mm |

| Branch | Baseline flow (L/s) | Selected flow (L/s) |
|---|---:|---:|
| 1 | 37.5116 | 30.9723 |
| 2 | 31.1763 | 26.0112 |
| 3 | 27.1008 | 33.1123 |
| 4 | 24.2113 | 29.9041 |

The maximum flow deviation decreased by 11.74
percentage points, equivalent to a 46.90% relative reduction.
The selected case uses larger ducts and lower common pressure. This is not proof
of an economical design: space, noise, fan curves and installed costs were not evaluated.

## Numerical verification actually performed

- Mass balance and equal branch pressure checked for all 256 cases.
- Maximum volume-flow balance residual: 2.78e-17 m³/s.
- Maximum pressure residual: 5.46e-11 Pa.
- A separate simultaneous least-squares solver checked baseline and selected flows.
- Maximum flow disagreement between the two solvers: 1.16e-15 m³/s.
- Symmetric-duct, increasing-length-loss and decreasing-diameter-loss checks passed.
- Minimum final Reynolds number across all cases: 6037.1, above 4000.

The code includes a transition-region interpolation for intermediate solver
iterations; no reported final branch flow lies in that transition regime.
These checks verify numerical consistency, not experimental accuracy.

## Interpretation and limits

Unequal lengths create unequal flow resistance even at equal diameters. Changing
diameters changes resistance and redistributes the fixed total flow. The selected
configuration improves the stated balance metric, but its flows are still unequal.
No claim is made about a complete residential HVAC design, achieved field savings,
Aspen Plus execution, experimental validation or the user's independent authorship.

The model assumes steady, incompressible, isothermal flow; no leakage, elevation,
heat exchange, supply-header losses, filters, fan curve, or variable fitting loss
coefficients. The lumped K values are independent assumptions. Actual duct selection
requires geometry, fitting, noise, safety and installation constraints.

## Reproduce

Run `python airflow_study.py` with numpy, scipy and matplotlib installed.
Results are saved in `results/`; the comparison figure is in `figures/`.

## Engineering reference

[ASHRAE Handbook, Chapter 21: Duct Design](https://handbook.ashrae.org/Handbooks/F21/IP/F21_Ch21/F21_Ch21_ip.aspx),
Darcy/Colebrook treatment and network pressure balancing. Consulted December 21, 2026.
