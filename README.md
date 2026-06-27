# Peridynamics with absorbing boundary for seismic rock-slope response

This repository contains the numerical code, case definitions, input records, post-processing scripts, and manuscript source files used for a peridynamic study of seismic response in jointed rock slopes.

## Repository structure

- `sci_slope_study/src/`: Fortran source code for the peridynamic slope model.
- `sci_slope_study/cases/`: joint-geometry case definitions.
- `sci_slope_study/input/`: small input records used by the simulations and validation cases.
- `sci_slope_study/scripts/`: PowerShell and Python scripts for building, running, summarizing, and plotting.
- `sci_slope_study/validation/`: one-dimensional absorbing-boundary validation code and small validation data.
- `manuscript/`: LaTeX manuscript source, bibliography, and figures.

Large numerical result directories and build artifacts are intentionally excluded from the repository. They can be regenerated from the source code and scripts.

## Build

From `sci_slope_study`:

```powershell
.\scripts\build.ps1
```

The build script compiles the Fortran source under `src/`.

## Run examples

Run a smoke test:

```powershell
.\scripts\run_cases.ps1 -Smoke
```

Run one response case:

```powershell
.\scripts\run_cases.ps1 -Case 00_homogeneous
```

Run the response matrix:

```powershell
.\scripts\run_cases.ps1
```

Summarize response metrics:

```powershell
.\scripts\summarize.ps1
```

## Notes

The model uses a bond-based peridynamic formulation with prescribed traction-free joint segments and viscous absorbing boundaries on the truncated bottom and side boundaries. The current response analyses isolate transient acceleration amplification associated with discontinuity geometry; they do not include gravity initialization, joint frictional contact, joint closure, or progressive sliding stability.
