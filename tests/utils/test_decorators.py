import threading
from unittest.mock import MagicMock, patch

import pytest

import ulink.utils.decorators as decorators_mod
from ulink.utils.decorators import (
    ensure_mlflow_run,
    if_exception_clear_and_close_linker,
    ignore_and_log_exceptions,
    log_exceptions,
    raise_linker_status_closed,
    retry_action,
)
from ulink.utils.enums import LinkerStatus


def test_ignore_and_log_exceptions(capsys):
    @ignore_and_log_exceptions
    def bad():
        raise ValueError("x")

    bad()
    assert "ValueError" in capsys.readouterr().out


def test_log_exceptions_reraise(capsys):
    @log_exceptions
    def bad():
        raise ValueError("x")

    with pytest.raises(ValueError):
        bad()


def test_if_exception_clear_and_close_linker():
    sem = threading.Semaphore(0)
    linker = MagicMock()

    @if_exception_clear_and_close_linker(sem)
    def boom(lk):
        raise RuntimeError()

    with pytest.raises(RuntimeError):
        boom(linker)
    linker.stop.assert_called_once()


def test_retry_action_succeeds_second_try():
    n = {"c": 0}

    @retry_action(3, 0)
    def flaky():
        n["c"] += 1
        if n["c"] < 2:
            raise RuntimeError()
        return 7

    assert flaky() == 7


def test_ensure_mlflow_run_restarts():
    class S:
        run_id = "r1"
        run = None

    @ensure_mlflow_run
    def f(self):
        return 3

    with patch.object(decorators_mod, "mlflow") as m:
        m.active_run.return_value = None
        m.start_run.return_value = object()
        s = S()
        assert f(s) == 3
        m.start_run.assert_called_once()


def test_raise_linker_status_closed():
    linker = MagicMock()
    linker.linker_status = LinkerStatus.CLOSE.value

    @raise_linker_status_closed
    def f(lk):
        return 1

    with pytest.raises(decorators_mod.UnexpectedLinkerStatus):
        f(linker)
