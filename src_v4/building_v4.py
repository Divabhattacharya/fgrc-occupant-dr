"""v4 plant: v1 plant + climate selection + actuatable outdoor air (demand-controlled ventilation).

With the schedule values left at their defaults (minimum-flow fraction 0.3, outdoor air
from the native controller) the plant is identical to the native configuration.
"""
from pathlib import Path
import json, sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
from building import prepare_model as prepare_v1, ZONES, ELECTRIC_METERS
CLIMATES = {
    'melbourne': dict(weather=ROOT/'data/weather/AUS_VIC.Melbourne.948660_IWEC.epw', design=None),
    'delhi': dict(weather=ROOT/'data/weather/delhi_dl/tmyx/IND_DL_New.Delhi-Safdarjung.AP.421820_TMYx.2007-2021.epw',
                  design=ROOT/'data/building/delhi_design_days.epJSON'),
}
AREA = [99.16, 42.73, 96.48, 42.73, 182.49]          # m2, from the EnergyPlus geometry report
DESIGN_PEOPLE = [11, 5, 11, 5, 20]
RP, RA = 0.00236, 0.000305                            # m3/s per person, m3/s per m2 (model DSOA)
RHO = 1.2                                             # kg/m3

def prepare_model(out, start, end, climate='melbourne'):
    path = prepare_v1(out, start, end)
    d = json.loads(path.read_text())
    c = CLIMATES[climate]
    if c['design'] is not None:
        dd = json.loads(Path(c['design']).read_text())
        d['Site:Location'] = dd['Site:Location']; d['SizingPeriod:DesignDay'] = dd['SizingPeriod:DesignDay']
    for i, z in enumerate(ZONES, 1):
        name = f'Minflow room {i}'
        d['Schedule:Constant'][name] = {'hourly_value': 0.3, 'schedule_type_limits_name': 'Fraction'}
        t = d['AirTerminal:SingleDuct:VAV:Reheat'][f'{z} VAV Reheat']
        t['zone_minimum_air_flow_input_method'] = 'Scheduled'
        t['minimum_air_flow_fraction_schedule_name'] = name
        t.pop('constant_minimum_air_flow_fraction', None)
    extra = ['Zone Air Terminal VAV Damper Position', 'Air System Outdoor Air Mass Flow Rate', 'Fan Electricity Rate']
    n = len(d['Output:Variable'])
    for k, v in enumerate(extra):
        d['Output:Variable'][f'Pilot variable {n+k}'] = {'key_value': '*', 'variable_name': v, 'reporting_frequency': 'Timestep'}
    path.write_text(json.dumps(d, indent=2))
    return path

def weather_path(climate):
    return CLIMATES[climate]['weather']
