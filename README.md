# ULINK SIMULATOR (`ulink`)

Library for running **data and control flows** against different backends — **EnergyPlus** simulation or live **device integrations** (Shelly, Airzone/Aidoo, Nibe, Daikin via `siapi`) — **without rewriting your algorithm**. You change **environment variables** (and, when needed, the **domain JSON**), while the code that exercises your logic stays the same between lab and field.

---

## Goals

- **Decouple** the algorithm under test from the data source (simulator, device, APIs).
- **One codebase** for the same flow against **EnergyPlus** or **live devices** (heat pumps and flow control); only configuration changes.
- A **linker layer** gives *flows* a uniform interface; **services** wrap EnergyPlus (`pyenergyplus`) or device integrations (`siapi`).

---

## Architecture (four layers)

The diagram summarizes the design: *flows* do not know each API’s details; *linkers* unify read/write; *services* hold source-specific logic; external **APIs** are the libraries that talk to the simulator or hardware/cloud.

<img src="docs/images/ulink_diagram_logic.png" width="720" alt="Diagram: Flows → Linkers → Services → API (E+ / Integrations)">

| Layer | Role |
|-------|------|
| **Flows** | Orchestration: test an algorithm in a closed loop, or indirect mode with `consume` / `send_actions`. |
| **Linkers** | Stable interface to the flow: same concepts (`new_data_list`, `actions`, sampling cadence). |
| **Services** | Per-source detail: EnergyPlus bindings vs direct device read/write and actuation. |
| **API** | `pyenergyplus`, `siapi` (Shelly, Airzone/Aidoo, Nibe, Daikin depending on configuration). |

The integrations service talks to each `siapi` device **directly** (a role-keyed map: one `heatpump` among Aidoo/Nibe/Daikin and one `flowcontrol` Shelly); there is no mediating device aggregating them.

---

## Installation

Dependencies are declared in `pyproject.toml` (PEP 621).

```bash
# Library (includes public siapi from GitHub)
pip install -e .

# Development and tests (siapi is stubbed in tests/conftest.py)
pip install -e ".[tests]"
```

