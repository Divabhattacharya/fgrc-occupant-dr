"""BTP-1 end-semester deck, rebuilt on the FGRC manuscript and the supervisor's review.
Run: python build_btp_deck.py  ->  BTP1_EndSem_FGRC.pptx
Every number comes from the compiled manuscript or from results/ (see code/figures_ppt.py)."""
from pathlib import Path
exec(open(Path(__file__).parent / "deck_helpers.py").read())

FIG = HERE.parent / "figures" / "color"
NEW = HERE / "img_new"
ACC = RGBColor(0x1F, 0x3B, 0x5B)          # single accent colour (dark blue)
FOOT = "BTP-1 End-Semester Review  |  Department of Electrical Engineering, NSUT"
TOTAL = {"n": 0}


def slide(title, section=None):
    s = prs.slides.add_slide(BLANK)
    n = len(prs.slides)
    if section:
        text(s, 0.6, 0.3, 9, 0.3, [{"t": section, "s": 11, "c": GREY}])
    text(s, 0.6, 0.55, 12.1, 0.7, [{"t": title, "s": 26, "b": True, "c": BLACK}], line=1.0)
    hline(s, 0.6, 6.92, 12.13, lw=0.5, color=RULE)
    text(s, 0.6, 7.0, 9.5, 0.3, [{"t": FOOT, "s": 9.5, "c": MID}])
    text(s, 11.73, 7.0, 1.0, 0.3, [{"t": str(n), "s": 9.5, "c": MID, "align": PP_ALIGN.RIGHT}])
    return s


def img(s, folder, name, x, y, w, h):
    p = folder / name
    iw, ih = Image.open(p).size
    r = iw / ih
    ww, hh = (h * r, h) if w / h > r else (w, w / r)
    xx, yy = x + (w - ww) / 2, y + (h - hh) / 2
    s.shapes.add_picture(str(p), Inches(xx), Inches(yy), Inches(ww), Inches(hh))
    return xx, yy, ww, hh


def src(s, t):
    text(s, 0.6, 6.55, 12.1, 0.35, [{"t": t, "s": 10, "c": GREY, "i": True}])


# =========================================================== 1 Title
s = prs.slides.add_slide(BLANK)
text(s, 0.8, 0.7, 11.7, 0.4, [{"t": "B.Tech Project (BTP-1)  |  End-Semester Presentation", "s": 14, "c": GREY}])
text(s, 0.8, 1.5, 11.7, 1.9, [{"t": "Feasibility-Graded Model Predictive Control for Comfort-Protected Cooling "
                                    "Demand Response in Temperate and Hot Climates", "s": 32, "b": True,
                               "c": BLACK}], line=1.05)
hline(s, 0.8, 3.75, 11.7, lw=1.0, color=BLACK)
text(s, 0.8, 4.0, 6.0, 1.6, [{"t": "Presented by", "s": 12, "c": GREY},
                             {"t": "Diva Bhattacharya", "s": 16},
                             {"t": "Suman Sharma", "s": 16},
                             {"t": "Pulkit", "s": 16}], space=2)
text(s, 7.0, 4.0, 5.5, 1.2, [{"t": "Supervisor", "s": 12, "c": GREY},
                             {"t": "V. S. K. V. Harish", "s": 16}], space=2)
text(s, 0.8, 6.2, 11.7, 0.6, [{"t": "Department of Electrical Engineering, Netaji Subhas University of Technology, "
                                    "New Delhi  |  December 2026", "s": 12, "c": GREY}])

# =========================================================== 2 Outline
s = slide("Outline")
items = ["Background and literature survey", "Research gaps", "Problem statement", "Objectives",
         "Methodology", "Test set-up and controllers compared", "Model validation and control-system "
         "analysis", "Results: power, energy, comfort, trade-off, statistics",
         "Limitations, conclusions and future work", "References"]
for k, t_ in enumerate(items):
    col, row = k // 5, k % 5
    text(s, 0.8 + col * 6.2, 1.6 + row * 0.95, 0.6, 0.5, [{"t": f"{k + 1:02d}", "s": 20, "b": True, "c": ACC}])
    text(s, 1.55 + col * 6.2, 1.66 + row * 0.95, 5.2, 0.8, [{"t": t_, "s": 17}])

# =========================================================== 3 Background
s = slide("Background: cooling demand response and occupant comfort", "Background")
text(s, 0.6, 1.5, 7.2, 5.0, [
    {"bullet": True, "t": "Space cooling is the fastest-growing end use of electricity in buildings, and in hot "
                          "countries such as India it drives the summer peak demand [1]."},
    {"bullet": True, "t": "Commercial HVAC can provide demand response (DR): the building eases cooling for a few "
                          "hours and its thermal mass limits the rise in room temperature [2, 3]."},
    {"bullet": True, "t": "For the grid, the reduction must be firm and must not return as a rebound after the "
                          "event [3, 4]. For occupants, the room must stay comfortable while they are present."},
    {"bullet": True, "t": "Model predictive control (MPC) can plan such reductions, but its predictions of "
                          "temperature and occupancy are uncertain. Comfort is therefore protected with a safety "
                          "margin on the prediction [5, 6]."},
    {"bullet": True, "t": "This project studies how that margin should be applied when comfort is measured over a "
                          "whole occupied stay."}], size=16, line=1.12, space=12)
