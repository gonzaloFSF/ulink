import json
import boto3



def get_config_ssm(config: dict):
    """
    This function retrive all the sensible configuration store in 
    Parameter Store.
    Doc:
    https://docs.aws.amazon.com/batch/latest/userguide/specifying-sensitive-data-parameters.html 
    """
    ssm = boto3.client("ssm")
    
    # Get all parameters by path
    param_details = ssm.get_parameters_by_path(
        Path=config["SSM_PARAMETER_PATH"], Recursive=True, WithDecryption=True)
    # Populate the ConfigParser
    configuration = {}
    if "Parameters" in param_details and len(param_details.get("Parameters")) > 0:
        for param in param_details.get("Parameters"):
            section_name = param.get("Name")
            config_values = json.loads(param.get("Value"))
            configuration[section_name] = config_values

    return configuration[config["SSM_PARAMETER_NAME"]]