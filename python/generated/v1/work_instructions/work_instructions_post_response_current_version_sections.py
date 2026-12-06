from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union
from uuid import UUID

if TYPE_CHECKING:
    from .work_instructions_post_response_current_version_sections_items import WorkInstructionsPostResponse_current_version_sections_items

@dataclass
class WorkInstructionsPostResponse_current_version_sections(Parsable):
    # The description property
    description: Optional[str] = None
    # The id property
    id: Optional[UUID] = None
    # The instructional_content property
    instructional_content: Optional[str] = None
    # The items property
    items: Optional[list[WorkInstructionsPostResponse_current_version_sections_items]] = None
    # The name property
    name: Optional[str] = None
    # The position property
    position: Optional[int] = None
    # The section_key property
    section_key: Optional[str] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> WorkInstructionsPostResponse_current_version_sections:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: WorkInstructionsPostResponse_current_version_sections
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return WorkInstructionsPostResponse_current_version_sections()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .work_instructions_post_response_current_version_sections_items import WorkInstructionsPostResponse_current_version_sections_items

        from .work_instructions_post_response_current_version_sections_items import WorkInstructionsPostResponse_current_version_sections_items

        fields: dict[str, Callable[[Any], None]] = {
            "description": lambda n : setattr(self, 'description', n.get_str_value()),
            "id": lambda n : setattr(self, 'id', n.get_uuid_value()),
            "instructional_content": lambda n : setattr(self, 'instructional_content', n.get_str_value()),
            "items": lambda n : setattr(self, 'items', n.get_collection_of_object_values(WorkInstructionsPostResponse_current_version_sections_items)),
            "name": lambda n : setattr(self, 'name', n.get_str_value()),
            "position": lambda n : setattr(self, 'position', n.get_int_value()),
            "section_key": lambda n : setattr(self, 'section_key', n.get_str_value()),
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
        writer.write_uuid_value("id", self.id)
        writer.write_str_value("instructional_content", self.instructional_content)
        writer.write_collection_of_object_values("items", self.items)
        writer.write_str_value("name", self.name)
        writer.write_int_value("position", self.position)
        writer.write_str_value("section_key", self.section_key)
    