box(s, 8.3, 1.55, 4.43, 4.8, fill=LIGHT, line=None)
text(s, 8.6, 1.75, 3.9, 0.4, [{"t": "Terms used in this presentation", "s": 14, "b": True}])
text(s, 8.6, 2.25, 3.9, 4.0, [
    {"runs": [("DR event: ", {"b": True}), ("weekdays 14:00–18:00", {})]},
    {"runs": [("Stay (episode): ", {"b": True}), ("occupancy of one zone; ends after 10 min vacant", {})]},
    {"runs": [("Exposure X: ", {"b": True}), ("degree-hours outside 22–25 °C during a stay (K h)", {})]},
    {"runs": [("Budget B: ", {"b": True}), ("0.25 K h per stay", {})]},
    {"runs": [("Native: ", {"b": True}), ("the building's own schedule, 23.9 °C from 06:00 to 20:00", {})]},
    {"runs": [("L0 / L1: ", {"b": True}), ("setpoint control / occupancy-based outdoor-air control", {})]}],
    size=13, line=1.1, space=9)

# =========================================================== 4-7 Literature survey
WS = ["Oldewurtel et al., 2012 [5]", "Majumdar et al., 2014 [7]", "Kong et al., 2022 [8]", "Lei et al., 2022 [9]",
      "Meimand & Jazizadeh, 2024 [10]", "Liu et al., 2024 [11]", "Kini et al., 2025 [12]",
      "Zanetti et al., 2025 [13]", "Zhang et al., 2025 [14]", "This work"]
V = "†"   # not stated in the abstract; to be completed from the full text
A_HDR = ["Work source", "Building / zones", "Occupancy sensing", "Occupancy forecast",
         "Control algorithm", "Optimization / solution method"]
A = [
    [WS[0], "Swiss office building variants (simulation)", "N/A (schedules)", "N/A", "Stochastic MPC with weather forecasts", "Chance-constrained MPC, bilinear model"],
    [WS[1], "Synthetic benchmark buildings", "Occupancy traces", "Probabilistic occupancy prediction", "MPC with discomfort history", "Budget-constrained MPC " + V],
    [WS[2], "Commercial building, side-by-side rooms", "Three sensing technologies", V, "Occupancy-based setpoint and schedule control", "Rule-based " + V],
    [WS[3], "Office space, Singapore (5-dim. control)", "Presence detection", "N/A", "Deep RL (Branching Dueling Q-network)", "Pre-training in Modelica, online learning"],
    [WS[4], V, V, V, "Occupant-centric DR with personalized comfort models", V],
    [WS[5], "Multi-zone building " + V, V, V, "Multi-agent deep RL", V],
    [WS[6], "Test home (electric furnace, heat pump)", V, "N/A", "Adaptive duty-cycle setpoint control", "Demand limiting / shifting rules"],
    [WS[7], "Commercial building, field demonstration", V, V, "MPC for HVAC demand flexibility", V],
    [WS[8], "Spaces with intermittent occupancy " + V, "Occupancy counts " + V, "Stochastic occupancy-number prediction", "Stochastic occupancy-integrated MPC", "SDE-based grey-box models, multi-objective MPC"],
    [WS[9], "EnergyPlus 5-zone office, 463.6 m²", "Measured room presence (binary)", "Neural ensemble, 3 h ahead", "Feasibility-graded MPC (FGRC)", "Enumerated 126 candidates, graded comfort tests"]]
B_HDR = ["Work source", "Problem formulation", "Simulation period", "Software", "Comfort index",
         "Energy index", "Experimental validation"]
B = [
    [WS[0], "Energy use s.t. probabilistic comfort constraints", "Annual " + V, V, "Room-temperature band (chance constraint)", "Primary energy " + V, "No (simulation)"],
    [WS[1], "Energy s.t. expected-discomfort budget", V, V, "Discomfort history (budget)", "HVAC energy " + V, "No (simulation)"],
    [WS[2], "Measured comparison, no optimization", V, "N/A (field)", "Thermal comfort and air quality", "HVAC energy", "Yes (side-by-side)"],
    [WS[3], "Reward: energy and comfort", "Online deployment period " + V, "Modelica", "Personal comfort votes, thermal acceptability", "Cooling energy (−14 %)", "Yes (real office)"],
    [WS[4], V, V, V, "Personalized comfort models", V, V],
    [WS[5], "Multi-agent reward: energy and comfort", V, V, V, "HVAC energy", V],
    [WS[6], "Demand limit / time-of-use response", "Winters 2021 and 2022", "N/A (field)", "Indoor temperature", "Peak demand (−18.5 to −23.3 %)", "Yes (test home)"],
    [WS[7], "Cost-optimal MPC with flexibility", V, V, V, "Energy cost, demand", "Yes (field)"],
    [WS[8], "Energy, thermal comfort and IAQ", V, V, "Thermal comfort and IAQ", "HVAC energy " + V, V],
    [WS[9], "min E[cost] + λ E[ΔX] s.t. graded tests on X ≤ B", "54 event days × 4 configurations", "EnergyPlus 26.2.0", "Exposure X (K h) per stay", "HVAC kWh, event kW, peak, rebound", "No (simulation)"]]


def lit(rows, hdr, widths, part, total, title_part):
    s = slide(f"Literature survey ({part}/{total}): {title_part}", "Literature survey")
    table(s, [hdr] + rows, 0.6, 1.45, 12.13, widths, size=10.5, rowh=0.5, align_right_from=99,
          bold_rows=tuple(i + 1 for i, r in enumerate(rows) if r[0] == "This work"))
    src(s, "N/A: not applicable in that study.  †: not stated in the abstract; to be completed from the full text.  "
           "Review papers are excluded.")


