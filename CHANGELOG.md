# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-03-27

Initial public release of **ulink**: run the same control-flow logic against **EnergyPlus** or **live HVAC / flow-control devices** by changing configuration only.

### Core

- **`ulink.launch_flows`**: single entry point — load domain config from `config_path` or `config_dict`, optional validated `runtime_settings`, then start the tracker and the selected flow.
- **Layered design**: flows → linkers → services → `pyenergyplus` or [siapi](https://github.com/gonzaloFSF/siapi).

### Linkers (`LINKER_TYPE`)

- **`EPLUS`**: EnergyPlus simulation via IDF/EPW and `EplusService`.
- **`INTEGRATIONS`**: live devices via `IntegrationsService` and **siapi** (Shelly flow control; Aidoo / Nibe / Daikin heat pumps), with role-keyed device map and environment-driven setup.

### Flows (`FLOW_TYPE`)

- **`TESTING_ALGORITHM`** (default): closed loop — read observations, run your algorithm class(es), apply actions. Supports parallel or serial multi-algorithm pipelines (`call_mode`).
- **`INDIRECT_TESTING_ALGORITHM`**: your class drives the loop with injected `consume()` and `send_actions()`.

Algorithm classes receive the merged flow configuration as **`**kwargs`** (e.g. `config_path`, extras from `launch_flows`).

### Experiment tracking (`TRACKER_TYPE`)

- **`WANDB`**: Weights & Biases (sweep/agent support).
- **`MLFLOW`**: MLflow runs.
- **`LOCAL`**: artifacts under `.ulink_artifacts/{EXPERIMENT_NAME}_{run_id}/artifacts/`; metrics saved as `metrics.xlsx` on `finish`.

### Configuration

- Domain **JSON** contract: `required_variables`, `required_inputs`, `required_outputs`, timing fields per backend.
- Runtime from **environment** and optional **AWS SSM** (`RUN_MODE` ≠ `LOCAL`).
- Examples under `examples/` (EnergyPlus and integrations).

### Packaging

- Install with `pip install -e .` (includes **siapi** from GitHub).
- Docker image: EnergyPlus + siapi + ulink (`docker/app/Dockerfile`).
