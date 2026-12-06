from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union
from uuid import UUID

@dataclass
class BomGetResponse_lines(Parsable):
    # True when the component part is archived; only a draft inherited from an earlier release can hold such a line, and it must be replaced before saving or releasing.
    component_archived: Optional[bool] = None
    # The component_name property
    component_name: Optional[str] = None
    # The component_part_id property
    component_part_id: Optional[UUID] = None
    # The component_part_number property
    component_part_number: Optional[str] = None
    # Regenerated on every replacement. Use position to identify a line within the BOM.
    id: Optional[UUID] = None
    # Null when none.
    notes: Optional[str] = None
    # 1-based order of the line in the BOM.
    position: Optional[int] = None
    # Positive decimal quantity with four fractional digits.
    quantity: Optional[str] = None
    # Null when none.
    reference_designator: Optional[str] = None
    # The revision_id property
    revision_id: Optional[UUID] = None
    # The unit property
    unit: Optional[str] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> BomGetResponse_lines:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: BomGetResponse_lines
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return BomGetResponse_lines()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        fields: dict[str, Callable[[Any], None]] = {
            "component_archived": lambda n : setattr(self, 'component_archived', n.get_bool_value()),
            "component_name": lambda n : setattr(self, 'component_name', n.get_str_value()),
            "component_part_id": lambda n : setattr(self, 'component_part_id', n.get_uuid_value()),
            "component_part_number": lambda n : setattr(self, 'component_part_number', n.get_str_value()),
            "id": lambda n : setattr(self, 'id', n.get_uuid_value()),
            "notes": lambda n : setattr(self, 'notes', n.get_str_value()),
            "position": lambda n : setattr(self, 'position', n.get_int_value()),
            "quantity": lambda n : setattr(self, 'quantity', n.get_str_value()),
            "reference_designator": lambda n : setattr(self, 'reference_designator', n.get_str_value()),
            "revision_id": lambda n : setattr(self, 'revision_id', n.get_uuid_value()),
            "unit": lambda n : setattr(self, 'unit', n.get_str_value()),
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
        writer.write_bool_value("component_archived", self.component_archived)
        writer.write_str_value("component_name", self.component_name)
        writer.write_uuid_value("component_part_id", self.component_part_id)
        writer.write_str_value("component_part_number", self.component_part_number)
        writer.write_uuid_value("id", self.id)
        writer.write_str_value("notes", self.notes)
        writer.write_int_value("position", self.position)
        writer.write_str_value("quantity", self.quantity)
        writer.write_str_value("reference_designator", self.reference_designator)
        writer.write_uuid_value("revision_id", self.revision_id)
        writer.write_str_value("unit", self.unit)
    

