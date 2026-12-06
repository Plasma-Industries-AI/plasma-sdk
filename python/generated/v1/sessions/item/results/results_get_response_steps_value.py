from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import ComposedTypeWrapper, Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

@dataclass
class ResultsGetResponse_steps_value(ComposedTypeWrapper, Parsable):
    """
    Composed type wrapper for classes bool, float, list[str], str
    """
    # Composed type representation for type bool
    boolean: Optional[bool] = None
    # Composed type representation for type float
    double: Optional[float] = None
    # Composed type representation for type str
    results_get_response_steps_value_string: Optional[str] = None
    # Composed type representation for type list[str]
    string: Optional[list[str]] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> ResultsGetResponse_steps_value:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: ResultsGetResponse_steps_value
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        result = ResultsGetResponse_steps_value()
        if boolean_value := parse_node.get_bool_value():
            result.boolean = boolean_value
        elif double_value := parse_node.get_float_value():
            result.double = double_value
        elif results_get_response_steps_value_string_value := parse_node.get_str_value():
            result.results_get_response_steps_value_string = results_get_response_steps_value_string_value
        elif string_value := parse_node.get_collection_of_primitive_values(str):
            result.string = string_value
        return result
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        return {}
    
    def serialize(self,writer: SerializationWriter) -> None:
        """
        Serializes information the current object
        param writer: Serialization writer to use to serialize this model
        Returns: None
        """
        if writer is None:
            raise TypeError("writer cannot be null.")
        if self.boolean:
            writer.write_bool_value(None, self.boolean)
        elif self.double:
            writer.write_float_value(None, self.double)
        elif self.results_get_response_steps_value_string:
            writer.write_str_value(None, self.results_get_response_steps_value_string)
        elif self.string:
            writer.write_collection_of_primitive_values(None, self.string)
    