lit(A[:5], A_HDR, [2.0, 2.2, 1.8, 1.8, 2.4, 2.3], 1, 4, "set-up and control method")
lit(A[5:], A_HDR, [2.0, 2.2, 1.8, 1.8, 2.4, 2.3], 2, 4, "set-up and control method")
lit(B[:5], B_HDR, [1.9, 2.2, 1.5, 1.2, 1.9, 1.7, 1.5], 3, 4, "formulation and evaluation")
lit(B[5:], B_HDR, [1.9, 2.2, 1.5, 1.2, 1.9, 1.7, 1.5], 4, 4, "formulation and evaluation")

# =========================================================== 8 Synthesis matrix
s = slide("Literature synthesis: which aspects each study covers", "Literature survey")
F = ["Occupancy\nforecast", "Comfort budget\nover time", "DR / peak\nevent", "Handles infeasible\ncomfort test",
     "Ventilation\nlayer", "Hot\nclimate", "Grid metrics\n(firm, rebound)", "Field\nvalidation"]
Y, N, U = "✓", "–", "?"
M = [[N, N, N, N, N, N, N, N], [Y, Y, N, U, N, N, N, N], [U, N, N, N, U, N, N, Y], [N, N, N, N, N, Y, N, Y],
     [U, N, Y, U, U, U, U, U], [U, N, U, U, U, U, U, U], [N, N, Y, N, N, N, U, Y], [U, N, Y, U, U, U, U, Y],
     [Y, N, N, N, U, U, N, U], [Y, Y, Y, Y, Y, Y, Y, N]]
rows = [["Work source"] + F] + [[WS[i].split(" [")[0]] + M[i] for i in range(len(M))]
gf = table(s, rows, 0.6, 1.4, 12.13, [2.2] + [1.2] * 8, size=11, rowh=0.44, bold_rows=(10,), align_right_from=99)
for i in range(1, len(rows)):
    for j in range(1, 9):
        gf.table.cell(i, j).text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
for j in range(1, 9):
    gf.table.cell(0, j).text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    for r in gf.table.cell(0, j).text_frame.paragraphs[0].runs:
        r.font.size = Pt(10)
src(s, "✓ covered   – not covered   ? not determinable from the abstract.  Hot climate: Lei et al. (Singapore).  "
       "No prior study combines a comfort budget with explicit handling of an infeasible comfort test in DR.")

# =========================================================== 9 Research gaps
s = slide("Research gaps addressed in this work", "Research gaps")
gaps = [
    ("G1", "Robust comfort tests on a budget accumulated over a stay can become infeasible.",
     "Discomfort budgets exist [7], and robust or chance-constrained MPC adds margins to per-step constraints "
     "[5, 15]. How a fixed margin behaves when it is applied to an accumulated budget over a multi-hour horizon "
     "has not been examined."),
    ("G2", "No remedy keeps the optimizer in control when no command passes the comfort test.",
     "MPC theory offers exact penalties and prioritized constraint relaxation [16, 17]. These have not been "
     "evaluated for occupant comfort budgets under occupancy-scenario uncertainty in building DR."),
    ("G3", "The savings from ventilation control and from predictive setpoint control are not separated.",
     "Demand-controlled ventilation [18] and predictive DR [5, 13] are studied apart, and savings are quoted over "
     "different periods (day, occupied hours, event), so their combined effect is unknown."),
    ("G4", "Grid-facing reliability of comfort-protected predictive DR in a hot climate is not quantified.",
     "Flexibility indicators for buildings have been proposed [3, 4], but firm reduction, delivery on every "
     "event day and rebound are rarely reported for comfort-protected MPC, and rarely for hot climates.")]
for k, (g, h, d) in enumerate(gaps):
    y = 1.45 + k * 1.33
    text(s, 0.6, y, 0.8, 0.5, [{"t": g, "s": 20, "b": True, "c": ACC}])
    text(s, 1.5, y, 11.2, 0.45, [{"t": h, "s": 15.5, "b": True}])
    text(s, 1.5, y + 0.42, 11.2, 0.85, [{"t": d, "s": 13, "c": INK}], line=1.08)

# =========================================================== 10 Problem statement
s = slide("Problem statement", "Problem statement")
text(s, 0.6, 1.4, 12.1, 0.7, [{"t": "Every 15 minutes, choose the cooling setpoints of five zones so that the "
     "expected cost of HVAC electricity is minimized, with event hours weighted, while each occupant's discomfort "
     "over a stay stays within a budget despite uncertain predictions.", "s": 15}], line=1.1)
rows = [["Element", "Definition"],
        ["System", "EnergyPlus five-zone VAV office (463.6 m²); supervisory loop around the building's own controls"],
        ["Decision variable", "Candidate a ∈ A (126 = 42 setpoint-offset vectors × 15/30/60 min); "
                              "uₖ = sat[23.3, 29.4 °C](uₖᵃ) for each zone"],
        ["Objective", "J(a) = (1/S) Σₛ Σₕ c̃ₖ₊ₕ êₕ,ₛ(a)  +  λ (1/S) Σₛ Σₕ Σᵢ ΔXᵢ,ₕ,ₛ(a),   "
                      "c̃ₖ = cₖ + 0.15 w Iₖᵉᵛ,  λ = 1"],
        ["Comfort constraint", "Predicted exposure of each stay, plus a margin κ for prediction error, ≤ B = 0.25 K h"],
        ["Other constraints", "Setpoint bounds 23.3–29.4 °C; horizon H = 36 steps (3 h); S = 37 occupancy scenarios"],
        ["Difficulty", "With a fixed margin (κ = 1) the constraint set is often empty, and a fallback rule "
                       "replaces the optimizer"]]
