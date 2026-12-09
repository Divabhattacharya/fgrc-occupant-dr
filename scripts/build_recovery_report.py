"""Professional research report, populated only after the raw-trace audit."""
from pathlib import Path
import csv
import json
from xml.sax.saxutils import escape
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,Image,PageBreak
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from PIL import Image as PILImage

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'outputs/Controller_Recovery_20261130'
DATA=OUT/'comparison'
records=list(csv.DictReader((DATA/'controller_comparison.csv').open()))
byid={r['case']:r for r in records}
audit=json.loads((DATA/'verification.json').read_text())
assert audit['status']=='completed' and audit['cases']==13 and not audit['failed']
def num(r,k,d=2):return f'{float(r[k]):.{d}f}'
styles={
 'title':ParagraphStyle('title',fontName='Times-Bold',fontSize=21,leading=24,spaceAfter=10,textColor=colors.HexColor('#183f47')),
 'sub':ParagraphStyle('sub',fontName='Helvetica',fontSize=9,leading=12,spaceAfter=12,textColor=colors.HexColor('#52646a')),
 'h':ParagraphStyle('h',fontName='Times-Bold',fontSize=13,leading=16,spaceBefore=7,spaceAfter=8),
 'p':ParagraphStyle('p',fontName='Times-Roman',fontSize=10.3,leading=13.5,spaceAfter=8),
 'small':ParagraphStyle('small',fontName='Times-Roman',fontSize=9,leading=11.5,spaceAfter=7),
 'cell':ParagraphStyle('cell',fontName='Helvetica',fontSize=8,leading=10),
 'th':ParagraphStyle('th',fontName='Helvetica-Bold',fontSize=8,leading=10,textColor=colors.white),
}
story=[]
def p(text,style='p'):story.append(Paragraph(text,styles[style]))
def page(title):story.append(PageBreak());p(title,'h')
def fig(name,width=490):
    path=DATA/name
    with PILImage.open(path) as im:w,h=im.size
    story.append(Image(str(path),width=width,height=width*h/w))
