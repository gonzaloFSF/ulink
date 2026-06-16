import boto3
import pytest
from moto import mock_ssm


@mock_ssm
def test_get_config_ssm_merges_json():
    from ulink.config import ssm as ssm_mod

    path = "/test/ssm"
    name = f"{path}/app"
    client = boto3.client("ssm", region_name="eu-west-1")
    client.put_parameter(
        Name=name,
        Value='{"FOO": "bar"}',
        Type="String",
    )
    cfg = ssm_mod.get_config_ssm({"SSM_PARAMETER_PATH": path, "SSM_PARAMETER_NAME": name})
    assert cfg == {"FOO": "bar"}


@mock_ssm
def test_get_config_ssm_empty():
    from ulink.config import ssm as ssm_mod

    path = "/empty"
    with pytest.raises(KeyError):
        ssm_mod.get_config_ssm({"SSM_PARAMETER_PATH": path, "SSM_PARAMETER_NAME": f"{path}/missing"})