table(s, rows, 0.6, 2.35, 12.13, [2.2, 9.9], size=13, rowh=0.55, align_right_from=99)
src(s, "êₕ,ₛ: predicted HVAC energy; ΔX: added exposure; w ∈ {2, 6}: event weight; Iᵉᵛ: 1 during 14:00–18:00.")

# =========================================================== 11 Objectives
s = slide("Objectives", "Objectives")
obj = ["To show whether, and how often, fixed safety margins on stay-level comfort leave a predictive DR "
       "controller with no admissible command (G1).",
       "To design a supervisory controller with graded comfort tests that always optimizes within the strictest "
       "test that can be met, and to compare it with exact-penalty and fixed-margin alternatives (G2).",
       "To quantify, separately, the electricity saved by occupancy-based ventilation and by predictive setpoint "
       "control, over four accounting periods (G3).",
       "To evaluate the controllers in a temperate (Melbourne) and a hot (New Delhi) climate, and to report the "
       "result as grid flexibility: mean and firm reduction, delivery on event days, peak and rebound (G4).",
       "To validate the occupancy forecaster and the thermal model before using them in control."]
for k, o in enumerate(obj):
    y = 1.5 + k * 1.03
    box(s, 0.6, y, 0.55, 0.55, fill=ACC, line=None)
    text(s, 0.6, y, 0.55, 0.55, [{"t": str(k + 1), "s": 16, "b": True, "c": WHITE, "align": PP_ALIGN.CENTER}],
         anchor=MSO_ANCHOR.MIDDLE)
    text(s, 1.4, y + 0.02, 11.3, 0.95, [{"t": o, "s": 15}], line=1.1)

# =========================================================== 12 Methodology flowchart
s = slide("Methodology", "Methodology")
steps = [("1", "Occupancy data", "Measured room presence (ASHRAE Global OB Database, Study 07), 5 rooms, "
                                 "5-min bins"),
         ("2", "Forecaster training", "Neural ensemble, 24 past → 36 future bins, 3 seeds, calibrated"),
         ("3", "Commissioning run", "Two weeks of native operation in EnergyPlus for each configuration"),
         ("4", "Thermal model identification", "5 ridge models (56 inputs); hold-out RMSE gate 0.35 K"),
         ("5", "Error envelope", "95th-percentile prediction-error bounds from 32 calibration windows"),
         ("6", "Candidate generation", "126 setpoint candidates simulated over 3 h in 37 scenarios"),
         ("7", "Graded comfort tests", "Tiers 0–3; optimize within the strictest non-empty tier"),
         ("8", "Experiment design", "9 controllers × 4 configurations × 6 replays (216) + 48 Melbourne variant and ablation runs = 264"),
         ("9", "Metrics and statistics", "Energy (4 periods), exposure, flexibility; bootstrap CI, Wilcoxon, "
                                         "sign test")]
bw, bh = 3.75, 1.3
for k, (n, h, d) in enumerate(steps):
    r, c = k // 3, k % 3
    if r == 1:
        c = 2 - c        # snake layout
    x, y = 0.6 + c * 4.19, 1.45 + r * 1.75
    box(s, x, y, bw, bh, line=ACC, lw=1.25, fill=LIGHT if k in (6,) else None)
    text(s, x + 0.15, y + 0.1, 0.5, 0.4, [{"t": n, "s": 16, "b": True, "c": ACC}])
    text(s, x + 0.6, y + 0.12, bw - 0.75, 0.4, [{"t": h, "s": 14, "b": True}])
    text(s, x + 0.15, y + 0.52, bw - 0.3, 0.75, [{"t": d, "s": 11.5, "c": INK}], line=1.05)
    if k < 8:
        if k in (2, 5):
            arrow(s, x + bw / 2, y + bh, x + bw / 2, y + 1.75)
        elif r == 1:
            arrow(s, x, y + bh / 2, x - 0.44, y + bh / 2)
        else:
            arrow(s, x + bw, y + bh / 2, x + 4.19, y + bh / 2)
src(s, "Steps 1–5 are done once for each configuration before any test period is simulated. "
       "No setting was tuned on the test periods.")

# =========================================================== 13 Test setup
s = slide("Test set-up and its justification", "Methodology")
rows = [["Item", "Choice", "Justification / limitation"],
        ["Simulator", "EnergyPlus 26.2.0 (build 4bd7a1f26f), 5-min step", "Version recorded in every run's output"],
        ["Building", "Five-zone VAV office, air-cooled chiller", "Example file distributed with EnergyPlus; reproducible"],
        ["Climates", "Melbourne (IWEC) and New Delhi (TMYx 2007–2021)", "Melbourne matches the occupancy data; New "
                                                                       "Delhi added for an Indian hot-climate case"],
        ["Delhi windows", "4–25 May and 3–21 June", "Hottest pre-monsoon weeks; same weekdays as the data"],
        ["Occupancy", "Classroom presence, binary, 5 rooms", "Limitation: head counts 11/5/11/5/20 are assumed "
                                                            "design populations"],
        ["Evaluation", "6 replays (3 × 8 and 3 × 10 event days)", "54 event days, 489 occupied stays per "
                                                                     "configuration"],
        ["DR event", "Weekdays 14:00–18:00", "Typical afternoon peak window"]]
