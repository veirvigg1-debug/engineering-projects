# CFD verification and Fluent handoff
The four-branch Darcy-Weisbach network is a reduced-order turbulent pipe model; the new finite-difference benchmark is a separate laminar square duct. Do not claim full junction CFD or ANSYS use from these results.
 
## Reproduce the completed benchmark
Run duct_cfd.py. The pressure gradient is 0.5 Pa/m, side 20 mm, length 2 m, density 1.204 kg/m³ and viscosity 1.81e-5 Pa·s. With fully developed, unidirectional flow, the axial momentum equation becomes -∇²u = G/μ on the transverse square, with u=0 at walls. Central differences are solved on four grids, with an analytical Fourier-series solution for mean velocity. Open duct_velocity.vtk in ParaView (or another VTK reader) to inspect the reconstructed three-dimensional field. This is not a developing inlet or turbulence solution.

## Next: run in ANSYS Fluent (not yet executed)
1. Import square_duct_fluid_domain.step, verify mm-to-m units, generate three successively refined meshes, use a laminar incompressible air model and periodic streamwise pressure gradient (0.5 Pa/m), no-slip walls. Compare mean velocity with 0.3883343 m/s and pressure drop with 1 Pa.
2. Import selected_round_branch_domains.step (four separate fluid volumes, no junction). For each branch, use actual diameters and lengths from baseline_and_selected_branches.csv. Prescribe the corresponding volume flow (convert to mass flow with density); set a reference outlet pressure and no-slip walls. Estimate Reynolds number and select a suitable turbulence model with appropriate near-wall treatment. Record y+, convergence, mass imbalance and straight-pipe pressure drop. Compare only straight friction to the straight-pipe theory; the network adds minor losses K=1.5.
3. A network-level junction model requires a separate connected header geometry and actual boundary conditions. Do not claim header CFD until simulated and checked.
4. Save Fluent setup, mesh, residual plot, case/data files, flow rates, and pressure drops. Record actual mesh counts and independently assess sensitivity instead of claiming a preset agreement.
