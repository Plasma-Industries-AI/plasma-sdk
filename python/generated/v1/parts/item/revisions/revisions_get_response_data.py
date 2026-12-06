from __future__ import annotations
import datetime
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union
from uuid import UUID

if TYPE_CHECKING:
    from .revisions_get_response_data_custom_attributes import RevisionsGetResponse_data_custom_attributes
    from .revisions_get_response_data_external_ids import RevisionsGetResponse_data_external_ids
    from .revisions_get_response_data_external_release import RevisionsGetResponse_data_external_release
    from .revisions_get_response_data_release_source import RevisionsGetResponse_data_release_source
    from .revisions_get_response_data_signature import RevisionsGetResponse_data_signature
    from .revisions_get_response_data_state import RevisionsGetResponse_data_state

@dataclass
class RevisionsGetResponse_data(Parsable):
    # Prior revision this draft was copied from; null for the part's first revision.
    based_on_revision_id: Optional[UUID] = None
    # Label of based_on_revision_id when live; null for the first revision.
    based_on_revision_label: Optional[str] = None
    # True when this revision is a draft under an active (non-archived) part, the caller holds the revisions:write scope and org edit-work-instructions role, and part ownership permits the write. Ownership and archive components come from the parent part and sit outside part_revisions.updated_at.
    can_edit: Optional[bool] = None
    # The created_at property
    created_at: Optional[datetime.datetime] = None
    # Customer-defined key/value attributes (up to 100 keys, string/number/boolean values); empty object when none.
    custom_attributes: Optional[RevisionsGetResponse_data_custom_attributes] = None
    # External approver string; null when release_source is plasma.
    external_approved_by: Optional[str] = None
    # External system identifiers mapped to this revision; empty array when none. Linked rows and source_system_name sit outside part_revisions.updated_at.
    external_ids: Optional[list[RevisionsGetResponse_data_external_ids]] = None
    # Structured external release metadata; null when release_source is plasma.
    external_release: Optional[RevisionsGetResponse_data_external_release] = None
    # UTC external release timestamp; null when release_source is plasma.
    external_released_at: Optional[datetime.datetime] = None
    # The id property
    id: Optional[UUID] = None
    # The label property
    label: Optional[str] = None
    # Count of live operations on this revision's plan.
    operation_count: Optional[int] = None
    # Display name of the parent part's owning external source system; null when Plasma owns it. Outside part_revisions.updated_at; sync ownership changes via GET /v1/parts?updated_since=.
    owner_source_name: Optional[str] = None
    # The part_id property
    part_id: Optional[UUID] = None
    # Origin of the release: plasma for a Plasma release, external for a mirrored external release.
    release_source: Optional[RevisionsGetResponse_data_release_source] = None
    # UTC timestamp when release was recorded in Plasma; null while draft.
    released_at: Optional[datetime.datetime] = None
    # Display name of the member who recorded the release, "Former member" when unavailable, or null while draft. Joined from users and outside part_revisions.updated_at.
    released_by_name: Optional[str] = None
    # Electronic signature for a signed Plasma release; null for drafts, external releases, or pre-signature releases.
    signature: Optional[RevisionsGetResponse_data_signature] = None
    # Owning external source system UUID inherited from the parent part; null when Plasma owns it. Outside part_revisions.updated_at; sync ownership changes via GET /v1/parts?updated_since=.
    source_system_id: Optional[UUID] = None
    # draft: editable, at most one per part; released: locked, what work orders build, at most one per part; obsolete: a former released revision, locked.
    state: Optional[RevisionsGetResponse_data_state] = None
    # UTC timestamp stamped on part_revisions and child BOM/plan/operation/work-instruction-link writes. Backs updated_since and ETag; parent-part ownership fields, external_ids, and joined display names are outside this watermark.
    updated_at: Optional[datetime.datetime] = None
    # Count of live operations on this revision's plan with a linked work instruction.
    work_instruction_count: Optional[int] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> RevisionsGetResponse_data:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: RevisionsGetResponse_data
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return RevisionsGetResponse_data()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .revisions_get_response_data_custom_attributes import RevisionsGetResponse_data_custom_attributes
        from .revisions_get_response_data_external_ids import RevisionsGetResponse_data_external_ids
        from .revisions_get_response_data_external_release import RevisionsGetResponse_data_external_release
        from .revisions_get_response_data_release_source import RevisionsGetResponse_data_release_source
        from .revisions_get_response_data_signature import RevisionsGetResponse_data_signature
        from .revisions_get_response_data_state import RevisionsGetResponse_data_state

        from .revisions_get_response_data_custom_attributes import RevisionsGetResponse_data_custom_attributes
        from .revisions_get_response_data_external_ids import RevisionsGetResponse_data_external_ids
        from .revisions_get_response_data_external_release import RevisionsGetResponse_data_external_release
        from .revisions_get_response_data_release_source import RevisionsGetResponse_data_release_source
        from .revisions_get_response_data_signature import RevisionsGetResponse_data_signature
        from .revisions_get_response_data_state import RevisionsGetResponse_data_state

        fields: dict[str, Callable[[Any], None]] = {
            "based_on_revision_id": lambda n : setattr(self, 'based_on_revision_id', n.get_uuid_value()),
            "based_on_revision_label": lambda n : setattr(self, 'based_on_revision_label', n.get_str_value()),
            "can_edit": lambda n : setattr(self, 'can_edit', n.get_bool_value()),
            "created_at": lambda n : setattr(self, 'created_at', n.get_datetime_value()),
            "custom_attributes": lambda n : setattr(self, 'custom_attributes', n.get_object_value(RevisionsGetResponse_data_custom_attributes)),
            "external_approved_by": lambda n : setattr(self, 'external_approved_by', n.get_str_value()),
            "external_ids": lambda n : setattr(self, 'external_ids', n.get_collection_of_object_values(RevisionsGetResponse_data_external_ids)),
            "external_release": lambda n : setattr(self, 'external_release', n.get_object_value(RevisionsGetResponse_data_external_release)),
            "external_released_at": lambda n : setattr(self, 'external_released_at', n.get_datetime_value()),
            "id": lambda n : setattr(self, 'id', n.get_uuid_value()),
            "label": lambda n : setattr(self, 'label', n.get_str_value()),
            "operation_count": lambda n : setattr(self, 'operation_count', n.get_int_value()),
            "owner_source_name": lambda n : setattr(self, 'owner_source_name', n.get_str_value()),
            "part_id": lambda n : setattr(self, 'part_id', n.get_uuid_value()),
            "release_source": lambda n : setattr(self, 'release_source', n.get_enum_value(RevisionsGetResponse_data_release_source)),
            "released_at": lambda n : setattr(self, 'released_at', n.get_datetime_value()),
            "released_by_name": lambda n : setattr(self, 'released_by_name', n.get_str_value()),
            "signature": lambda n : setattr(self, 'signature', n.get_object_value(RevisionsGetResponse_data_signature)),
            "source_system_id": lambda n : setattr(self, 'source_system_id', n.get_uuid_value()),
            "state": lambda n : setattr(self, 'state', n.get_enum_value(RevisionsGetResponse_data_state)),
            "updated_at": lambda n : setattr(self, 'updated_at', n.get_datetime_value()),
            "work_instruction_count": lambda n : setattr(self, 'work_instruction_count', n.get_int_value()),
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
        writer.write_uuid_value("based_on_revision_id", self.based_on_revision_id)
        writer.write_str_value("based_on_revision_label", self.based_on_revision_label)
        writer.write_bool_value("can_edit", self.can_edit)
        writer.write_datetime_value("created_at", self.created_at)
        writer.write_object_value("custom_attributes", self.custom_attributes)
        writer.write_str_value("external_approved_by", self.external_approved_by)
        writer.write_collection_of_object_values("external_ids", self.external_ids)
        writer.write_object_value("external_release", self.external_release)
        writer.write_datetime_value("external_released_at", self.external_released_at)
        writer.write_uuid_value("id", self.id)
        writer.write_str_value("label", self.label)
        writer.write_int_value("operation_count", self.operation_count)
        writer.write_str_value("owner_source_name", self.owner_source_name)
        writer.write_uuid_value("part_id", self.part_id)
        writer.write_enum_value("release_source", self.release_source)
        writer.write_datetime_value("released_at", self.released_at)
        writer.write_str_value("released_by_name", self.released_by_name)
        writer.write_object_value("signature", self.signature)
        writer.write_uuid_value("source_system_id", self.source_system_id)
        writer.write_enum_value("state", self.state)
        writer.write_datetime_value("updated_at", self.updated_at)
        writer.write_int_value("work_instruction_count", self.work_instruction_count)
    