table(s, rows, 0.6, 1.45, 12.13, [1.6, 4.2, 5.9], size=12.5, rowh=0.6, align_right_from=99)

# =========================================================== 14 Controllers
s = slide("Controllers compared", "Methodology")
rows = [["Controller", "Comfort handling", "If no command passes"],
        ["Native", "Fixed 23.9 °C schedule (reference)", "–"],
        ["Reactive", "23.9 °C if the zone was occupied, otherwise 29.4 °C", "–"],
        ["Scenario MPC", "Soft: exposure penalty in the objective", "Not needed"],
        ["Episode budget", "Hard test, no margin", "Native setpoint"],
        ["Soft recovery", "Soft penalty; predicts the thermostat's recovery", "Not needed"],
        ["Fixed-margin MPC", "Hard test with full margin and stress paths", "Minimum-risk fallback rule"],
        ["Exact penalty (ρ = 100)", "Budget overrun penalized in J", "Not needed (soft)"],
        ["FGRC (proposed), w = 2, 6", "Graded tests: full, half, no margin, then soft", "Next tier; optimizer "
                                                                                      "stays in control"]]
table(s, rows, 0.6, 1.45, 12.13, [2.6, 5.4, 3.7], size=13, rowh=0.52, align_right_from=99, bold_rows=(8,))
src(s, "Neighbouring controllers differ in one design element, so each difference can be attributed. "
       "All predictive controllers share the candidates, scenarios, thermal model and horizon.")

# =========================================================== 15 Forecaster validation
s = slide("Validation 1: occupancy forecaster accuracy", "Validation")
img(s, NEW, "p3_forecaster.png", 0.6, 1.35, 12.13, 4.3)
text(s, 0.6, 5.75, 12.1, 0.8, [
    "The neural ensemble has the lowest Brier score at every horizon. F1 falls from 0.94 at 15 min to 0.80 at "
    "3 h; the mean absolute error of the presence probability rises from 0.02 to 0.07."], size=14, line=1.1)

# =========================================================== 16 Thermal validation
s = slide("Validation 2: thermal predictor against EnergyPlus", "Validation")
img(s, NEW, "p4_thermal_fit.png", 0.6, 1.35, 12.13, 4.2)
text(s, 0.6, 5.65, 12.1, 0.9, [
    "Every configuration passed both thresholds, which were fixed before model selection: one-step RMSE "
    "0.045–0.094 K (gate 0.35 K) and 3-hour p95 worst-zone error 1.21–1.38 K (gate 1.5 K). Adding ventilation "
    "control changes the power drawn but not the temperature response, so the L0 and L0+L1 errors coincide."],
    size=13.5, line=1.1)

# =========================================================== Control-system analysis
import json as _json
TF = _json.load(open(NEW / "tf_r3.json"))
CTL = "Control-system analysis"

s = slide("Controller block diagram: FGRC in closed loop", CTL)
img(s, FIG, "fgrc_01_closed_loop.png", 0.6, 1.3, 12.13, 4.6)
text(s, 0.6, 6.0, 12.1, 0.55, [
    "The supervisor (Ts = 900 s) sends five zone setpoints through a zero-order hold and a 23.3–29.4 °C saturation "
    "to the EnergyPlus plant (Ts = 300 s). Measured temperature and occupancy update the exposure integrator, "
    "which closes the loop."], size=12.5, line=1.08)

s = slide("Inside the supervisor: graded comfort tests", CTL)
img(s, FIG, "fgrc_02_supervisor.png", 0.6, 1.3, 12.13, 4.7)
text(s, 0.6, 6.05, 12.1, 0.5, [
    "Gain blocks scale the error bounds by κ = 1, ½, 0; comparators test the predicted risk against B; a priority "
    "selector passes the first non-empty tier to the minimization of J."], size=12.5, line=1.08)

s = slide("Predictor and exposure subsystems", CTL)
img(s, FIG, "fgrc_03_predictor.png", 0.6, 1.3, 6.0, 4.4)
img(s, FIG, "fgrc_04_exposure_recovery.png", 6.73, 1.3, 6.0, 4.4)
text(s, 0.6, 5.85, 12.1, 0.7, [
    "Left: thermal–electrical predictor in linearized form (Eq. 5 of the paper). Right: exposure integrator with "
    "the 22–25 °C dead zone, reset after 10 vacant minutes, and the recovery feedback law used in the rollout."],
    size=12.5, line=1.08)

s = slide("Linearized model and transfer functions", CTL)
text(s, 0.6, 1.35, 5.6, 2.6, [
    {"t": "State-space form (mean predictor, Melbourne L0)", "b": True, "s": 14},
    {"t": "xₖ₊₁ = F xₖ + G uₖ + E wₖ,   yₖ = C xₖ", "s": 14},
    {"t": "x = [Tₖ; Tₖ₋₁; Mₖ] ∈ ℝ¹⁵,  u = zone setpoints ∈ ℝ⁵,", "s": 12.5},
    {"t": "w = [occupancy; outdoor T; solar] ∈ ℝ⁷", "s": 12.5},
    {"t": "Gᵢᵢ(z) = Cᵢ (zI − F)⁻¹ Gᵢ,   Ts = 300 s", "s": 14}], line=1.1, space=4)
