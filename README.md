# Flexible Slot-Loaded Antenna | Single Element & Four-Port MIMO

This project starts with a flexible, single-feed antenna and builds it into a four-port multiple-input multiple-output (MIMO) array. The front copper uses a slot-loaded radiator. On the back, the single element uses a slotted T-shaped ground and the array connects four of these ground sections into one network.

[Single-element design](#1-single-element-design) · [Four-port array](#2-four-port-mimo-array) · [Radiation and diversity](#3-radiation-and-diversity) · [PCB layouts](#4-kicad-pcb-layouts) · [Files and reproduction](#5-files-and-reproduction)

| | Single element | Four-port MIMO |
| --- | --- | --- |
| Modeled substrate size | 20 × 30 × 0.8 mm | 56 × 56 × 0.8 mm |
| Approximate simulated −10 dB match | 13.86–18.315 GHz | 12.8–19.2 GHz |
| Principal reflection minimum | −48.691 dB at 16.4587 GHz | About −22 dB near 15.4 GHz |
| Feed arrangement | One printed feed | Four feeds, one at each board edge |

Both designs model Melinex PET with relative permittivity **2.9** and loss tangent **0.06**. These are **simulation results**, not measurements of fabricated or bent prototypes. The archived four-port model does not contain a complete four-port solve setup.

## 1. Single-element design

![Dimensioned front-side slot radiator and reverse-side slotted T-shaped ground](docs/figures/single-element-geometry.png)

The design starts with a U-shaped radiator and a solid T-shaped ground. The intermediate stages add a circular conducting feature, cut a connected slot into the ground, and add a central branch. The final version turns the trident-shaped feature into an aperture in a rectangular conductor, leaving the feed connected to the surrounding copper. This shifts the dominant matching notch to about 16.46 GHz and gives one continuous principal matched band in the simulation.

![Simulated S11 comparing the four intermediate stages and the final slot-loaded single element](docs/figures/single-element-stage-reflection.png)

<details>
<summary>See the four development stages and the final topology</summary>

![Front and back geometry for stages 1 through 4](docs/figures/single-element-stages.png)

![Final slot-loaded single-element topology](docs/figures/single-element-final-topology.png)

</details>

### Parameter sweeps and equivalent circuit

The nominal geometry uses a **1.25 mm feed**, **2.0 mm horizontal and vertical ground openings**, and a **1.00 mm central strip**. The sweeps show how these dimensions change the depth and location of the S11 minimum. They do not establish fabrication tolerances. The lumped RLC model captures the main notch near 16.5 GHz, but not all of the smaller features of the distributed antenna.

<details>
<summary>Open the four parameter sweeps and the circuit comparison</summary>

| Sweep | Plot |
| --- | --- |
| Feedline width | ![Feedline width sweep](docs/figures/feedline-width.png) |
| Horizontal ground gap | ![Horizontal ground gap sweep](docs/figures/horizontal-ground-gap.png) |
| Vertical ground gap | ![Vertical ground gap sweep](docs/figures/vertical-ground-gap.png) |
| Central strip width | ![Central strip width sweep](docs/figures/central-strip-width.png) |

![Single-element lumped equivalent circuit](docs/figures/single-element-circuit.png)

![Equivalent-circuit reflection compared with the proposed single element](docs/figures/single-element-circuit-reflection.png)

</details>

[Single-element sweep CSVs](results/single-element/data/) · [Editable single-element PCB](pcb/single-element/single-element.kicad_pcb)

## 2. Four-port MIMO array

![Four rotated radiators and the connected reverse-side ground on the 56 mm square substrate](docs/figures/four-port-connected-ground.png)

Four copies of the radiator are rotated in 90° steps. Each has its own edge feed. The baseline uses four separate slotted grounds. The proposed layout adds copper bridges between them, forming a continuous reverse-side network around an open central region. In the supplied comparison, the bridges move the main reflection minimum from about 15.9 to 15.4 GHz and extend the upper −10 dB edge from roughly 19.0 to 19.2 GHz. The comparison does not isolate the bridges' effect on interport coupling.

| Port matching | Interport coupling |
| --- | --- |
| ![Simulated S11, S22, S33 and S44](docs/figures/four-port-reflection.png) | ![Simulated transmission for all six unique port pairs](docs/figures/four-port-transmission.png) |

**How to read the plots.** Diagonal terms S11 through S44 measure reflection at each port with the others terminated at the reference impedance. The six off-diagonal curves measure coupling between pairs, even though the original transmission figure uses a reflection label on its vertical axis. Over the sampled points in the approximate 12.8–19.2 GHz matched window, the highest transmitted magnitude was **−41.14 dB**, for **S14 at 13.613 GHz**. This is an archived simulation result, not measured isolation.

<details>
<summary>Compare the separate-ground baseline and inspect the array equivalent circuit</summary>

![Stage 1 with four separate ground sections](docs/figures/four-port-separate-ground.png)

![Reflection response for the separate and connected grounds](docs/figures/four-port-ground-comparison.png)

The four-port circuit has a local RLC section per radiator and coupling branches between neighboring sections. Its comparison reproduces the main displayed transmission notch near **21.4 GHz**. That notch is above the main matched band and is not evidence of another operating band. The circuit comparison is for a displayed transmission response, not validation of a full complex 4 × 4 S-matrix.

![Four-port lumped equivalent circuit](docs/figures/four-port-circuit.png)

![Displayed transmission trace compared with the equivalent circuit](docs/figures/four-port-circuit-transmission.png)

</details>

[Four-port CSVs](results/four-port/data/) · [Editable four-port PCB](pcb/four-port/four-port-flex.kicad_pcb)

## 3. Radiation and diversity

| Surface current | Radiation cuts |
| --- | --- |
| ![Magnitude and direction of surface currents for a single excited feed in the four-port array](docs/figures/four-port-surface-current.png) | ![Original E-plane and H-plane co- and cross-polar radiation cuts](docs/figures/four-port-radiation-cuts.png) |

The surface-current image shows the field solution for the displayed **single-feed excitation**, not simultaneous excitation of all four feeds. The original polar figure does not identify the radial units, frequency, or excited port. It can be read qualitatively; do not infer an absolute gain from its ticks. A separate angular export is labeled 15.4 GHz.

<details>
<summary>See the four diversity and active-matching plots</summary>

| Result | Interpretation |
| --- | --- |
| ![Envelope correlation coefficient and diversity gain traces](docs/figures/four-port-ecc-dg.png) | **ECC / DG:** The displayed pairs have low estimated correlation. DG is derived from ECC, not independently measured. |
| ![Channel capacity loss traces for selected port pairs](docs/figures/four-port-ccl.png) | **CCL:** The plotted pairwise estimates do not independently establish a full four-channel capacity penalty. |
| ![Total active reflection coefficient for selected labeled pairs](docs/figures/four-port-tarc.png) | **TARC:** Active matching depends on relative excitation phase. Phase vectors are not supplied, so these are not worst-case values. |
| ![Mean effective gain and ratios for the displayed port cases](docs/figures/four-port-meg.png) | **MEG:** The plotted ratios remain close to each other. They do not verify measured gain or balance in a specified propagation environment. |

</details>

The [manuscript](docs/antenna-manuscript.docx) includes the equivalent-circuit equations, the diversity definitions and a comparison with published antennas. Its comparison table distinguishes simulation from measurement and indicates where other studies include bending tests.

## 4. KiCad PCB layouts

The editable boards translate the HFSS conductor geometry into front copper, reverse-side ground, and board outlines. The single-element board replays the archived geometry operations. The four-port board follows the conductor contours recovered from the archived HFSS facet cache.

| Board | Front copper | Back copper |
| --- | --- | --- |
| [Single element](pcb/single-element/single-element.kicad_pcb) | ![Single-element KiCad front copper](pcb/single-element/previews/F.Cu.svg) | ![Single-element KiCad back copper](pcb/single-element/previews/B.Cu.svg) |
| [Four-port array](pcb/four-port/four-port-flex.kicad_pcb) | ![Four-port KiCad front copper](pcb/four-port/front-preview.svg) | ![Four-port KiCad connected back copper](pcb/four-port/back-preview.svg) |

**Layout review only.** Both files open in KiCad 10. The rules checker flags **2 single-element** and **5 four-port** source-preserved copper-to-edge violations. Connector launches, the manufacturing stack-up, and coverlay have not been designed or validated. Do not send these layouts or review exports for fabrication as-is. See the [PCB notes](pcb/) for the conversion and the checks still needed.

## 5. Files and reproduction

| Start here | What it contains |
| --- | --- |
| [HFSS model](models/hfss/Project13.aedt) | Original single-element and MIMO designs. Keep the companion results directory alongside the AEDT file. |
| [Single-element results](results/single-element/) | CSV parameter sweeps, Origin projects, and plots |
| [Four-port results](results/four-port/) | Reflection, transmission, diversity and radiation data, surface-current images, and circuit drawings |
| [PCB layouts](pcb/) | Editable KiCad boards, previews, geometry generation scripts and single-element review Gerbers |
| [Simulation data guide](docs/simulation-data.md) | Data dictionary, sampled matching limits, and interpretation notes |
| [Manuscript](docs/antenna-manuscript.docx) | Full study with figures, modeling details, and references |
| [Source checksum manifest](docs/original-files.sha256) | SHA-256 hashes for the original project files at their reorganized paths |

1. **Inspect the geometry:** Open `models/hfss/Project13.aedt` in Ansys Electronics Desktop. The source project header records 2025 R2 Student. Select the single-element or MIMO design in the project tree.
2. **Replot the results:** Use the CSVs under `results/`. Headers identify the traces and their units. Array reflection and transmission now have separate, descriptive filenames.
3. **Inspect the artwork:** Open the board of interest in KiCad 10 and toggle F.Cu, B.Cu and Edge.Cuts. Use the PCB notes to distinguish the modeled thickness from an actual fabrication stack-up.
4. **Re-solve before making new RF claims:** The archive has four feed sheets but only one assigned four-port-model lumped port, no saved solve setup for that geometry, and a shallow air box. The exported CSVs are not a replacement for a fully configured solve or a measured four-port network. The magnitude-only CSVs cannot recreate a complex Touchstone file.
