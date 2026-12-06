from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .patch_request_body_custom_attributes import PatchRequestBody_custom_attributes
    from .patch_request_body_items import PatchRequestBody_items
    from .patch_request_body_sections import PatchRequestBody_sections

@dataclass
class PatchRequestBody(Parsable):
    # Customer-defined key/value attributes (up to 100 keys, string/number/boolean values); empty object when none.
    custom_attributes: Optional[PatchRequestBody_custom_attributes] = None
    # The description property
    description: Optional[str] = None
    # The instructional_content property
    instructional_content: Optional[str] = None
    # The items property
    items: Optional[list[PatchRequestBody_items]] = None
    # The name property
    name: Optional[str] = None
    # The sections property
    sections: Optional[list[PatchRequestBody_sections]] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> PatchRequestBody:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: PatchRequestBody
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return PatchRequestBody()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .patch_request_body_custom_attributes import PatchRequestBody_custom_attributes
        from .patch_request_body_items import PatchRequestBody_items
        from .patch_request_body_sections import PatchRequestBody_sections

        from .patch_request_body_custom_attributes import PatchRequestBody_custom_attributes
        from .patch_request_body_items import PatchRequestBody_items
        from .patch_request_body_sections import PatchRequestBody_sections

        fields: dict[str, Callable[[Any], None]] = {
            "custom_attributes": lambda n : setattr(self, 'custom_attributes', n.get_object_value(PatchRequestBody_custom_attributes)),
            "description": lambda n : setattr(self, 'description', n.get_str_value()),
            "instructional_content": lambda n : setattr(self, 'instructional_content', n.get_str_value()),
            "items": lambda n : setattr(self, 'items', n.get_collection_of_object_values(PatchRequestBody_items)),
            "name": lambda n : setattr(self, 'name', n.get_str_value()),
            "sections": lambda n : setattr(self, 'sections', n.get_collection_of_object_values(PatchRequestBody_sections)),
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
        writer.write_str_value("instructional_content", self.instructional_content)
        writer.write_collection_of_object_values("items", self.items)
        writer.write_str_value("name", self.name)
        writer.write_collection_of_object_values("sections", self.sections)
    