rows = [["Property", "Value"], ["States / inputs / outputs", "15 / 5 / 5"],
        ["Spectral radius ρ(F)", "0.991 (stable)"], ["Slowest time constant", "9.5 h"],
        ["Controllability / observability rank", "15 / 15"], ["DC gain, own zone", "0.46–0.94 K/K"]]
table(s, rows, 0.6, 3.75, 5.6, [3.4, 2.2], size=12, rowh=0.42, align_right_from=99)
rows = [["Zone", "Gᵢᵢ(z), 3rd-order balanced truncation", "DC gain", "Fit error"]]
def _poly(c, var="z"):
    n = len(c) - 1; out = ""
    for k, v in enumerate(c):
        pw = n - k
        term = f"{abs(v):.4f}" + ("" if pw == 0 else (var if pw == 1 else var + ("²" if pw == 2 else "³")))
        if k == 0 and abs(v - 1) < 1e-9 and pw > 0:
            term = var + ("²" if pw == 2 else "³" if pw == 3 else "")
        out += ("" if k == 0 and v >= 0 else (" − " if v < 0 else " + ")) + term
    return out.strip()
for c in TF["channels"]:
    rows.append([str(c["zone"]), f"({_poly(c['num'])}) / ({_poly(c['den'])})", f"{c['dc_full']:.2f}",
                 f"{100 * c['hinf_err_grid']:.1f} %"])
table(s, rows, 6.5, 1.4, 6.23, [0.6, 4.2, 0.8, 0.8], size=10.5, rowh=0.62, align_right_from=2)
text(s, 6.5, 5.3, 6.23, 1.2, [
    "Fit error: largest gap between the 15-state and 3rd-order frequency responses, relative to the peak gain. "
    "The model is a local linearization (weekday 14:00–16:00 operating point) of the predictor, valid while the "
    "setpoint terms keep their sign; it is not a model of the EnergyPlus plant itself."], size=11, color=GREY, line=1.05)

s = slide("Pole-zero map of the linearized predictor", CTL)
img(s, FIG, "ctl_pzmap.png", 0.6, 1.3, 5.9, 4.6)
img(s, FIG, "ctl_pzmap_zoom.png", 6.83, 1.3, 5.9, 4.6)
text(s, 0.6, 5.95, 12.1, 0.6, [
    "All 15 poles of the mean model and the five ensemble members lie inside the unit circle (ρ = 0.991). "
    "The poles closest to z = 1 give time constants of about 9–10 h: the rooms respond slowly."], size=12.5,
    line=1.08)

s = slide("Step response: why safety margins compound", CTL)
img(s, FIG, "ctl_step.png", 0.6, 1.3, 12.13, 4.5)
text(s, 0.6, 5.9, 12.1, 0.65, [
    "Response of each zone to a 1 K setpoint step. Zones 1, 4 and 5 respond within about an hour; zones 2 and 3 "
    "respond over many hours. With the slowest poles at τ ≈ 9.5 h, an error made early in the 3-hour forecast is "
    "carried through to its end, which is why a margin added at every step compounds."],
    size=12.5, line=1.08)

s = slide("Frequency response (Bode) of the setpoint channels", CTL)
img(s, FIG, "ctl_bode.png", 0.6, 1.3, 5.0, 5.2)
rows = [["Zone", "DC gain (dB)", "ω_BW (10⁻³ rad/s)", "2π/ω_BW (h)"],
        ["1", "−0.82", "3.01", "0.58"], ["2", "−6.36", "0.10", "17.66"], ["3", "−6.78", "0.11", "16.10"],
        ["4", "−0.56", "4.56", "0.38"], ["5", "−1.12", "2.45", "0.71"]]
table(s, rows, 5.95, 1.45, 6.78, [0.8, 1.6, 2.2, 1.6], size=12.5, rowh=0.48)
text(s, 5.95, 4.55, 6.78, 1.9, [
    "Zones 1, 4 and 5 follow setpoint changes within about half an hour."
    " Zones 2 and 3 have about 6 dB lower gain and bandwidths near 17 h, so setbacks there change "
    "the temperature slowly. Bandwidth: first frequency 3 dB below the DC gain."], size=12.5, line=1.08)

# =========================================================== 17 Power profile
s = slide("Result 1: HVAC power on event days", "Results")
img(s, NEW, "p1_power_profile.png", 0.6, 1.3, 12.13, 4.4)
text(s, 0.6, 5.8, 12.1, 0.8, [
    "In New Delhi, ventilation control lowers power throughout the day. FGRC lowers it further during the event, "
    "with no rebound after 18:00, but pre-cools between 13:00 and 14:00. The fixed-margin controller draws more "
    "than native + ventilation in the first half of the event."],
    size=13.5, line=1.1)

# =========================================================== 18 Energy savings
s = slide("Result 2: electricity saving by controller and accounting period", "Results")
img(s, FIG, "fv01_layers.png", 0.6, 1.3, 6.6, 5.2)
rows = [["New Delhi, L0+L1", "Whole (%)", "Event (%)", "Peak (%)"],
        ["Native + ventilation", "25.6", "26.4", "4.4"],
        ["Fixed-margin MPC", "24.1", "26.3", "−4.2"],
        ["Exact penalty", "24.0", "26.5", "−3.6"],
        ["Scenario MPC", "31.1", "37.7", "3.2"],
        ["Soft recovery", "31.1", "36.7", "3.6"],
        ["FGRC (w = 6)", "29.0", "31.2", "5.6"]]
