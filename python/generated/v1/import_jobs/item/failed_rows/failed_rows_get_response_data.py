from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

@dataclass
class FailedRowsGetResponse_data(Parsable):
    # The error_code property
    error_code: Optional[str] = None
    # The error_detail property
    error_detail: Optional[str] = None
    # The position property
    position: Optional[int] = None
    # The record_type property
    record_type: Optional[str] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> FailedRowsGetResponse_data:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: FailedRowsGetResponse_data
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return FailedRowsGetResponse_data()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        fields: dict[str, Callable[[Any], None]] = {
            "error_code": lambda n : setattr(self, 'error_code', n.get_str_value()),
            "error_detail": lambda n : setattr(self, 'error_detail', n.get_str_value()),
            "position": lambda n : setattr(self, 'position', n.get_int_value()),
            "record_type": lambda n : setattr(self, 'record_type', n.get_str_value()),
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
        writer.write_str_value("error_code", self.error_code)
        writer.write_str_value("error_detail", self.error_detail)
        writer.write_int_value("position", self.position)
        writer.write_str_value("record_type", self.record_type)
    

