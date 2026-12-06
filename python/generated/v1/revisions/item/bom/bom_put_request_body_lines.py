from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union
from uuid import UUID

@dataclass
class BomPutRequestBody_lines(Parsable):
    # Opaque part identifier in the caller's source system, up to 512 Unicode code points.
    component_part_external_id: Optional[str] = None
    # The component_part_id property
    component_part_id: Optional[UUID] = None
    # Blank or absent means none.
    notes: Optional[str] = None
    # Positive decimal string with up to eight integer and four fractional digits.
    quantity: Optional[str] = None
    # Blank or absent means none.
    reference_designator: Optional[str] = None
    # Unit of measure; blank or absent means `ea`.
    unit: Optional[str] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> BomPutRequestBody_lines:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: BomPutRequestBody_lines
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return BomPutRequestBody_lines()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        fields: dict[str, Callable[[Any], None]] = {
            "component_part_external_id": lambda n : setattr(self, 'component_part_external_id', n.get_str_value()),
            "component_part_id": lambda n : setattr(self, 'component_part_id', n.get_uuid_value()),
            "notes": lambda n : setattr(self, 'notes', n.get_str_value()),
            "quantity": lambda n : setattr(self, 'quantity', n.get_str_value()),
            "reference_designator": lambda n : setattr(self, 'reference_designator', n.get_str_value()),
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
        writer.write_str_value("component_part_external_id", self.component_part_external_id)
        writer.write_uuid_value("component_part_id", self.component_part_id)
        writer.write_str_value("notes", self.notes)
        writer.write_str_value("quantity", self.quantity)
        writer.write_str_value("reference_designator", self.reference_designator)
        writer.write_str_value("unit", self.unit)
    