table(s, rows, 7.5, 1.45, 5.23, [2.3, 1.0, 1.0, 1.0], size=12, rowh=0.45, bold_rows=(6,))
text(s, 7.5, 4.85, 5.23, 1.6, [
    "Savings are relative to native setpoint control. Ventilation alone gives 25.6 %; FGRC raises this to 29.0 %, i.e. 3.4 "
    "percentage points more (3.1 kWh per event day, 95 % CI 2.9–3.3)."], size=12.5, line=1.1)

# =========================================================== 19 Zone temperatures
s = slide("Result 3: all five zones on one event day under FGRC", "Results")
img(s, NEW, "p2_zone_temps.png", 0.6, 1.25, 12.13, 5.25)
src(s, "Setbacks are applied mainly to vacant zones. Occupied zones stay close to the upper comfort limit of 25 °C.")

# =========================================================== 20 Exposure distribution
s = slide("Result 4: distribution of discomfort per stay", "Results")
img(s, FIG, "fc08_tail.png", 0.6, 1.35, 5.4, 4.3)
img(s, FIG, "fv03_breaches.png", 6.2, 1.35, 6.53, 4.3)
text(s, 0.6, 5.8, 12.1, 0.7, [
    "Left: share of stays above each exposure level (Melbourne). Right: stays above 0.10 and 0.25 K h in each "
    "configuration. FGRC had no serious breach in Melbourne with setpoint control, and 14 in New Delhi with "
    "ventilation control, all in May."], size=13, line=1.1)

# =========================================================== 21 Pareto
s = slide("Result 5: energy saving against worst-case discomfort", "Results")
img(s, FIG, "fv02_tradeoff.png", 0.6, 1.4, 12.13, 4.1)
text(s, 0.6, 5.65, 12.1, 0.9, [
    "Each point is one replay. In New Delhi the savings-first MPCs saved 30–31 % with 31–59 serious "
    "breaches, compared with 29.0 % and 14 for FGRC. Exact penalty had fewer breaches (4) but saved less than "
    "ventilation control alone (24.0 %). No controller is best on both axes."], size=13.5, line=1.1)

# =========================================================== 22 Statistics
s = slide("Result 6: paired comparison on event days", "Results")
img(s, FIG, "fv05_paired.png", 0.6, 1.35, 6.8, 4.9)
rows = [["FGRC vs (New Delhi, L0+L1)", "kWh/day", "95 % CI", "Replays"],
        ["Native + ventilation", "+3.1", "[2.9, 3.3]", "6/6"],
        ["Fixed-margin MPC", "+4.4", "[4.2, 4.7]", "6/6"],
        ["Exact penalty", "+4.6", "[4.3, 4.8]", "6/6"],
        ["Scenario MPC", "−1.9", "[−2.2, −1.6]", "0/6"],
        ["Soft recovery", "−2.0", "[−2.3, −1.7]", "0/6"]]
table(s, rows, 7.7, 1.45, 5.03, [2.4, 0.9, 1.2, 0.8], size=12, rowh=0.45)
text(s, 7.7, 4.4, 5.03, 2.1, [
    "Positive: FGRC saves more. FGRC beats both margin-based controllers on every replay (sign test p = 0.031). "
    "It saves less than the savings-first controllers, which is the price of its comfort protection."],
     size=12.5, line=1.1)

# =========================================================== 23 Flexibility
s = slide("Result 7: flexibility delivered to the grid", "Results")
img(s, FIG, "fv08_flex.png", 0.6, 1.35, 12.13, 3.9)
text(s, 0.6, 5.4, 12.1, 1.1, [
    "FGRC with ventilation control in New Delhi: mean event reduction 2.3 kW (5.0 W/m²), firm reduction (P10) "
    "1.3 kW, a reduction on 100 % of event days, no rebound. With setpoint control alone, the margin-based "
    "controllers delivered any reduction on only 37–80 % of event days."], size=13.5, line=1.1)

# =========================================================== 24 Limitations / failure
s = slide("Limitations and a failure under extreme heat", "Discussion")
img(s, FIG, "fv07_heatfail.png", 0.6, 1.35, 6.0, 5.1)
text(s, 6.9, 1.45, 5.83, 5.1, [
    {"t": "Heat failure (18 May, New Delhi)", "b": True, "s": 14},
    {"t": "At 34 °C outside, the half-margin test accepted a 15-min setback. The model, calibrated in April, "
          "under-predicted the warming: the room rose 2.2 K and the stay reached 0.30 K h.", "s": 12.5},
    {"t": "Other limitations", "b": True, "s": 14},
    {"bullet": True, "t": "Simulation only; one building model; typical-year weather.", "s": 12.5},
    {"bullet": True, "t": "Australian classroom presence replayed in Indian weather; binary presence, assumed "
                          "head counts.", "s": 12.5},
    {"bullet": True, "t": "Ventilation layer changes outdoor air only; minimum VAV flow could not be changed "
                          "during a run.", "s": 12.5},
    {"bullet": True, "t": "Indoor air quality not evaluated beyond the per-person outdoor-air rate.", "s": 12.5}],
     line=1.1, space=6)

