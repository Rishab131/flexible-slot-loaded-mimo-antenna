# Flexible slot-loaded antenna: single element and four-port MIMO

HFSS design files, simulation data, and PCB layout derivatives for two flexible antenna configurations on a modeled Melinex PET substrate. The single element uses a slot-loaded radiator and a defected ground. The array places four rotated radiators on a shared substrate and connects the four reverse-side ground sections.

| Configuration | Modeled substrate | Approximate simulated −10 dB band |
| --- | --- | --- |
| Single element | 20 × 30 × 0.8 mm | 13.86–18.315 GHz |
| Connected-ground four-port array | 56 × 56 × 0.8 mm | 12.8–19.2 GHz |

These are simulated results reported in the [manuscript](final.docx). The package does not establish measured RF performance, bending performance, or fabrication readiness.

## Repository guide

| Path | What it contains |
| --- | --- |
| [final.docx](final.docx) | Manuscript: design evolution, matching, coupling, equivalent circuits, current distribution, and diversity metrics |
| [Project13.aedt](Project13.aedt) | Original Ansys Electronics Desktop/HFSS source containing the single-element and MIMO designs |
| [Project13.aedtresults/](Project13.aedtresults/) | Original companion result files and caches; keep next to the AEDT file |
| [Parametric analysis/](Parametric%20analysis/) | Single-element feedline, ground-slot, and central-strip sweeps with CSV data and plots |
| [MIMO/](MIMO/) | Four-port reflection and transmission CSVs, diversity metrics, radiation cuts, surface-current plots, and equivalent-circuit assets |
| [pcb/](pcb/) | Single-element and four-port PCB layouts and geometry notes |
| [docs/simulation-data.md](docs/simulation-data.md) | Data dictionary, cross-checks, and limitations |

## Reproduce and review

1. Open `Project13.aedt` in Ansys Electronics Desktop and select the relevant HFSS design. The project header records Ansys 2025 R2 Student.
2. Use the CSVs to reproduce the archived curves. The first row names the signals and units. See the data notes for an important mismatch between the reflection file name and its contents.
3. Open the board layouts in KiCad to inspect the geometry independently of HFSS. See the PCB notes before making stack-up, connector or fabrication decisions.

The supplied four-element model has four feed sheets but only one assigned lumped port and no stored solution setup for that geometry. The CSVs are the supplied simulation exports, not the result of a new solve. Keep the original files intact and treat the PCB outputs as geometry translations until they are checked with the actual fabrication stack-up and launch.
