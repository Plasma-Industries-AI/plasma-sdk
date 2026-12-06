from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union
from uuid import UUID

if TYPE_CHECKING:
    from .work_instructions5_x_x_error_positions_reason import WorkInstructions5XXError_positions_reason

@dataclass
class WorkInstructions5XXError_positions(Parsable):
    # The component_part_id property
    component_part_id: Optional[UUID] = None
    # The position property
    position: Optional[int] = None
    # missing_or_cross_org: no such part in this organization; archived: the part is archived; self: the revision's own part.
    reason: Optional[WorkInstructions5XXError_positions_reason] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> WorkInstructions5XXError_positions:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: WorkInstructions5XXError_positions
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return WorkInstructions5XXError_positions()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .work_instructions5_x_x_error_positions_reason import WorkInstructions5XXError_positions_reason

        from .work_instructions5_x_x_error_positions_reason import WorkInstructions5XXError_positions_reason

        fields: dict[str, Callable[[Any], None]] = {
            "component_part_id": lambda n : setattr(self, 'component_part_id', n.get_uuid_value()),
            "position": lambda n : setattr(self, 'position', n.get_int_value()),
            "reason": lambda n : setattr(self, 'reason', n.get_enum_value(WorkInstructions5XXError_positions_reason)),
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
        writer.write_uuid_value("component_part_id", self.component_part_id)
        writer.write_int_value("position", self.position)
        writer.write_enum_value("reason", self.reason)
    