Device integrations use **[siapi](https://github.com/gonzaloFSF/siapi)** (public GitHub). `pip install -e .` pulls it automatically.

**EnergyPlus / integrations in Docker:** the image in `docker/app/Dockerfile` installs EnergyPlus and `siapi` from `https://github.com/gonzaloFSF/siapi` before installing `ulink`.

---

## Using the library

### Entry point

Everything goes through **`ulink.launch_flows`**, which:

1. Loads the domain config from a JSON file (`config_path`) or from an in-memory **`config_dict`** (if both are passed, the dict wins and the file is not read).
2. Merges extra arguments (`algorithm_classes`, `algorithm_class`, `call_mode`, etc.) into what the flow and your algorithm classes receive as keyword arguments.
3. Starts the **tracker** (Weights & Biases, MLflow, or a **local** filesystem tracker) and the **flow** selected by `FLOW_TYPE`.

```python
import ulink

ulink.launch_flows(
    config_path="examples/e+/config.json",
    algorithm_classes=[MyAlgo],
)
```

Whether you use EnergyPlus or device integrations, and which flow runs, comes from **environment variables** (see tables below), not from the JSON file alone.

### Flow types (`FLOW_TYPE`)

| Value | Module | Typical use |
|-------|--------|-------------|
| `TESTING_ALGORITHM` | `testing_algorithm` | Closed loop: read state → your class(es) return `actions` → the linker applies them. Requires `algorithm_classes` in `launch_flows`. **(default)** |
| `INDIRECT_TESTING_ALGORITHM` | `indirect_testing_algorithm` | Your class owns the loop via `consume()` and `send_actions()`. Requires `algorithm_class` in `launch_flows`. |

### Linkers (`LINKER_TYPE`)

| Value | Backend | Primary service |
|-------|---------|-----------------|
| `EPLUS` | EnergyPlus + IDF/EPW | `EplusService` (`pyenergyplus`) |
| `INTEGRATIONS` | Live devices (Shelly / Airzone / Nibe / Daikin) | `IntegrationsService` (`siapi`) |

### Bundled examples (`examples/`)

| Script | Purpose |
|--------|---------|
| `run_eplus_test_algoritm_flow.py` | `TESTING_ALGORITHM` with multiple classes and `call_mode="SERIAL"` or parallel. |
| `run_eplus_indirect_algorithm.py` | `INDIRECT_TESTING_ALGORITHM` with an explicit loop in your class. |
| `run_integrations_flow.py` | `TESTING_ALGORITHM` against live devices; `CONFIG_FILE=examples/integrations/config.json`. |

Export the required environment variables (on the host or in Docker/Compose `environment`) **before** `import ulink`, because configuration is loaded when the package is imported.

---

## Domain JSON file (`config_path`)

This is the contract for **what is read and written** for that backend. Common fields:

| Field | Description |
|-------|-------------|
| `required_variables` | Observed quantities (sensors / simulation or device outputs). Each entry usually has `type`, `key`, `name` (logical name in your pipeline). |
| `required_inputs` | State the algorithm or model needs (e.g. zone temperatures, setpoints). |
| `required_outputs` | Available actuation (`control_type`, `key`, `name`). Mapped to EnergyPlus actuators in E+; to direct `siapi` device writes for integrations. |
| `execution_interval` | Every how many simulation **steps** (E+) or **iterations** (integrations) a new batch is considered for **releasing the semaphore** and applying actions. **`-1`** means *do not* use that rule to send actions. |

### EnergyPlus (e.g. `examples/e+/config.json`)

| Extra field | Description |
|-------------|-------------|
| `idf_file` | Path to the IDF. |
| `weather_file` | Path to the EPW. |
| `idf_jinja_variables` | List/dict to render an IDF from a Jinja template (optional). |

Objects under `required_*` follow IDF variable/output conventions (see the repo example).

### Integrations (e.g. `examples/integrations/config.json`)

| Extra field | Description |
|-------------|-------------|
| `total_steps` | Linker iterations before exit (`IntegrationsLink` loop). |
| `execution_interval` | Same modulo logic vs `step_count` as for E+. |
| `step_total_minutes` | Optional; wait time between steps in minutes (default 15 in code). |

`type` / `key` entries under `required_*` must match the device role model: `heatpump` (Aidoo/Nibe/Daikin attributes such as `setpoint`, `power`, `supply_temperature`) and `flowcontrol` (Shelly actuators keyed by id, e.g. `<actuator_id>.flow_status`). Actuation in `required_outputs` uses `control_type` = `setpoint` / `power` (heatpump) or `flow_status` (flowcontrol).

---

## Environment variables and configuration

The app merges **`os.environ`** with values from **AWS Systems Manager Parameter Store** when applicable, then applies **defaults** for runtime.

### Loading mode

| Variable | Description |
|----------|-------------|
| `RUN_MODE` | If set to **`LOCAL`**, SSM is not called: secrets must live in the environment (e.g. dev or container). Any other value enables Parameter Store loading. |
| `AWS_DEFAULT_REGION` | AWS region. If unset, it defaults to `eu-west-1` for boto3 clients. |
| `SSM_PARAMETER_PATH` | SSM path (required when not `LOCAL`; used with `get_parameters_by_path`). |
| `SSM_PARAMETER_NAME` | Exact parameter name whose JSON value is merged into config (required when not `LOCAL`). |

### Simulator / flow runtime

| Variable | Default | Description |
|----------|---------|-------------|
| `LINKER_TYPE` | `EPLUS` | `EPLUS` or `INTEGRATIONS`. Selects linker and service. |
| `FLOW_TYPE` | `TESTING_ALGORITHM` | `TESTING_ALGORITHM`, `INDIRECT_TESTING_ALGORITHM`. |
| `TRACKER_TYPE` | `WANDB` | `WANDB`, `MLFLOW`, or `LOCAL` (artifacts on disk, no cloud). |
| `EXPERIMENT_NAME` | same as `FLOW_TYPE` | Experiment name in the tracker. |
| `MAX_RUNS` | `1` | With W&B in sweep mode (`tunning=True`), runs launched per agent. |
| `NUMBER_OF_PROCESS` | `6` | Parallel processes running W&B agents. |

### Weights & Biases (`TRACKER_TYPE=WANDB`)

| Variable | Description |
|----------|-------------|
| `WANDB_API_KEY` | If present in Dynaconf settings, copied to `os.environ` for `wandb`. |
| `PROJECT_NAME` | W&B project. |
| `ENTITY` | W&B entity/team. |
| `SWEEP_ID` | Sweep id; when set, artifact naming can include the sweep. |

**Note:** the W&B tracker defaults to `tunning=True` and uses `wandb.agent` when sweeping. For a simple run without a sweep agent, pass `tunning=False` to `launch_flows` (see tracker code).

### MLflow (`TRACKER_TYPE=MLFLOW`)

This repo does not set extra MLflow-specific variables beyond the experiment name; configure tracking URI and credentials per [standard MLflow docs](https://www.mlflow.org/docs/latest/tracking.html#where-runs-are-recorded) (e.g. `MLFLOW_TRACKING_URI`).

### Local tracker (`TRACKER_TYPE=LOCAL`)

For runs **without** W&B or a remote MLflow server, artifacts and metrics are written under the project-relative folder **`.ulink_artifacts`** (ignored by git).

| Behavior | Detail |
|----------|--------|
| Run folder | **`EXPERIMENT_NAME`** (same as other trackers; defaults to `FLOW_TYPE`) plus **`_`** plus a random run id: **`.ulink_artifacts/<EXPERIMENT_NAME>_<run_id>/artifacts/`**. |
| `log_artifact` | Copies files or directories into that `artifacts` folder. |
| `log_metrics` | Metrics are collected in memory; when the run **finishes**, they are written as **`metrics.xlsx`** (one row per `log_metrics` call) in the same `artifacts` folder. |
| `log_params` | No-op. |

Set **`EXPERIMENT_NAME`** if you want a stable prefix for run folders (optional; defaults like the rest of the app). Otherwise only `TRACKER_TYPE=LOCAL` is required.

### Device integrations (when `LINKER_TYPE=INTEGRATIONS`)

The service builds each `siapi` device **directly** from environment variables. Each role is built from the first matching trigger key: one **flowcontrol** (Shelly) and one **heatpump** (Aidoo / Nibe / Daikin, mutually exclusive). At least one device must be configured, otherwise the service raises `ValueError`.

| Role | Trigger key | Typical extra variables |
|------|-------------|-------------------------|
| `flowcontrol` | `SHELLY_USERNAME` | `SHELLY_HOST`, `SHELLY_USER_PASSWORD`, `SHELLY_CLIENT_ID` |
| `heatpump` | `AIRZONE_USERNAME` (Aidoo credentials) | `AIRZONE_HOST`, `AIRZONE_USER_PASSWORD`, `AIRZONE_DEVICE_ID`, `AIRZONE_CLIENT_ID`, `AIRZONE_CLIENT_SECRET` |
| `heatpump` | `AIRZONE_ACCESS_TOKEN` (Aidoo tokens) | `AIRZONE_HOST`, `AIRZONE_DEVICE_ID`, `AIRZONE_REFRESH_TOKEN`, `AIRZONE_CLIENT_ID`, `AIRZONE_CLIENT_SECRET` |
| `heatpump` | `NIBE_ACCESS_TOKEN` | `NIBE_HOST`, `NIBE_DEVICE_ID`, `NIBE_REFRESH_TOKEN`, `NIBE_CLIENT_ID`, `NIBE_CLIENT_SECRET` |
| `heatpump` | `DAIKIN_AUTH_CODE` | `DAIKIN_AUTH_HOST`, `DAIKIN_API_HOST`, `DAIKIN_DEVICE_ID`, `DAIKIN_REDIRECT_URI`, `DAIKIN_CLIENT_ID`, `DAIKIN_CLIENT_SECRET` |

(If you do not use a device, do not set its trigger variable.)

---

## Use-case summary

### 1. Test a control algorithm (same code for E+ or integrations)

- Only change `LINKER_TYPE` and the domain JSON; keep `FLOW_TYPE=TESTING_ALGORITHM`.
- Implement classes with `get_actions(self, records)` whose constructor accepts the **same keyword arguments** as the merged flow config (typically `config_path`, plus anything else you pass from `launch_flows`). The `Algorithm` wrapper builds each instance as `MyAlgo(**kwargs)`.
- Pass `algorithm_classes=[MyAlgo]` and optionally `call_mode="SERIAL"` or parallel (`AlgorithmCallModes`), or rely on the default parallel mode.

### 2. Run an algorithm against live devices

- `LINKER_TYPE=INTEGRATIONS`, `FLOW_TYPE=TESTING_ALGORITHM`.
- Device trigger variables (Shelly / Airzone / Nibe / Daikin) plus JSON with `total_steps` and `required_*` aligned to your devices (`type` = `heatpump` / `flowcontrol`).

### 3. Indirect mode (custom loop)

- `FLOW_TYPE=INDIRECT_TESTING_ALGORITHM`.
- Class with `__init__(self, consume, send_actions, **kwargs)` (e.g. read `config_path` from `kwargs` when you load the domain JSON) and `run()` calling `consume()` and `send_actions(actions)`.

### 4. Docker Compose (reference)

The sample services use `RUN_MODE=LOCAL` and W&B variables; the integrations service adds the device trigger block. For container or laptop runs **without** W&B, set `TRACKER_TYPE=LOCAL` and omit W&B keys — artifacts land under `.ulink_artifacts/`. Adjust secrets and `entrypoint` to the script you need (`run_eplus_test_algoritm_flow.py`, `run_integrations_flow.py`, etc.).

```yaml
version: "3.4"
services:
  testing_algorithm_eplus:
    image: ulink
    container_name: ulink
    build:
      context: .
      dockerfile: ./docker/app/Dockerfile
    environment:
      - RUN_MODE=LOCAL
      - TRACKER_TYPE=LOCAL
      - LINKER_TYPE=EPLUS
      - FLOW_TYPE=TESTING_ALGORITHM
    entrypoint: python3 examples/run_eplus_test_algoritm_flow.py
  testing_algorithm_integrations:
    image: ulink
    container_name: ulink
    build:
      context: .
      dockerfile: ./docker/app/Dockerfile
    environment:
      - RUN_MODE=LOCAL
      - TRACKER_TYPE=LOCAL
      - LINKER_TYPE=INTEGRATIONS
      - FLOW_TYPE=TESTING_ALGORITHM
      - AIRZONE_HOST=api.airzone.com
      - AIRZONE_ACCESS_TOKEN=<AIRZONE_ACCESS_TOKEN>
      - AIRZONE_REFRESH_TOKEN=<AIRZONE_REFRESH_TOKEN>
      - AIRZONE_DEVICE_ID=<AIRZONE_DEVICE_ID>
      - AIRZONE_CLIENT_ID=<AIRZONE_CLIENT_ID>
      - AIRZONE_CLIENT_SECRET=<AIRZONE_CLIENT_SECRET>
    entrypoint: python3 examples/run_integrations_flow.py
```

**Build and run (example):**

```bash
docker compose -f docker-compose.yml up testing_algorithm_eplus --build
```

For the integrations service, also set the device trigger variables listed on `testing_algorithm_integrations`.

---

## Tests

```bash
pip install -e ".[tests]"
AWS_DEFAULT_REGION=eu-west-1 pytest -n auto \
  --cov=ulink --cov-report=term-missing --cov-branch \
  --cov-config=.coveragerc tests --cov-fail-under=90
```

Use `--cov=ulink` (not `--cov=.`) so the gate applies to the library; combined with `.coveragerc` branch coverage stays meaningful. Private runtime deps (`siapi`, `pyenergyplus`) are stubbed in `tests/conftest.py` for imports.
