from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union
from uuid import UUID

@dataclass
class OrderPutResponse_operations_work_instruction(Parsable):
    # Latest published version number, or null when none exists.
    current_version_number: Optional[int] = None
    # Latest draft version number, or null when none exists.
    draft_version_number: Optional[int] = None
    # The name property
    name: Optional[str] = None
    # The work_instruction_id property
    work_instruction_id: Optional[UUID] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> OrderPutResponse_operations_work_instruction:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: OrderPutResponse_operations_work_instruction
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return OrderPutResponse_operations_work_instruction()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        fields: dict[str, Callable[[Any], None]] = {
            "current_version_number": lambda n : setattr(self, 'current_version_number', n.get_int_value()),
            "draft_version_number": lambda n : setattr(self, 'draft_version_number', n.get_int_value()),
            "name": lambda n : setattr(self, 'name', n.get_str_value()),
            "work_instruction_id": lambda n : setattr(self, 'work_instruction_id', n.get_uuid_value()),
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
        writer.write_int_value("current_version_number", self.current_version_number)
        writer.write_int_value("draft_version_number", self.draft_version_number)
        writer.write_str_value("name", self.name)
        writer.write_uuid_value("work_instruction_id", self.work_instruction_id)
    

