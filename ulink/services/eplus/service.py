from datetime import datetime
from typing import Any, Callable
from ulink.utils.enums import ErrorMessage
from ulink.utils.exceptions import EplusSimulationError
from ulink.utils.decorators import handler_eplus_exceptions
from ulink.services.eplus.utils import generate_jinja_template, get_require_input_fields, get_require_output_fields, load_handler


class EplusService():
    
    
    def __init__(
        self,
        start_callback:Callable,
        step_callback:Callable,
        end_callback:Callable,
        weather_file:str,
        idf_file:str,
        required_inputs:list,
        required_variables:list,
        required_outputs:list=[],
        idf_jinja_variables:dict=None,
        **_
    ) -> None:

        
        self.api = self.__get_eplus_api()
        self.weather_file = weather_file
        self.proccess_idf_file = self.__process_idf_file(idf_file,idf_jinja_variables)
        self.step_callback = step_callback
        self.end_callback = end_callback
        self.idf_required_inputs = required_inputs + required_variables
        self.idf_required_outputs = required_outputs
        self.in_handles = {}
        self.out_handles = {}

        self.state = self.api.state_manager.new_state()
        self.api.runtime.callback_after_new_environment_warmup_complete(self.state, start_callback)

    def __new__(cls, *_, **__):
        """This is to add the raise decorator to all
        the methods
        """
        attributes = cls.__dict__
        for name, value in attributes.items():
            if "__" not in name and hasattr(value, '__call__') and value.__name__ != "decorated":
                setattr(cls, name, handler_eplus_exceptions(value))
        return object.__new__(cls)
    
    def __get_eplus_api(self):
        from pyenergyplus.api import EnergyPlusAPI

        return EnergyPlusAPI()
    
    def __process_idf_file(
        self,
        input_idf_file:str,
        idf_jinja_variables:list=None
    ) -> str:
        
        if not idf_jinja_variables:
            return input_idf_file
    
        output_idf_file = generate_jinja_template(idf_jinja_variables, input_idf_file)

        return output_idf_file
    
    def load_handlers(self, state):

        if not self.api.exchange.api_data_fully_ready(state):
            return 
        
        self.num_time_steps_in_hour = self.api.exchange.num_time_steps_in_hour(state)
        self.timestep = round(60 / self.num_time_steps_in_hour)

        # Load in handlers

        load_handler(
            self.idf_required_inputs, 
            get_require_input_fields, 
            self.api.exchange.get_variable_handle,
            self.in_handles,
            state
        )

        # Load out handlers

        load_handler(
            self.idf_required_outputs, 
            get_require_output_fields, 
            self.api.exchange.get_actuator_handle,
            self.out_handles,
            state
        )
        self.api.runtime.callback_end_zone_timestep_after_zone_reporting(state, self.step_callback)

    def get_datetime_of_eplus_step(self, state:Any):

        day = self.api.exchange.day_of_month(state)
        month = self.api.exchange.month(state)
        hour = self.api.exchange.hour(state)
        minutes = int((self.api.exchange.minutes(state) / self.timestep)) * self.timestep - self.timestep
        year = self.api.exchange.year(state)

        return datetime(year, month, day, hour=hour, minute=minutes, second=0, microsecond=0)

    def get_new_entry(self, state):

        step_time = self.get_datetime_of_eplus_step(state)
        state_data = {
            algorithm_name:self.api.exchange.get_variable_value(
                state,
                in_handle_value["eplus_internal_key"]
            )
            for algorithm_name, in_handle_value  in self.in_handles.items()
        }

        return {
            "time": int(step_time.timestamp()),
            **state_data
        }
    

    def start(self):
        simulation_status = self.api.runtime.run_energyplus(
            self.state, 
            ['-w', self.weather_file, '-d', "out", self.proccess_idf_file]
        )
        if simulation_status == 0:
            self.end_callback()
        else:
            raise EplusSimulationError(ErrorMessage.GENERAL_SIMULATION_ERROR.value)
        

    def set_actions(self, actions:dict, state):
        """summary

        Args:
            actions (dict): description
        """

        for actuator, value in actions.items():

            self.api.exchange.set_actuator_value(
                state,
                self.out_handles[actuator]["eplus_internal_key"],
                value
            )
