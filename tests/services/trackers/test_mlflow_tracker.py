from unittest.mock import MagicMock, patch


def test_mlflow_tracker():
    import ulink.services.trackers.mlflow_tracker as mt

    t = mt.MlflowTracker()
    t.experiment_name = "ex"
    t._MlflowTracker__experiment_id = "eid"

    run_mock = MagicMock()
    run_mock.info.run_id = "rid"

    dec_ml = "ulink.utils.decorators.mlflow"
    tr_ml = "ulink.services.trackers.mlflow_tracker.mlflow"
    with patch(dec_ml) as dml, patch(tr_ml) as rml:
        dml.active_run.return_value = run_mock
        dml.start_run.return_value = run_mock
        rml.active_run.return_value = run_mock
        rml.start_run.return_value = run_mock
        t.start_run()
        t.log_metrics({"a": 1})
        t.log_params({"p": "v"})
        rml.log_metrics.assert_called()
        t.finish()
        rml.end_run.assert_called()
