from typing import Any, Callable
import wandb, tempfile
from jinja2  import Template

from ulink.utils.exceptions import EplusSimulationHandlerError

def generate_jinja_template(idf_jinja_variables:list, input_file_path:str) -> str:

    variables = dict(
            zip(
                idf_jinja_variables,
                [
                    wandb.config.get(idf_jinja_variable) 
                    for idf_jinja_variable in idf_jinja_variables
                ]
            )
    )
    output_file_path = f"{tempfile.mkdtemp()}/output_idf_file.idf"
    
    input_file = open(input_file_path,"r")
    output_file = open(output_file_path,"w")
    input_file_content = input_file.read()
    template = Template(input_file_content)
    output_file_content = template.render(**variables)
    output_file.write(output_file_content)

    return output_file_path


def get_require_input_fields(type:str, key:str, name:str, **_):

    return type, key, name

def get_require_output_fields(type:str, control_type:str, key:str, name:str, **_):

    return type, control_type, key, name


def load_handler(
        idf_required_varibles:list, 
        idf_extract_varibles:Callable, 
        eplus_load_function:Callable,
        handler_store:dict,
        state:Any
    ):

    for idf_required_varible in idf_required_varibles:

        *eplus_args, algorithm_name = idf_extract_varibles(**idf_required_varible)
        eplus_internal_key = eplus_load_function(
                state,
                *eplus_args
        )
        handler_store[algorithm_name] = {
            "eplus_internal_key": eplus_internal_key,
            **idf_required_varible
        }

        if eplus_internal_key == -1:
            raise EplusSimulationHandlerError(idf_required_varible)


