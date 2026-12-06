# Archived simulation data

## Single element

The `Parametric analysis/` CSVs each contain 2,005 rows, spanning 8.25–24.75 GHz in five parameter sweeps. `feedline.csv` varies feedline width, `Gnd_hrz.csv` and `Gnd_ver.csv` vary the horizontal and vertical ground cuts, and `Midstrip.csv` varies central-strip width. These data are exported results, not stored Optimetrics jobs. The manuscript gives the nominal central strip as 1.00 mm, a simulated minimum S11 of −48.691 dB at 16.4587 GHz, and an approximate 13.86–18.315 GHz matched interval.

## Four-port array

| CSV in `MIMO/` | Signals |
| --- | --- |
| `Isolation.csv` | **Reflection** S11, S22, S33 and S44, despite the original filename |
| `Transmission.csv` | Six distinct off-diagonal S-parameter magnitude traces in dB |
| `ECC & DG.csv` | Envelope correlation coefficient and corresponding diversity-gain estimates |
| `CCL.csv` | Channel capacity loss for the labeled pairs |
| `MEG.csv` | Mean effective gain traces and ratios for the labeled pairs |
| `TARC.csv` | Total active reflection coefficient traces for the labeled pairs |
| `Radiation pattern.csv` | 362 angular samples at 15.4 GHz with Phi and Theta gain columns |

The frequency-swept MIMO CSVs have 401 points from 8.25 to 24.75 GHz. The following are **sampled points**, not interpolated −10 dB crossings:

| Reflection | First and last samples at or below −10 dB (GHz) | Minimum (dB) | Frequency (GHz) |
| --- | ---: | ---: | ---: |
| S11 | 12.829–19.223 | −21.60 | 15.386 |
| S22 | 12.829–19.305 | −21.98 | 15.428 |
| S33 | 12.788–19.264 | −22.07 | 15.428 |
| S44 | 12.829–19.264 | −21.51 | 15.428 |

Across sampled points within 12.8–19.2 GHz, the least isolated trace is S14, at −41.14 dB around 13.613 GHz. This describes the supplied export only. No same-condition baseline transmission sweep is provided to isolate the effect of the ground bridges. Magnitude-only columns are not a complete complex Touchstone dataset.

## What still needs validation

Rebuild all four port assignments and verify the solution setup and air region before comparing a fresh solve against the exports. Re-simulate the physical connector or probe launches and actual manufactured stack-up before interpreting measured matching or isolation. No measured S-parameters, chamber measurements, or bending-test results are included.
