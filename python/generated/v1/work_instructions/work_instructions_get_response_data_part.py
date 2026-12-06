from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union
from uuid import UUID

if TYPE_CHECKING:
    from .work_instructions_get_response_data_part_revision_state import WorkInstructionsGetResponse_data_part_revision_state

@dataclass
class WorkInstructionsGetResponse_data_part(Parsable):
    """
    The part and revision this work instruction is linked to through an operation; null when it is not linked to any operation.
    """
    # The part_id property
    part_id: Optional[UUID] = None
    # The part_name property
    part_name: Optional[str] = None
    # The part_number property
    part_number: Optional[str] = None
    # The revision_id property
    revision_id: Optional[UUID] = None
    # The revision_label property
    revision_label: Optional[str] = None
    # draft: editable, at most one per part; released: locked, what work orders build, at most one per part; obsolete: a former released revision, locked.
    revision_state: Optional[WorkInstructionsGetResponse_data_part_revision_state] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> WorkInstructionsGetResponse_data_part:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: WorkInstructionsGetResponse_data_part
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return WorkInstructionsGetResponse_data_part()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .work_instructions_get_response_data_part_revision_state import WorkInstructionsGetResponse_data_part_revision_state

        from .work_instructions_get_response_data_part_revision_state import WorkInstructionsGetResponse_data_part_revision_state

        fields: dict[str, Callable[[Any], None]] = {
            "part_id": lambda n : setattr(self, 'part_id', n.get_uuid_value()),
            "part_name": lambda n : setattr(self, 'part_name', n.get_str_value()),
            "part_number": lambda n : setattr(self, 'part_number', n.get_str_value()),
            "revision_id": lambda n : setattr(self, 'revision_id', n.get_uuid_value()),
            "revision_label": lambda n : setattr(self, 'revision_label', n.get_str_value()),
            "revision_state": lambda n : setattr(self, 'revision_state', n.get_enum_value(WorkInstructionsGetResponse_data_part_revision_state)),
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
        writer.write_uuid_value("part_id", self.part_id)
        writer.write_str_value("part_name", self.part_name)
        writer.write_str_value("part_number", self.part_number)
        writer.write_uuid_value("revision_id", self.revision_id)
        writer.write_str_value("revision_label", self.revision_label)
        writer.write_enum_value("revision_state", self.revision_state)
    

