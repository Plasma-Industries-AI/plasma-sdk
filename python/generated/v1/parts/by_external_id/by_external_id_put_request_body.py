from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .by_external_id_put_request_body_custom_attributes import ByExternalIdPutRequestBody_custom_attributes

@dataclass
class ByExternalIdPutRequestBody(Parsable):
    # Customer-defined key/value attributes (up to 100 keys, string/number/boolean values); empty object when none.
    custom_attributes: Optional[ByExternalIdPutRequestBody_custom_attributes] = None
    # The description property
    description: Optional[str] = None
    # The name property
    name: Optional[str] = None
    # The part_number property
    part_number: Optional[str] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> ByExternalIdPutRequestBody:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: ByExternalIdPutRequestBody
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return ByExternalIdPutRequestBody()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .by_external_id_put_request_body_custom_attributes import ByExternalIdPutRequestBody_custom_attributes

        from .by_external_id_put_request_body_custom_attributes import ByExternalIdPutRequestBody_custom_attributes

        fields: dict[str, Callable[[Any], None]] = {
            "custom_attributes": lambda n : setattr(self, 'custom_attributes', n.get_object_value(ByExternalIdPutRequestBody_custom_attributes)),
            "description": lambda n : setattr(self, 'description', n.get_str_value()),
            "name": lambda n : setattr(self, 'name', n.get_str_value()),
            "part_number": lambda n : setattr(self, 'part_number', n.get_str_value()),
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
        writer.write_object_value("custom_attributes", self.custom_attributes)
        writer.write_str_value("description", self.description)
        writer.write_str_value("name", self.name)
        writer.write_str_value("part_number", self.part_number)
    

