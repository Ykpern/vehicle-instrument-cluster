from pathlib import Path

def render(speed, rpm, temp):
    if speed < 0 or rpm < 0:
        raise ValueError('Invalid telemetry')
    status = 'High temperature' if temp > 105 else 'Normal temperature'
    return f'<!doctype html><html><meta charset="utf-8"><title>Vehicle instruments</title><style>body{{background:#111827;color:white;font:24px system-ui;padding:36px}}main{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:18px}}section{{background:#1f2937;padding:26px;border-radius:16px}}strong{{font-size:42px;display:block}}</style><h1>Vehicle telemetry</h1><main><section>Speed<strong>{speed:g}</strong>km/h</section><section>Engine<strong>{rpm:g}</strong>RPM</section><section>Coolant<strong>{temp:g}</strong>°C<p>{status}</p></section></main></html>'
if __name__ == '__main__':
    Path('cluster.html').write_text(render(78, 2400, 88), encoding='utf-8')
    print('Generated cluster.html')
