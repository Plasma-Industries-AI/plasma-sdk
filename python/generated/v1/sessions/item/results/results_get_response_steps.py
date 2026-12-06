from __future__ import annotations
import datetime
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union
from uuid import UUID

if TYPE_CHECKING:
    from .results_get_response_steps_operator import ResultsGetResponse_steps_operator
    from .results_get_response_steps_value import ResultsGetResponse_steps_value

@dataclass
class ResultsGetResponse_steps(Parsable):
    # The captured_at property
    captured_at: Optional[datetime.datetime] = None
    # The external_id property
    external_id: Optional[str] = None
    # The finding_id property
    finding_id: Optional[UUID] = None
    # The operator property
    operator: Optional[ResultsGetResponse_steps_operator] = None
    # The pass property
    pass_: Optional[bool] = None
    # The position_key property
    position_key: Optional[str] = None
    # The step_id property
    step_id: Optional[UUID] = None
    # The step_key property
    step_key: Optional[str] = None
    # The unit property
    unit: Optional[str] = None
    # The value property
    value: Optional[ResultsGetResponse_steps_value] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> ResultsGetResponse_steps:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: ResultsGetResponse_steps
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return ResultsGetResponse_steps()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .results_get_response_steps_operator import ResultsGetResponse_steps_operator
        from .results_get_response_steps_value import ResultsGetResponse_steps_value

        from .results_get_response_steps_operator import ResultsGetResponse_steps_operator
        from .results_get_response_steps_value import ResultsGetResponse_steps_value

        fields: dict[str, Callable[[Any], None]] = {
            "captured_at": lambda n : setattr(self, 'captured_at', n.get_datetime_value()),
            "external_id": lambda n : setattr(self, 'external_id', n.get_str_value()),
            "finding_id": lambda n : setattr(self, 'finding_id', n.get_uuid_value()),
            "operator": lambda n : setattr(self, 'operator', n.get_object_value(ResultsGetResponse_steps_operator)),
            "pass": lambda n : setattr(self, 'pass_', n.get_bool_value()),
            "position_key": lambda n : setattr(self, 'position_key', n.get_str_value()),
            "step_id": lambda n : setattr(self, 'step_id', n.get_uuid_value()),
            "step_key": lambda n : setattr(self, 'step_key', n.get_str_value()),
            "unit": lambda n : setattr(self, 'unit', n.get_str_value()),
            "value": lambda n : setattr(self, 'value', n.get_object_value(ResultsGetResponse_steps_value)),
        }
        return fields
    
    def serialize(self,writer: SerializationWriter) -> None:
        """
        Serializes information the current object
        param writer: Serialization writer to use to serialize this model
        Returns: None
        """
        if writer is None:
            raise TypeError("writer cannot be null.")
        writer.write_datetime_value("captured_at", self.captured_at)
        writer.write_str_value("external_id", self.external_id)
        writer.write_uuid_value("finding_id", self.finding_id)
        writer.write_object_value("operator", self.operator)
        writer.write_bool_value("pass", self.pass_)
        writer.write_str_value("position_key", self.position_key)
        writer.write_uuid_value("step_id", self.step_id)
        writer.write_str_value("step_key", self.step_key)
        writer.write_str_value("unit", self.unit)
        writer.write_object_value("value", self.value)
    

