# Vehicle Instrument Cluster

[![Tests](https://github.com/Ykpern/vehicle-instrument-cluster/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/vehicle-instrument-cluster/actions/workflows/tests.yml)

An instrument display should show the current state without reacting erratically to measurements near a warning threshold. The project renders basic telemetry and separately models stable warning transitions.

## How it works

The renderer generates a visual instrument representation for speed, RPM and temperature. The workflow summarizes a sequence of frames. The warning model uses a pair of activation and clearance values for RPM and temperature, preserving the state between observations.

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

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/vehicle-instrument-cluster.git
cd vehicle-instrument-cluster
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`samples` contains speed, engine RPM and temperature for the display sequence.

| Field | Shape in the fixture |
| --- | --- |
| `samples` | array (2 items; object) |

The shipped input in `examples/scenario.json` is reproduced below.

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

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `average_speed` | Average sample speed | `50.0` |
| `engineering_analysis.active_warnings` | Warnings active after the last sample | `["rpm", "temperature"]` |
| `engineering_analysis.transitions` | State changes in the hysteresis model | `[{"sample": 1, "signal": "temperature", "active": true}, {"sample": 1, "signal": "rpm", "active": true}]` |

The `engineering_analysis` section comes from `warning_hysteresis.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Move a value above its activation threshold and then just below it; inspect whether the state clears only at the designated lower level.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`instrument_renderer.py`](instrument_renderer.py) | Render synthetic dashboard frames. |
| [`instrument_session.py`](instrument_session.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`warning_hysteresis.py`](warning_hysteresis.py) | Apply warning hysteresis. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

The scenario and `warning_hysteresis.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_warning_hysteresis.py`](test_warning_hysteresis.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['active_warnings'], ['rpm', 'temperature'])
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_instrument_renderer.py
python test_instrument_session.py
python test_server.py
python test_warning_hysteresis.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

This is a visual prototype, not an automotive HMI, vehicle safety component or actual alert calibration.
