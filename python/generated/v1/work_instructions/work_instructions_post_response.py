from __future__ import annotations
import datetime
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union
from uuid import UUID

if TYPE_CHECKING:
    from .work_instructions_post_response_current_version import WorkInstructionsPostResponse_current_version
    from .work_instructions_post_response_custom_attributes import WorkInstructionsPostResponse_custom_attributes
    from .work_instructions_post_response_external_ids import WorkInstructionsPostResponse_external_ids
    from .work_instructions_post_response_owners import WorkInstructionsPostResponse_owners
    from .work_instructions_post_response_part import WorkInstructionsPostResponse_part

@dataclass
class WorkInstructionsPostResponse(Parsable):
    # The archived_at property
    archived_at: Optional[datetime.datetime] = None
    # True when the caller may edit this record under its current state, role, and ownership policy.
    can_edit: Optional[bool] = None
    # The created_at property
    created_at: Optional[datetime.datetime] = None
    # The current_version property
    current_version: Optional[WorkInstructionsPostResponse_current_version] = None
    # The current_version_id property
    current_version_id: Optional[UUID] = None
    # Customer-defined key/value attributes (up to 100 keys, string/number/boolean values); empty object when none.
    custom_attributes: Optional[WorkInstructionsPostResponse_custom_attributes] = None
    # The description property
    description: Optional[str] = None
    # External system identifiers mapped to this record; empty array when none.
    external_ids: Optional[list[WorkInstructionsPostResponse_external_ids]] = None
    # The id property
    id: Optional[UUID] = None
    # The instructional_content property
    instructional_content: Optional[str] = None
    # The key property
    key: Optional[str] = None
    # The last_published_at property
    last_published_at: Optional[datetime.datetime] = None
    # The name property
    name: Optional[str] = None
    # Display name of the owning external source system; null when Plasma owns the record.
    owner_source_name: Optional[str] = None
    # Owners of the work instruction (all versions), ordered by name with unnamed members last; empty when it has none.
    owners: Optional[list[WorkInstructionsPostResponse_owners]] = None
    # The part and revision this work instruction is linked to through an operation; null when it is not linked to any operation.
    part: Optional[WorkInstructionsPostResponse_part] = None
    # Owning external source system UUID; null when Plasma owns the record.
    source_system_id: Optional[UUID] = None
    # Microsecond UTC time of the last change to the work instruction row; the ETag and updated_since use the same value.
    updated_at: Optional[datetime.datetime] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> WorkInstructionsPostResponse:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: WorkInstructionsPostResponse
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return WorkInstructionsPostResponse()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .work_instructions_post_response_current_version import WorkInstructionsPostResponse_current_version
        from .work_instructions_post_response_custom_attributes import WorkInstructionsPostResponse_custom_attributes
        from .work_instructions_post_response_external_ids import WorkInstructionsPostResponse_external_ids
        from .work_instructions_post_response_owners import WorkInstructionsPostResponse_owners
        from .work_instructions_post_response_part import WorkInstructionsPostResponse_part

        from .work_instructions_post_response_current_version import WorkInstructionsPostResponse_current_version
        from .work_instructions_post_response_custom_attributes import WorkInstructionsPostResponse_custom_attributes
        from .work_instructions_post_response_external_ids import WorkInstructionsPostResponse_external_ids
        from .work_instructions_post_response_owners import WorkInstructionsPostResponse_owners
        from .work_instructions_post_response_part import WorkInstructionsPostResponse_part

        fields: dict[str, Callable[[Any], None]] = {
            "archived_at": lambda n : setattr(self, 'archived_at', n.get_datetime_value()),
            "can_edit": lambda n : setattr(self, 'can_edit', n.get_bool_value()),
            "created_at": lambda n : setattr(self, 'created_at', n.get_datetime_value()),
            "current_version": lambda n : setattr(self, 'current_version', n.get_object_value(WorkInstructionsPostResponse_current_version)),
            "current_version_id": lambda n : setattr(self, 'current_version_id', n.get_uuid_value()),
            "custom_attributes": lambda n : setattr(self, 'custom_attributes', n.get_object_value(WorkInstructionsPostResponse_custom_attributes)),
            "description": lambda n : setattr(self, 'description', n.get_str_value()),
            "external_ids": lambda n : setattr(self, 'external_ids', n.get_collection_of_object_values(WorkInstructionsPostResponse_external_ids)),
            "id": lambda n : setattr(self, 'id', n.get_uuid_value()),
            "instructional_content": lambda n : setattr(self, 'instructional_content', n.get_str_value()),
            "key": lambda n : setattr(self, 'key', n.get_str_value()),
            "last_published_at": lambda n : setattr(self, 'last_published_at', n.get_datetime_value()),
            "name": lambda n : setattr(self, 'name', n.get_str_value()),
            "owner_source_name": lambda n : setattr(self, 'owner_source_name', n.get_str_value()),
            "owners": lambda n : setattr(self, 'owners', n.get_collection_of_object_values(WorkInstructionsPostResponse_owners)),
            "part": lambda n : setattr(self, 'part', n.get_object_value(WorkInstructionsPostResponse_part)),
            "source_system_id": lambda n : setattr(self, 'source_system_id', n.get_uuid_value()),
            "updated_at": lambda n : setattr(self, 'updated_at', n.get_datetime_value()),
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
        writer.write_datetime_value("archived_at", self.archived_at)
        writer.write_bool_value("can_edit", self.can_edit)
        writer.write_datetime_value("created_at", self.created_at)
        writer.write_object_value("current_version", self.current_version)
        writer.write_uuid_value("current_version_id", self.current_version_id)
        writer.write_object_value("custom_attributes", self.custom_attributes)
        writer.write_str_value("description", self.description)
        writer.write_collection_of_object_values("external_ids", self.external_ids)
        writer.write_uuid_value("id", self.id)
        writer.write_str_value("instructional_content", self.instructional_content)
        writer.write_str_value("key", self.key)
        writer.write_datetime_value("last_published_at", self.last_published_at)
        writer.write_str_value("name", self.name)
        writer.write_str_value("owner_source_name", self.owner_source_name)
        writer.write_collection_of_object_values("owners", self.owners)
        writer.write_object_value("part", self.part)
        writer.write_uuid_value("source_system_id", self.source_system_id)
        writer.write_datetime_value("updated_at", self.updated_at)
    

