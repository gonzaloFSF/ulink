import shutil
import uuid
from pathlib import Path
from typing import Any, Callable

import pandas as pd

from ulink.config import SETTINGS
from ulink.services.trackers.tracker import Tracker

_ARTIFACTS_DIR = "artifacts"
_METRICS_FILE_NAME = "metrics.xlsx"
_EXCEL_ENGINE = "openpyxl"
_ARTIFACTS_ROOT = Path(".ulink_artifacts")
_RUN_TIME_MESSAGE_ERROR = "LocalTracker.start_run() must run before log_artifact"

class LocalTracker(Tracker):

    run: Any = None
    experiment_name: str | None = None

    def __init__(self):

        self._run_id: str | None = None
        self._artifacts_dir: Path | None = None
        self._metrics: list[dict] = []

    def start_experiment(self, dict_config: dict, flow: Callable, **_):

        flow(**dict_config)

    def start_run(self):

        self._run_id = uuid.uuid4().hex
        self.experiment_name = SETTINGS.EXPERIMENT_NAME
        run_folder = f"{self.experiment_name}_{self._run_id}"
        self.run = self._run_id
        self._artifacts_dir = _ARTIFACTS_ROOT / run_folder / _ARTIFACTS_DIR
        self._artifacts_dir.mkdir(parents=True, exist_ok=True)

    def log_metrics(self, metrics: dict):
        self._metrics.append(dict(metrics))

    def log_params(self, params: dict):
        pass

    def log_artifact(self, artifact_path: str):


        src = Path(artifact_path)
        dst_root = self._artifacts_dir

        if self._artifacts_dir is None:
            raise RuntimeError(_RUN_TIME_MESSAGE_ERROR)

        if src.is_dir():
            shutil.copytree(src, dst_root / src.name, dirs_exist_ok=True)
        else:
            shutil.copy2(src, dst_root / src.name)

    def finish(self):

        if self._artifacts_dir is None:
            return

        metrics_path = self._artifacts_dir / _METRICS_FILE_NAME
        pd.DataFrame(self._metrics).to_excel(
            metrics_path, index=False, engine=_EXCEL_ENGINE
        )
