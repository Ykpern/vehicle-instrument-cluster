"""Generate telemetry dashboard frames with history, configurable warning thresholds and an aggregate status report for a simulated trip."""
from instrument_renderer import render

def base_run(data):
    rows = data['samples']
    if not rows:
        raise ValueError('Samples required')
    frames = []
    alerts = []
    for i, r in enumerate(rows):
        if min(r['speed'], r['rpm']) < 0:
            raise ValueError('Invalid telemetry')
        codes = []
        if r['temp'] > data.get('max_temperature', 105):
            codes.append('coolant')
        if r['rpm'] > data.get('max_rpm', 4000):
            codes.append('rpm')
        if codes:
            alerts.append({'index': i, 'codes': codes})
        frames.append({'index': i, 'speed': r['speed'], 'rpm': r['rpm'], 'temp': r['temp'], 'warnings': codes})
    last = rows[-1]
    return {'frames': frames, 'warnings': alerts, 'average_speed': round(sum((r['speed'] for r in rows)) / len(rows), 2), 'last_dashboard': render(last['speed'], last['rpm'], last['temp'])}


from warning_hysteresis import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
