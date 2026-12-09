"""Create a development report from independently audited results, not manual scores."""
from pathlib import Path
import csv
import json
from xml.sax.saxutils import escape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'outputs/Controller_Study_20261130'
DATA=OUT/'comparison'
PDF=OUT/'Controller_Development_Report.pdf'
records=list(csv.DictReader((DATA/'controller_comparison.csv').open()))
byid={r['case']:r for r in records}
audit=json.loads((DATA/'verification.json').read_text())
assert audit['primary_cases']==32 and audit['ablation_cases']==6 and not audit['failed_cases']
native=byid['native'];scenario=byid['predictive_scenario_penalty1_service2'];episode=byid['visit_budget_budget0.25_service2']
def n(r,k,d=2):return f'{float(r[k]):.{d}f}'
styles={
 'title':ParagraphStyle('title',fontName='Times-Bold',fontSize=21,leading=24,spaceAfter=12,textColor=colors.HexColor('#173b45')),
 'sub':ParagraphStyle('sub',fontName='Helvetica',fontSize=9,leading=12,spaceAfter=14,textColor=colors.HexColor('#52636a')),
 'h':ParagraphStyle('h',fontName='Times-Bold',fontSize=13,leading=16,spaceBefore=8,spaceAfter=7),
 'p':ParagraphStyle('p',fontName='Times-Roman',fontSize=10.5,leading=14,spaceAfter=8),
 'small':ParagraphStyle('small',fontName='Times-Roman',fontSize=9,leading=11.5,spaceAfter=7),
 'cell':ParagraphStyle('cell',fontName='Helvetica',fontSize=8,leading=10),
 'th':ParagraphStyle('th',fontName='Helvetica-Bold',fontSize=8,leading=10,textColor=colors.white),
}
story=[]
def p(text,style='p'):story.append(Paragraph(text,styles[style]))
def table(headers,rows,widths):
    cells=[[Paragraph(escape(str(x)),styles['th']) for x in headers]]+[[Paragraph(escape(str(x)),styles['cell']) for x in row] for row in rows]
    t=Table(cells,colWidths=widths,repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#234b56')),('VALIGN',(0,0),(-1,-1),'TOP'),
       ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f1f5f5')]),
       ('LINEBELOW',(0,-1),(-1,-1),.5,colors.HexColor('#9bafb3')),('LEFTPADDING',(0,0),(-1,-1),7),
       ('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]))
    story.extend([t,Spacer(1,9)])
def fig(path,width=490):
    from PIL import Image as PILImage
    with PILImage.open(path) as im:w,h=im.size
    story.append(Image(str(path),width=width,height=width*h/w))
def page(title):story.append(PageBreak());p(title,'h')

p('Occupancy-aware cooling control:<br/>development evaluation','title')
p('Measured-presence replay, predictive control and exposure accounting | 30 November 2026','sub')
p('Summary','h')
p(f'A paired EnergyPlus study compared 32 controller configurations and six forecast substitutions over 14 intervention dates and two recovery days. Five recorded room-presence traces drive both internal heat gains and delayed controller observations. At the displayed scenario-controller setting, HVAC electricity fell by {n(scenario,"saving_pct")}%, with {int(float(scenario["visit_breaches_0.25"]))} of {int(float(scenario["visits"]))} occupied-room episodes exceeding 0.25 Kh. The episode-budget controller at the same service weight saved {n(episode,"saving_pct")}%, but {int(float(episode["visit_breaches_0.25"]))} episodes exceeded that threshold. Thus, the proposed accounting rule does not yet establish better comfort protection. These are development results from one example plant and one typical weather year; the final test data remain withheld.')
p('Selected comparisons','h')
selected=[('Native','native'),('Occupancy reactive','reactive'),('Fixed setback','fixed_setback'),('Fixed pre-cooling','fixed_precool'),('Scenario predictive','predictive_scenario_penalty1_service2'),('Daily budget, 0.25 Kh','daily_budget_budget0.25_service2'),('Episode budget, 0.25 Kh','visit_budget_budget0.25_service2')]
table(['Controller','Electricity saving (%)','Event reduction (kWh)','Worst episode (Kh)','Breaches >0.25 Kh'],
 [[label,n(byid[key],'saving_pct'),n(byid[key],'event_saving_kwh'),n(byid[key],'max_visit_exposure_Kh',3),str(int(float(byid[key]['visit_breaches_0.25'])))] for label,key in selected],[151,84,84,84,87])
p('Predictive rows use service weight 2; the scenario row uses exposure penalty 1. These settings are shown for a common ablation comparison, not selected as an unbiased final-test winner. The complete 38-case table accompanies the report. Exposure is absolute occupied deviation outside 22-25 C, including native-control discomfort. It differs from the additional-to-native metric used in the earlier BOPTEST paper.','small')
page('1. Delivered service and exposure trade-offs')
fig(DATA/'05_controller_tradeoff.png',490)
p('Figure 1. Every main-sweep configuration, plotted against worst occupied-episode exposure. The dashed line is the experimental 0.25 Kh threshold. The event and full-period axes answer different energy questions.','small')
p('Budget sweep at common service weight 2','h')
budgetrows=[]
for kind in ['daily_budget','visit_budget']:
    for value in ['0.1','0.25','0.5','1']:
        r=byid[f'{kind}_budget{value}_service2']
        budgetrows.append([('Daily' if kind=='daily_budget' else 'Episode')+' / '+value,n(r,'saving_pct'),n(r,'event_saving_kwh'),n(r,'max_visit_exposure_Kh',3),n(r,'total_occupied_exposure_Kh',3)])
table(['Budget type / Kh','Saving (%)','Event reduction (kWh)','Worst episode (Kh)','Total exposure (Kh)'],budgetrows,[125,75,100,95,95])
p('The same numeric daily and episode budgets do not express the same constraint. Higher energy savings with a larger exposure burden cannot by themselves establish superiority. The accompanying dominance table concerns only the observed configuration grid, with event energy and worst-episode exposure as its objectives; it is not a global optimality result.')
p('Electricity is scored over the intervention period and two recovery days. Gas consumption is retained separately, and final air and radiant-temperature differences from native control are recorded. Daily accounting includes all five time windows, so pre-event or late energy use is not omitted.')

page('2. Research question and experimental design')
p('Does accounting for exposure across occupied-room episodes change the comfort cost of useful demand response? A useful controller must deliver measurable event reduction while limiting full-period energy use and occupied exposure. Low exposure alone can be obtained by avoiding intervention.')
fig(OUT/'figures/04_evaluation_plant_geometry.png',340)
p('Figure 2. Geometry taken from the EnergyPlus model coordinates. The plant is a relocated example building, not the monitored school. Observation and actuation points are virtual; no hardware installation is represented.','small')
table(['Component','Specification'],[
 ('Plant and weather','EnergyPlus 26.2.0; modified 5ZoneAirCooled example; Melbourne IWEC typical year. The calendar is 2020, but the weather is not observed 2020 weather.'),
 ('Recorded presence','First five room series from Global Occupant Behavior Database v6 study 07. Binary presence multiplies assumed design counts [11, 5, 11, 5, 20].'),
 ('Timeline','Common initialization: 20-26 January. Intervention: 27 January-9 February. Native-policy recovery: 10-11 February. Ten weekday event windows, 14:00-18:00.'),
 ('Controller interface','Five-minute sensing; previous completed presence bin; decisions every 15 minutes. No future occupancy labels are supplied to the controller.'),
 ('Predictive search','126 candidate setpoint plans; 32 joint occupancy scenarios; five bootstrap thermal predictors; three-hour horizon with at least two hours of native recovery.'),
 ('Occupant proxy','An episode ends after two consecutive vacant five-minute bins. It can contain multiple people; it is not a person-specific visit.')],[110,380])
p('Daily and episode budgets are not equally restrictive at the same numerical value. Two 0.20 Kh episodes satisfy separate 0.25 Kh episode budgets but exceed a daily 0.25 Kh budget. A single episode crossing midnight can show the reverse. Comparisons therefore require delivered-service curves and both total and worst-episode exposure, rather than a favourable threshold chosen for one method.')

page('3. Forecast training and transfer')
p('Nine neural models, using three random seeds per source study, and 108 logistic horizon models were fitted on the H100. The recorded training stage took 142 seconds. Predictions span 5-180 minutes from two hours of past presence and calendar features. Chronological partitions separate fitting, early stopping, calibration and development. Persistence and a fitted weekly calendar provide simpler references.')
fig(OUT/'figures/01_forecast_development.png',490)
p('Figure 3. Forecast development scores across three source studies. Lower Brier score is better. Repeated forecast origins are temporally dependent and are not independent experimental samples.','small')
table(['Source study','Neural Brier, 60 min','Logistic','Calendar','Persistence'],[
 ('07','.02916','.03915','.05086','.07426'),('10','.06661','.06715','.10818','.09883'),('30','.02889','.03434','.04897','.04650')],[94,105,97,97,97])
p('The study-10 neural advantage over logistic regression is small and its exploratory week-block interval includes zero. Study 30 has only two development weeks after missing-data exclusions. Its narrow interval should not be treated as strong evidence of generalization. Repeated timestamps and missing intervals are marked unknown, never silently converted to vacancy.')
p('External development check on ROBOD v7','h')
table(['Frozen source model','Neural Brier, 60 min','Logistic Brier, 60 min'],[
 ('Study 07','.28367','.28476'),('Study 10','.18659','.18472'),('Study 30','.09131','.23422'),('Target persistence','.09161','Not applicable')],[180,155,155])
p('No ROBOD labels were used to fit or calibrate the transferred models. Two source models perform substantially worse than persistence; the third is only marginally better at 60 minutes. More training data do not by themselves establish robust transfer. This is a forecast evaluation, not a closed-loop control experiment in a ROBOD building.')

page('4. Control ablations and meaningful intervention')
fig(DATA/'06_forecast_control_ablation.png',490)
p('Figure 4. Only the forecast component changes within each controller family. Scenario control uses penalty 1 and service weight 2; episode control uses a 0.25 Kh budget and service weight 2. The dashed line is the experimental exposure threshold.','small')
ab=list(csv.DictReader((DATA/'forecast_control_ablation.csv').open()))
ab.sort(key=lambda r:(r['policy'],['neural','logistic','calendar','persistence'].index(r['forecast'])))
table(['Controller / forecast','Saving (%)','Worst episode (Kh)','Breaches >0.25 Kh','Occupied setback (zone-h)'],
 [[('Scenario' if r['policy']=='predictive_scenario' else 'Episode')+' / '+r['forecast'],n(r,'saving_pct'),n(r,'max_visit_exposure_Kh',3),str(int(float(r['visit_breaches_0.25']))),n(r,'occupied_setback_zone_hours',1)] for r in ab],[156,70,88,86,90])
p(f'The displayed neural scenario controller applies {n(scenario,"occupied_setback_zone_hours",1)} occupied setback zone-hours and {n(scenario,"vacant_setback_zone_hours",1)} vacant setback zone-hours across the intervention period. Its zero threshold breaches cannot be interpreted from energy savings alone; the recorded setpoint durations and complete traces are necessary to distinguish controlled intervention from early withdrawal.')
p('Neural forecasts improve full-period savings modestly relative to logistic and calendar forecasts in this fixed scenario-controller comparison. The exposure rule itself is a larger unresolved issue: the episode-budget variant exceeds its requested limit even with the neural forecast. A better forecast score is therefore insufficient evidence of a better controller.')
page('5. Energy accounting, recovery and assumed comfort')
fig(DATA/'08_energy_accounting.png',490)
p('Figure 5. Savings before, during and after the ten weekday events, plus every remaining interval in the full 16-day scored period. The four components sum to full-period electricity saving. Negative bars represent additional consumption. The before-event window does not imply that every controller explicitly pre-cools.','small')
p('Peaks, recovery, cost and comfort','h')
table(['Metric','Native','Scenario','Episode budget'],[
 ('Event peak, five-minute mean kW',n(native,'event_peak_5min_kw'),n(scenario,'event_peak_5min_kw'),n(episode,'event_peak_5min_kw')),
 ('Post-event two-hour peak, kW',n(native,'two_hour_rebound_peak_5min_kw'),n(scenario,'two_hour_rebound_peak_5min_kw'),n(episode,'two_hour_rebound_peak_5min_kw')),
 ('Electricity cost saving, scenario units','0.00',n(scenario,'cost_saving_units'),n(episode,'cost_saving_units')),
 ('Occupied mean PPD, assumed inputs (%)',n(native,'occupied_mean_ppd_assumed_inputs'),n(scenario,'occupied_mean_ppd_assumed_inputs'),n(episode,'occupied_mean_ppd_assumed_inputs')),
 ('Gas saving, kWh','0.00',n(scenario,'gas_saving_kwh'),n(episode,'gas_saving_kwh'))],[250,80,80,80])
p('Cost uses 0.30 units/kWh on weekday 14:00-18:00 and 0.15 otherwise; it is not a utility bill. PMV/PPD use assumed clothing, activity and air speed with simulated thermal conditions. Neither the air-temperature band nor the Kh threshold is an ASHRAE 55 compliance rule.','small')

page('6. Observed operation on an occupied event day')
fig(DATA/'07_occupied_event_trace.png',465)
p('Figure 6. Room temperature, cooling command, whole-system electrical power and cumulative electricity saving on 30 January 2020. This is the earliest intervention weekday with at least 60 occupied event minutes; room 1 is the lowest-numbered qualifying room. Selection did not use the energy or exposure outcomes. Green shading denotes recorded room presence, amber the event window and grey the experimental temperature band.','small')
p('The figure illustrates active control and recovery on one date. It does not replace the all-date comparison or establish a safety guarantee. Room temperature and setpoint are zone-specific; electrical power and cumulative savings cover all five zones.')

page('7. Validation, novelty and remaining evidence')
fig(OUT/'figures/02_thermal_rollouts.png',450)
p('Figure 7. Prediction error by rollout horizon. The engineering gate pools errors across all steps within three hours; it does not bound the three-hour endpoint. Earlier failed models and the parameter sweep are preserved.','small')
p('Independent verification','h')
p('All 38 simulations finished without reported severe engine errors. The local audit checks interval clocks, identical physical presence, setpoint readback, paired initialization, the sum of energy windows and complete forecast lookup. Energy, cost and episode metrics are recomputed from raw plant output. Seven protocol tests cover causality, target alignment, split isolation, unknown presence and episode-state persistence. These checks establish execution and accounting consistency; they do not certify comfort safety.')
p('Contribution boundary','h')
p('Probabilistic occupancy with discomfort-history budgets was studied by Majumdar et al. [1]. User-set Kelvin-hour feedback has simulation and occupied-building evidence [2]. Uncertainty-aware flexibility and recovery are established topics [3], and public measured occupancy has already been replayed in EnergyPlus [4]. The present contribution remains a comparative research hypothesis about episode accounting at matched delivered service. The current controller is not demonstrated to exceed the state of the art.')
p('Next decisive experiment','h')
p('The next revision should estimate prediction errors over the complete occupied episode and recovery period, then tighten proposed actions using calibration data. It must report unavoidable baseline exposure separately and avoid calling a native fallback a safety guarantee. Compare this revision with faithful implementations of the closest published controllers at matched event reduction, using the same information, actuator bounds and tuning budget. Failed constraints and unsuccessful transfer must remain in the record.')
p('Additional buildings, actual weather years, occupancy shifts and sensor errors are required before sealed final evaluation. The final test should be used once after method and selection criteria are fixed. Room VI/106 measurements, hardware validation and measured occupant comfort remain separate future work. An FPGA implementation would establish hardware feasibility only after numerical and timing validation; it would not establish control novelty.')

page('8. Sources, reproducibility and teacher review')
table(['Teacher-requested item','Status in this extension'],[
 ('Measured occupancy','Three public studies for forecasting; five recorded room series physically replayed in one plant. No own-room measurements.'),
 ('Energy, peaks, rebound, cost','Computed from raw traces; daily pre-event/event/recovery/rest windows retained. The cost scenario is illustrative.'),
 ('Four exposure limits; PMV/PPD','0.10, 0.25, 0.50 and 1.00 Kh sweep; assumed-input PMV/PPD recorded. Formal comfort justification remains open.'),
 ('Broader generalization','ROBOD forecast transfer checked. Additional closed-loop buildings and actual weather years remain open.'),
 ('Published comparator methods','Transparent common-action comparators implemented. Faithful literature-controller reproductions remain open.'),
 ('Journal manuscript and hardware','Original paper and evidence preserved. Full reference expansion, final evaluation and Room VI/106 campaign remain open.')],[170,320])
p('Evidence package','h')
p('The accompanying comparison directory contains the 38-row controller table, eight-row forecast ablation, observed-grid dominance table and verification record. Raw interval traces, run metadata, engine logs and model checks are retained in the checksum-verified controller archive. Source scripts, protocol tests, model development records, data inventories and dependency versions are provided separately. External raw datasets and weather retain their own terms and are excluded from the lightweight code distribution.')
p('The Global Occupant Behavior Database v6 repository metadata states CC BY 4.0, whereas its website states ODbL 1.0; both statements are recorded in the data inventory. The discrepancy is unresolved. ROBOD v7 metadata states CC BY 4.0. Original project code uses the approved MIT licence.','small')
p('References','h')
refs=[
 ('1. Majumdar et al. (2014). Energy-Comfort Optimization using Discomfort History and Probabilistic Occupancy Prediction. IGCC. DOI: 10.1109/IGCC.2014.7039173.','https://www.csl.cornell.edu/~albonesi/research/papers/igcc14.pdf'),
 ('2. Shi and Jones (2026). User-specified Kelvin-hour budgets within model predictive control for energy-efficient buildings: Simulation and field demonstration. arXiv:2609.06698. Preprint.','https://arxiv.org/abs/2609.06698'),
 ('3. Rousseau et al. (2025). Uncertainty-Aware Flexibility of Buildings: From Quantification to Provision. arXiv:2510.00858. Preprint.','https://arxiv.org/abs/2510.00858'),
 ('4. ASHRAE URP-1883: Development and Analysis of the ASHRAE Global Occupant Behavior Database (2023). Science and Technology for the Built Environment. DOI: 10.1080/23744731.2023.2235971.','https://doi.org/10.1080/23744731.2023.2235971'),
 ('5. ASHRAE Global Occupant Behavior Database, version 6. Repository DOI: 10.6084/m9.figshare.16920118.v6.','https://doi.org/10.6084/m9.figshare.16920118.v6'),
 ('6. ROBOD: Room-level Occupancy and Building Operation Dataset, version 7. Dataset article DOI: 10.1007/s12273-022-0925-9.','https://figshare.com/articles/dataset/19234530/7'),
 ('7. EnergyPlus 26.2.0, build 4bd7a1f26f. Engine and example building model.','https://github.com/NatLabRockies/EnergyPlus/releases/tag/v26.2.0')]
for text,url in refs:p(escape(text)+f' <link href="{url}" color="#235e77">Source</link>','small')

def footer(c,doc):
    c.saveState();w,h=A4;c.setStrokeColor(colors.HexColor('#bcc9cc'));c.line(49,42,w-49,42)
    c.setFont('Helvetica',8);c.setFillColor(colors.HexColor('#53666c'))
    c.drawString(49,29,'Occupancy-aware cooling control | Development evaluation')
    c.drawRightString(w-49,29,str(doc.page));c.restoreState()
SimpleDocTemplate(str(PDF),pagesize=A4,rightMargin=49,leftMargin=49,topMargin=43,bottomMargin=55,
    title='Occupancy-aware cooling control: development evaluation',author='').build(story,onFirstPage=footer,onLaterPages=footer)
print(PDF)
