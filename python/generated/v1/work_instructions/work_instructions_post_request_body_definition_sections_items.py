from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .work_instructions_post_request_body_definition_sections_items_fields import WorkInstructionsPostRequestBody_definition_sections_items_fields

@dataclass
class WorkInstructionsPostRequestBody_definition_sections_items(Parsable):
    # The required property
    required: Optional[bool] = False
    # The description property
    description: Optional[str] = None
    # The fields property
    fields: Optional[list[WorkInstructionsPostRequestBody_definition_sections_items_fields]] = None
    # The instructional_content property
    instructional_content: Optional[str] = None
    # The item_key property
    item_key: Optional[str] = None
    # The name property
    name: Optional[str] = None
    # The standard property
    standard: Optional[float] = None
    # The standard_unit property
    standard_unit: Optional[str] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> WorkInstructionsPostRequestBody_definition_sections_items:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: WorkInstructionsPostRequestBody_definition_sections_items
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return WorkInstructionsPostRequestBody_definition_sections_items()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .work_instructions_post_request_body_definition_sections_items_fields import WorkInstructionsPostRequestBody_definition_sections_items_fields

        from .work_instructions_post_request_body_definition_sections_items_fields import WorkInstructionsPostRequestBody_definition_sections_items_fields

        fields: dict[str, Callable[[Any], None]] = {
            "description": lambda n : setattr(self, 'description', n.get_str_value()),
            "fields": lambda n : setattr(self, 'fields', n.get_collection_of_object_values(WorkInstructionsPostRequestBody_definition_sections_items_fields)),
            "instructional_content": lambda n : setattr(self, 'instructional_content', n.get_str_value()),
            "item_key": lambda n : setattr(self, 'item_key', n.get_str_value()),
            "name": lambda n : setattr(self, 'name', n.get_str_value()),
            "required": lambda n : setattr(self, 'required', n.get_bool_value()),
            "standard": lambda n : setattr(self, 'standard', n.get_float_value()),
            "standard_unit": lambda n : setattr(self, 'standard_unit', n.get_str_value()),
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
        writer.write_str_value("description", self.description)
        writer.write_collection_of_object_values("fields", self.fields)
        writer.write_str_value("instructional_content", self.instructional_content)
        writer.write_str_value("item_key", self.item_key)
        writer.write_str_value("name", self.name)
        writer.write_bool_value("required", self.required)
        writer.write_float_value("standard", self.standard)
        writer.write_str_value("standard_unit", self.standard_unit)
    