# =========================================================== 25 Conclusions
s = slide("Conclusions and future work", "Conclusions")
text(s, 0.6, 1.4, 7.4, 5.2, [
    {"t": "Conclusions", "b": True, "s": 16, "c": ACC},
    {"bullet": True, "t": "Fixed margins on stay-level comfort left the controller without a command at "
                          "54.5–85.7 % of decisions; the fallback saved little and caused more breaches."},
    {"bullet": True, "t": "Graded tests kept the optimizer in control. FGRC saved 1.0–5.2 kWh per event day "
                          "more than both margin-based controllers in every configuration (p < 0.001)."},
    {"bullet": True, "t": "In New Delhi, ventilation control saved 25.6 % and FGRC raised this to 29.0 % "
                          "(31.2 % in events), with a reduction on every event day."},
    {"bullet": True, "t": "In New Delhi, the savings-first MPCs saved 1–2 points more but caused 2–4 times as many "
                          "serious breaches; comfort protection has a measurable energy cost."}], size=14, line=1.1, space=8)
box(s, 8.4, 1.45, 4.33, 5.0, fill=LIGHT, line=None)
text(s, 8.65, 1.6, 3.9, 4.8, [
    {"t": "Future work (BTP-2)", "b": True, "s": 16, "c": ACC},
    {"bullet": True, "t": "Recalibrate the thermal model across the hottest weather."},
    {"bullet": True, "t": "Base the graded tests on calibrated (conformal) prediction intervals."},
    {"bullet": True, "t": "Use measured occupant counts and Indian occupancy timetables."},
    {"bullet": True, "t": "Shadow-mode trial in an instrumented NSUT room."}], size=13.5, line=1.1, space=8)

# =========================================================== 26 References
s = slide("References (1/2)", "References")
refs = [
    "[1] International Energy Agency, The Future of Cooling: Opportunities for Energy-Efficient Air Conditioning, IEA, Paris, 2018.",
    "[2] N. Motegi, M. A. Piette, D. S. Watson, S. Kiliccote, P. Xu, Introduction to commercial building control strategies and techniques for demand response, LBNL Report LBNL-59975, 2007.",
    "[3] R. G. Junker et al., Characterizing the energy flexibility of buildings and districts, Applied Energy 225 (2018) 175–182.",
    "[4] G. Reynders et al., Energy flexible buildings: An evaluation of definitions and quantification methodologies, Energy and Buildings 166 (2018) 372–390.",
    "[5] F. Oldewurtel et al., Use of model predictive control and weather forecasts for energy efficient building climate control, Energy and Buildings 45 (2012) 15–27.",
    "[6] D. Q. Mayne, M. M. Seron, S. V. Raković, Robust model predictive control of constrained linear systems with bounded disturbances, Automatica 41 (2005) 219–224.",
    "[7] A. Majumdar et al., Energy-comfort optimization using discomfort history and probabilistic occupancy prediction, International Green Computing Conference (2014) 1–10.",
    "[8] M. Kong, B. Dong, R. Zhang, Z. O'Neill, HVAC energy savings, thermal comfort and air quality for occupant-centric control through a side-by-side experimental study, Applied Energy 306 (2022) 117987.",
    "[9] Y. Lei et al., A practical deep reinforcement learning framework for multivariate occupant-centric control in buildings, Applied Energy 324 (2022) 119742.",
    "[10] M. Meimand, F. Jazizadeh, A personal touch to demand response: An occupant-centric control strategy for HVAC systems using personalized comfort models, Energy and Buildings 303 (2024) 113769.",
    "[11] X. Liu, Y. Wu, H. Wu, Enhancing HVAC energy management through multi-zone occupant-centric approach: A multi-agent deep reinforcement learning solution, Energy and Buildings 303 (2024) 113770.",
    "[12] R. L. Kini, A. Vlachokostas, M. R. Brambley, A. Rogers, Occupant-centric demand response for thermostatically-controlled home loads, IEEE Trans. Smart Grid 16 (2025) 2234–2245.",
    "[13] E. Zanetti et al., Commercial building HVAC demand flexibility with model predictive control: Field demonstration and literature insights, Energy and Buildings 345 (2025) 116097.",
    "[14] H. Zhang et al., Stochastic occupancy-integrated MPC for multi-objective optimal built environment control, Building Simulation 18 (2025) 1963–1999.",
    "[15] A. Mesbah, Stochastic model predictive control: An overview and perspectives for future research, IEEE Control Systems Magazine 36 (2016) 30–44.",
    "[16] E. C. Kerrigan, J. M. Maciejowski, Soft constraints and exact penalty functions in model predictive control, UKACC Control Conference, 2000.",
    "[17] J. Vada, O. Slupphaug, T. A. Johansen, Optimal prioritized infeasibility handling in model predictive control: parametric preemptive multiobjective linear programming approach, J. Optimization Theory and Applications 109 (2001) 385–413.",
    "[18] N. Nassif, A robust CO₂-based demand-controlled ventilation control strategy for multi-zone HVAC systems, Energy and Buildings 45 (2012) 72–81."]
text(s, 0.6, 1.4, 12.13, 5.3, [{"t": r, "s": 12} for r in refs[:9]], line=1.0, space=6)
s = slide("References (2/2)", "References")
text(s, 0.6, 1.4, 12.13, 5.3, [{"t": r, "s": 12} for r in refs[9:]], line=1.0, space=6)

out = HERE / "BTP1_EndSem_FGRC.pptx"
prs.save(out)
print("saved", out, len(prs.slides))
