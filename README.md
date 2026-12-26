# Vehicle Instrument Cluster

An instrument display should show the current state without reacting erratically to measurements near a warning threshold. The project renders basic telemetry and separately models stable warning transitions.

[![Tests](https://github.com/Ykpern/vehicle-instrument-cluster/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/vehicle-instrument-cluster/actions/workflows/tests.yml)

## Run the application

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/vehicle-instrument-cluster.git
cd vehicle-instrument-cluster
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Two simulated instrument frames

The first frame shows modest speed and RPM, and the second higher RPM and temperature. Average speed is 50 across the supplied samples; both warning channels end active.

- Average sample speed: `50.0` (`average_speed`)
- Warnings active after the last sample: `["rpm", "temperature"]` (`engineering_analysis.active_warnings`)
- State changes in the hysteresis model: `[{"sample": 1, "signal": "temperature", "active": true}, {"sample": 1, "signal": "rpm", "active": true}]` (`engineering_analysis.transitions`)

Input from [`examples/scenario.json`](examples/scenario.json):

```json
{
  "samples": [
    {
      "speed": 20,
      "rpm": 1500,
      "temp": 80
    },
    {
      "speed": 80,
      "rpm": 4200,
      "temp": 110
    }
  ]
}
```

`samples` contains speed, engine RPM and temperature for the display sequence.

## Try it yourself

Move a value above its activation threshold and then just below it; inspect whether the state clears only at the designated lower level.

## Why warnings retain state

The renderer generates a visual instrument representation for speed, RPM and temperature. The workflow summarizes a sequence of frames. The warning model uses a pair of activation and clearance values for RPM and temperature, preserving the state between observations.

An instrument display can render every sample, while an alarm needs memory. Hysteresis uses distinct set and clear conditions so a reading near a boundary does not continuously toggle its warning.

### Instrument warning hysteresis

For each sample, separate temperature and RPM warning guards retain state until their corresponding activation or clearance threshold is crossed.

```mermaid
flowchart TD
    A["Speed, RPM and temperature sample"] --> B["Render sample instrument frame"]
    A --> C["Read current RPM and temperature warning states"]
    C --> D{"Warning already active?"}
    D -->|Yes| E{"Value at or below clear threshold?"}
    E -->|Yes| F["Clear warning"]
    E -->|No| G["Preserve active state"]
    D -->|No| H{"Value at or above activation threshold?"}
    H -->|Yes| I["Activate warning"]
    H -->|No| J["Preserve inactive state"]
    F --> K["Record warning transition"]
    I --> K
    G --> L["Evaluate next signal or sample"]
    J --> L
    K --> L
    L --> M["Final warnings and sample maximum speed"]
```

## Implementation entry points

- [`instrument_renderer.py`](instrument_renderer.py) — Render synthetic dashboard frames. Code: `render`.
- [`instrument_session.py`](instrument_session.py) — Instrument and warning report (scenario orchestration). Code: `base_run`, `run`.
- [`warning_hysteresis.py`](warning_hysteresis.py) — Apply warning hysteresis. Code: `Warning`, `analyze`.

<details>
<summary>Open the local workbench — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>

## What this prototype does not provide

This is a visual prototype, not an automotive HMI, vehicle safety component or actual alert calibration.

## Automated checks

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_instrument_renderer.py
python test_instrument_session.py
python test_server.py
python test_warning_hysteresis.py
python test_client.py
python test_batch_runner.py
```

[`test_warning_hysteresis.py`](test_warning_hysteresis.py) checks the sample invariants, including:

```python
self.assertEqual(report['active_warnings'], ['rpm', 'temperature'])
```
