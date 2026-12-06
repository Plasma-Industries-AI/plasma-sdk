from __future__ import annotations
import datetime
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union
from uuid import UUID

if TYPE_CHECKING:
    from .work_instructions_post_response_current_version_items import WorkInstructionsPostResponse_current_version_items
    from .work_instructions_post_response_current_version_sections import WorkInstructionsPostResponse_current_version_sections
    from .work_instructions_post_response_current_version_state import WorkInstructionsPostResponse_current_version_state

@dataclass
class WorkInstructionsPostResponse_current_version(Parsable):
    # The based_on_version_id property
    based_on_version_id: Optional[UUID] = None
    # The change_summary property
    change_summary: Optional[str] = None
    # The changes_flagged_for_workers property
    changes_flagged_for_workers: Optional[bool] = None
    # The content_hash property
    content_hash: Optional[str] = None
    # The created_at property
    created_at: Optional[datetime.datetime] = None
    # The description property
    description: Optional[str] = None
    # The id property
    id: Optional[UUID] = None
    # The instructional_content property
    instructional_content: Optional[str] = None
    # The is_current property
    is_current: Optional[bool] = None
    # Ordered work-instruction steps.
    items: Optional[list[WorkInstructionsPostResponse_current_version_items]] = None
    # The name property
    name: Optional[str] = None
    # The published_at property
    published_at: Optional[datetime.datetime] = None
    # The published_by_name property
    published_by_name: Optional[str] = None
    # The retired_at property
    retired_at: Optional[datetime.datetime] = None
    # The sections property
    sections: Optional[list[WorkInstructionsPostResponse_current_version_sections]] = None
    # The state property
    state: Optional[WorkInstructionsPostResponse_current_version_state] = None
    # The updated_at property
    updated_at: Optional[datetime.datetime] = None
    # The version property
    version: Optional[int] = None
    # The work_instruction_id property
    work_instruction_id: Optional[UUID] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> WorkInstructionsPostResponse_current_version:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: WorkInstructionsPostResponse_current_version
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return WorkInstructionsPostResponse_current_version()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .work_instructions_post_response_current_version_items import WorkInstructionsPostResponse_current_version_items
        from .work_instructions_post_response_current_version_sections import WorkInstructionsPostResponse_current_version_sections
        from .work_instructions_post_response_current_version_state import WorkInstructionsPostResponse_current_version_state

        from .work_instructions_post_response_current_version_items import WorkInstructionsPostResponse_current_version_items
        from .work_instructions_post_response_current_version_sections import WorkInstructionsPostResponse_current_version_sections
        from .work_instructions_post_response_current_version_state import WorkInstructionsPostResponse_current_version_state

        fields: dict[str, Callable[[Any], None]] = {
            "based_on_version_id": lambda n : setattr(self, 'based_on_version_id', n.get_uuid_value()),
            "change_summary": lambda n : setattr(self, 'change_summary', n.get_str_value()),
            "changes_flagged_for_workers": lambda n : setattr(self, 'changes_flagged_for_workers', n.get_bool_value()),
            "content_hash": lambda n : setattr(self, 'content_hash', n.get_str_value()),
            "created_at": lambda n : setattr(self, 'created_at', n.get_datetime_value()),
            "description": lambda n : setattr(self, 'description', n.get_str_value()),
            "id": lambda n : setattr(self, 'id', n.get_uuid_value()),
            "instructional_content": lambda n : setattr(self, 'instructional_content', n.get_str_value()),
            "is_current": lambda n : setattr(self, 'is_current', n.get_bool_value()),
            "items": lambda n : setattr(self, 'items', n.get_collection_of_object_values(WorkInstructionsPostResponse_current_version_items)),
            "name": lambda n : setattr(self, 'name', n.get_str_value()),
            "published_at": lambda n : setattr(self, 'published_at', n.get_datetime_value()),
            "published_by_name": lambda n : setattr(self, 'published_by_name', n.get_str_value()),
            "retired_at": lambda n : setattr(self, 'retired_at', n.get_datetime_value()),
            "sections": lambda n : setattr(self, 'sections', n.get_collection_of_object_values(WorkInstructionsPostResponse_current_version_sections)),
            "state": lambda n : setattr(self, 'state', n.get_enum_value(WorkInstructionsPostResponse_current_version_state)),
            "updated_at": lambda n : setattr(self, 'updated_at', n.get_datetime_value()),
            "version": lambda n : setattr(self, 'version', n.get_int_value()),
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
        writer.write_uuid_value("based_on_version_id", self.based_on_version_id)
        writer.write_str_value("change_summary", self.change_summary)
        writer.write_bool_value("changes_flagged_for_workers", self.changes_flagged_for_workers)
        writer.write_str_value("content_hash", self.content_hash)
        writer.write_datetime_value("created_at", self.created_at)
        writer.write_str_value("description", self.description)
        writer.write_uuid_value("id", self.id)
        writer.write_str_value("instructional_content", self.instructional_content)
        writer.write_bool_value("is_current", self.is_current)
        writer.write_collection_of_object_values("items", self.items)
        writer.write_str_value("name", self.name)
        writer.write_datetime_value("published_at", self.published_at)
        writer.write_str_value("published_by_name", self.published_by_name)
        writer.write_datetime_value("retired_at", self.retired_at)
        writer.write_collection_of_object_values("sections", self.sections)
        writer.write_enum_value("state", self.state)
        writer.write_datetime_value("updated_at", self.updated_at)
        writer.write_int_value("version", self.version)
        writer.write_uuid_value("work_instruction_id", self.work_instruction_id)
    