def table(headers,rows,widths):
    cells=[[Paragraph(escape(str(x)),styles['th']) for x in headers]]+[[Paragraph(escape(str(x)),styles['cell']) for x in row] for row in rows]
    t=Table(cells,colWidths=widths,hAlign='LEFT',repeatRows=1)
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#244c55')),
        ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f0f4f4')]),
        ('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),
        ('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
    story.extend([t,Spacer(1,8)])

labels={'native':'Native','reactive':'Reactive','predictive_scenario':'Scenario MPC',
        'visit_budget':'Episode budget','recovery_predictive':'Recovery + penalty',
        'recovery_budget':'Recovery + error envelope','recovery_nomargin':'Recovery without envelope'}
ref=byid['predictive_scenario_b1_w2'];new=byid['recovery_budget_b0.25_w2'];nom=byid['recovery_nomargin_b0.25_w2']
new_event=('reduced' if float(new['event_saving_kwh'])>=0 else 'increased')+f' event consumption by {abs(float(new["event_saving_kwh"])):.2f} kWh'
passing=[r for r in records if r['policy']=='recovery_budget' and r['passes_predeclared_primary_comparison']=='True']
p('Recovery-aware cooling control<br/>under uncertain occupancy','title')
p('Paired development experiment | Recorded-presence replay | 30 November 2026','sub')
p(f'Thirteen configurations were evaluated on a later development period in the same five-zone EnergyPlus plant. The reference scenario controller saved {num(ref,"saving_pct")}% of full-period HVAC electricity and reduced event consumption by {num(ref,"event_saving_kwh")} kWh, with {int(float(ref["visit_breaches_0.25"]))} of {int(float(ref["visits"]))} occupied-room episodes above 0.25 Kh. The recovery controller with a 0.25 Kh error-envelope screen and service weight 2 saved {num(new,"saving_pct")}% and {new_event}, with {int(float(new["visit_breaches_0.25"]))} breaches.')
if not passing:
    p('No error-envelope recovery configuration passed the predeclared joint improvement criterion against the reference. This branch does not establish an improved controller. Its feasibility, energy and exposure outcomes are retained below; the shared-recovery penalty variant is assessed separately.')
else:
    p(f'{len(passing)} error-envelope recovery configuration(s) passed the predeclared reference comparison. This is a development result; the full original-controller frontier and independent environments must still be considered. It is not evidence of state-of-the-art performance.')
tab=[]
for r in records:
    label=labels[r['policy']]
    if r['policy'] not in ['native','reactive']:label+=f' | {float(r["budget_or_penalty"]):g}, {float(r["service_weight"]):g}'
    tab.append([label,num(r,'saving_pct'),num(r,'event_saving_kwh'),num(r,'max_visit_exposure_Kh',3),int(float(r['visit_breaches_0.25']))])
table(['Controller | B or penalty, weight','Electricity saving (%)','Event reduction (kWh)','Worst episode (Kh)','Breaches >0.25 Kh'],tab,[200,70,78,70,72])
p('All 13 cases are shown. Budget B is in Kh for budget controllers; penalty weights are objective coefficients. The breach column uses the same 0.25 Kh reporting threshold for every row, including the 0.10 and 0.50 Kh configurations. Event reduction covers eight weekday 14:00-18:00 windows. Full-period energy includes all intervention hours and two subsequent native-control recovery days.','small')

page('1. Delivered service, exposure and intervention')
fig('service_exposure_tradeoff.png')
p('Figure 1. Every configuration, with no interpolation between settings. A low-exposure point is useful only if it also delivers service without an unacceptable full-period energy cost. The dashed line denotes the experimental 0.25 Kh episode threshold.','small')
fig('feasibility_and_intervention.png')
p(f'Figure 2. The error-envelope controller at B = 0.25 Kh and weight 2 reported no feasible candidate on {100*float(new["fallback_fraction"]):.1f}% of eligible decisions. Infeasibility does not mean no action: it then selects a minimum-predicted-exposure recovery action. Occupied setback duration records actual interventions, rather than inferred effectiveness from a zero-breach count.','small')

page('2. A complete occupied event day')
fig('occupied_day_trace.png',475)
p('Figure 3. The earliest intervention weekday with at least 60 occupied event minutes in the lowest-numbered qualifying room. The day is selected by presence, not by outcome. Green shading marks recorded presence; amber marks the event. The grey band is the experimental 22-25 C range. The cumulative-energy panel includes pre-event and recovery energy.','small')
table(['Metric','Scenario MPC, weight 2','Recovery envelope, B=0.25, weight 2'],[
    ('Event peak, five-minute kW',num(ref,'event_peak_5min_kw'),num(new,'event_peak_5min_kw')),
    ('Two-hour rebound peak, kW',num(ref,'two_hour_rebound_peak_5min_kw'),num(new,'two_hour_rebound_peak_5min_kw')),
    ('Gas saving, kWh',num(ref,'gas_saving_kwh'),num(new,'gas_saving_kwh')),
    ('Illustrative TOU cost saving',num(ref,'cost_saving_units'),num(new,'cost_saving_units')),
    ('Occupied mean PPD, assumed inputs (%)',num(ref,'occupied_mean_ppd_assumed_inputs'),num(new,'occupied_mean_ppd_assumed_inputs')),
    ('Decision latency, 95th percentile (s)',num(ref,'decision_p95_seconds',3),num(new,'decision_p95_seconds',3)),
],[214,128,148])

page('3. Method, evidence and research contribution')
p('Method','h')
p('A three-hour scenario prediction evaluates 126 common setpoint prefixes lasting 15, 30 or 60 minutes. The revision follows each prefix with feedback recovery rather than a fixed native continuation. It uses five thermal models and 32 recorded joint occupancy scenarios, plus five immediate persistent-occupancy stress trajectories. The latter screen exposure but do not enter expected energy cost. Only the next 15-minute action is applied before replanning.')
p('An empirical temperature-error envelope is estimated from 32 non-overlapping three-hour windows on four prior commissioning-validation days. Separate marginal 95th percentiles do not provide simultaneous or closed-loop safety guarantees. The screen includes exposure already incurred during an occupied episode. If no candidate passes, the controller reports infeasibility and minimizes predicted residual exposure; historical exposure is not erased.')
p('Experimental scope','h')
p('Common warmup: 5-11 February 2020. Intervention: 12-21 February. Native recovery: 22-23 February. The final occupancy test, beginning 24 February, remains unused. The source is Global Occupant Behavior Database v6 study 07, replayed in a relocated EnergyPlus 26.2.0 example using Melbourne IWEC typical weather. This is one plant and one typical weather year, not monitored 2020 weather or a field trial. Binary presence scales assumed design counts; it does not identify individual occupants.')
p('The 22-25 C band and Kh limits are experimental exposure measures. PMV/PPD use simulated environmental variables and assumed clothing, activity and air speed. They do not establish personal preference satisfaction or ASHRAE 55 compliance. Raw energy, cost, exposure, occupancy, actuator readback, warmup and forecast alignment were independently checked. Eleven protocol/controller tests passed on both local and lab runtimes.')
p('Novelty and next decision','h')
p(f'The shared-recovery penalty controller at service weight 6 delivered {num(byid["recovery_predictive_b1_w6"],"event_saving_kwh")} kWh of event reduction with {num(byid["recovery_predictive_b1_w6"],"saving_pct")}% full-period saving and zero observed 0.25 Kh breaches. Original scenario MPC at the same weight delivered {num(byid["predictive_scenario_b1_w6"],"event_saving_kwh")} kWh with {num(byid["predictive_scenario_b1_w6"],"saving_pct")}% saving and zero breaches. Original episode-budget MPC at weight 6 retained a stronger full-period saving ({num(byid["visit_budget_b0.25_w6"],"saving_pct")}%) at lower event reduction ({num(byid["visit_budget_b0.25_w6"],"event_saving_kwh")} kWh). These are distinct observed operating points, not evidence of uniform superiority.')
p('Occupancy prediction with discomfort history [1], occupant-oriented demand-response MPC [2], and uncertainty-aware flexibility with feedback and rebound adaptation [3] already exist. The proposed contribution is therefore a testable improvement in delivered service at controlled episode exposure, with recovery and forecast errors accounted for. The present experiment is a mechanism test. It does not implement a binding grid-service commitment, prove recursive feasibility, or reproduce every published comparator.')
p('A stronger study requires action-conditioned uncertainty validation, published-method comparisons, independent plants, another actual weather year and sensor/arrival stress tests. A larger forecast model should be retained only if these control outcomes improve. The original BOPTEST accounting paper and the planned Room VI/106 measurements remain separate, necessary parts of the research programme.')
p('Selected primary references','h')
p('[1] Majumdar et al. Energy-Comfort Optimization using Discomfort History and Probabilistic Occupancy Prediction. IGCC, 2014. DOI: 10.1109/IGCC.2014.7039173.<br/>[2] Frahm et al. Occupant-oriented economic model predictive control for demand response in buildings. e-Energy, 2022. DOI: 10.1145/3538637.3538864.<br/>[3] Rousseau et al. Uncertainty-Aware Flexibility of Buildings: From Quantification to Provision. arXiv:2510.00858, 2025. Preprint.','small')

def footer(canvas,doc):
    canvas.saveState();canvas.setStrokeColor(colors.HexColor('#b7c6c9'));canvas.line(44,36,A4[0]-44,36)
    canvas.setFont('Helvetica',8);canvas.setFillColor(colors.HexColor('#52646a'))
    canvas.drawString(44,24,'Recovery-aware cooling control | Development evidence')
    canvas.drawRightString(A4[0]-44,24,str(doc.page));canvas.restoreState()
SimpleDocTemplate(str(OUT/'Recovery_Controller_Experiment.pdf'),pagesize=A4,
    rightMargin=48,leftMargin=48,topMargin=42,bottomMargin=48,
    title='Recovery-aware cooling control under uncertain occupancy',author='').build(story,onFirstPage=footer,onLaterPages=footer)
print(OUT/'Recovery_Controller_Experiment.pdf')
