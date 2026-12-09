# Feasibility-Graded Robust Control (FGRC) for Comfort-Protected HVAC Demand Response

B.Tech Project I, Department of Electrical Engineering, Netaji Subhas University of Technology (NSUT), New Delhi.
Team: Suman Sharma (2023UEE4531), Diva Bhattacharya (2023UEE6547), Pulkit (2023UEE4522).
Supervisor: Dr. V. S. K. V. Harish.

A supervisory model-predictive controller that chooses the cooling setpoints of a five-zone office every 15 minutes during demand-response (DR) events. It minimizes HVAC electricity while keeping each occupant's discomfort over a stay within a budget. It does this even though the occupancy and temperature predictions are uncertain.

Fixed safety margins on stay-level comfort often leave the optimizer with no admissible command. FGRC instead tests the candidates against graded comfort tests (full margin κ = 1, half margin κ = ½, no margin κ = 0, then a soft tier). It always optimizes within the strictest test that at least one candidate passes.

## Setup

| Item | Value |
|---|---|
| Simulator | EnergyPlus 26.2.0 (build 4bd7a1f26f), 5-min time step. The version is recorded in every run's `eplusout.err`; see `results/v4/commission/*/eplusout.err`. |
| Building | EnergyPlus five-zone VAV office, air-cooled chiller, 463.6 m² |
| Climates | Melbourne (IWEC) and New Delhi (TMYx 2007–2021) |
| Actuation layers | L0: zone setpoints. L1: setpoints plus occupancy-based outdoor-air control. |
| Occupancy | Measured room presence (ASHRAE Global Occupant Behavior Database, Study 07), 5 rooms, 5-min bins |
| Forecaster | Neural ensemble, 24 past → 36 future bins |
| Thermal predictor | 5 ridge models (56 inputs), hold-out RMSE gate 0.35 K |
| Controller | 126 setpoint candidates, horizon 3 h, 37 occupancy scenarios. Comfort budget B = 0.25 K·h per stay; exposure is degree-hours outside 22–25 °C. |
| DR event | Weekdays 14:00–18:00 |

## Main results (simulation)

These are for New Delhi with L0+L1, reported against native setpoint control:

- Ventilation control alone saves 25.6 %. FGRC saves 29.0 % over the whole period (31.2 % in the event window), which is +3.1 kWh/day (95 % CI 2.9–3.3) over native + ventilation.
- The savings-first scenario MPC saves 31.1 %, but with 2–4 times as many serious comfort breaches. Comfort protection has a measurable energy cost.
- The fixed-margin controller had no admissible command at 54.5–85.7 % of decisions.
- Flexibility: the mean event reduction is 2.3 kW and the firm reduction (P10) is 1.3 kW. A reduction was delivered on every event day.
- Known failure: on 18 May (New Delhi, 34 °C outside) the half-margin test accepted a setback and one room reached 0.30 K·h.

These are simulation results for one building model and typical-year weather. They are not field measurements.

## Repository layout

```
src/            base library: building model, controller (control.py), forecaster training, accounting
src_v3/         FGRC (graded_control.py), Melbourne study runs, control-system analysis, figures, LaTeX tables
src_v4/         two-climate x two-layer study (building_v4, commission_v4, run_v4, analyze_v4, figures_v4, tables_v4)
scripts/, tests/
data/           building model (epJSON), processed occupancy groups and forecasts (data/v3)
results/v4/     commissioned models and error envelopes, analysis CSVs (pooled, per-replay, daily, paired, flexibility)
results/paper_tables/  CSVs behind every number in the paper
paper/          LaTeX source, figures, tables and compiled manuscript (FGRC_Applied_Energy_Manuscript.pdf)
presentation/   BTP-1 end-semester deck and its builder scripts
docs/           data sources and licences, method notes
```

## Reproducing

1. Install Python 3.12 and run `pip install -r requirements.txt`. Forecaster training also needs PyTorch.
2. Install EnergyPlus 26.2.0 and set `ENERGYPLUS_ROOT` to its folder.
3. Download the weather files into `data/weather/`:
   - Melbourne: `AUS_VIC.Melbourne.948660_IWEC.epw` (ASHRAE IWEC; licensed by ASHRAE, so not redistributed here).
   - New Delhi: `delhi_dl/tmyx/IND_DL_New.Delhi-Safdarjung.AP.421820_TMYx.2007-2021.epw` from climate.onebuilding.org.
4. Run the study, then regenerate the analysis, figures and tables:
   ```
   python src_v3/run_v3.py --workers 8 && python src_v3/run_ablation.py   # Melbourne L0 study
   python src_v4/commission_v4.py && python src_v4/run_v4.py              # New Delhi and L1 configurations
   python src_v3/analyze_v3.py && python src_v4/analyze_v4.py
   python src_v3/control_analysis.py                                     # linearization, poles, step, Bode
   python src_v4/figures_v4.py <outdir> && python src_v4/tables_v4.py <outdir>
   ```
5. Compile the paper with `cd paper && tectonic paper.tex`.

The raw EnergyPlus traces (about 5.6 GB) are not in the repository; the run scripts regenerate them. The analysis CSVs needed for every figure and table are included.

## Data and licences

- Code: MIT (see `LICENSE`).
- Occupancy data: ASHRAE Global Occupant Behavior Database, Study 07 (CC BY 4.0 in the repository metadata; the project website states ODbL 1.0). See `docs/DATA_SOURCES.txt`.
- EnergyPlus: its own licence, in `docs/third_party/`.
