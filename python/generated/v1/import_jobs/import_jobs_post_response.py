from __future__ import annotations
import datetime
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union
from uuid import UUID

if TYPE_CHECKING:
    from .import_jobs_post_response_kind import ImportJobsPostResponse_kind
    from .import_jobs_post_response_status import ImportJobsPostResponse_status

@dataclass
class ImportJobsPostResponse(Parsable):
    # The created_at property
    created_at: Optional[datetime.datetime] = None
    # The dry_run property
    dry_run: Optional[bool] = None
    # The failed_count property
    failed_count: Optional[int] = None
    # The finished_at property
    finished_at: Optional[datetime.datetime] = None
    # The id property
    id: Optional[UUID] = None
    # The kind property
    kind: Optional[ImportJobsPostResponse_kind] = None
    # The pending_count property
    pending_count: Optional[int] = None
    # The started_at property
    started_at: Optional[datetime.datetime] = None
    # The status property
    status: Optional[ImportJobsPostResponse_status] = None
    # The status_reason property
    status_reason: Optional[str] = None
    # The succeeded_count property
    succeeded_count: Optional[int] = None
    # The total_count property
    total_count: Optional[int] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> ImportJobsPostResponse:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: ImportJobsPostResponse
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return ImportJobsPostResponse()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .import_jobs_post_response_kind import ImportJobsPostResponse_kind
        from .import_jobs_post_response_status import ImportJobsPostResponse_status

        from .import_jobs_post_response_kind import ImportJobsPostResponse_kind
        from .import_jobs_post_response_status import ImportJobsPostResponse_status

        fields: dict[str, Callable[[Any], None]] = {
            "created_at": lambda n : setattr(self, 'created_at', n.get_datetime_value()),
            "dry_run": lambda n : setattr(self, 'dry_run', n.get_bool_value()),
            "failed_count": lambda n : setattr(self, 'failed_count', n.get_int_value()),
            "finished_at": lambda n : setattr(self, 'finished_at', n.get_datetime_value()),
            "id": lambda n : setattr(self, 'id', n.get_uuid_value()),
            "kind": lambda n : setattr(self, 'kind', n.get_enum_value(ImportJobsPostResponse_kind)),
            "pending_count": lambda n : setattr(self, 'pending_count', n.get_int_value()),
            "started_at": lambda n : setattr(self, 'started_at', n.get_datetime_value()),
            "status": lambda n : setattr(self, 'status', n.get_enum_value(ImportJobsPostResponse_status)),
            "status_reason": lambda n : setattr(self, 'status_reason', n.get_str_value()),
            "succeeded_count": lambda n : setattr(self, 'succeeded_count', n.get_int_value()),
            "total_count": lambda n : setattr(self, 'total_count', n.get_int_value()),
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
        writer.write_datetime_value("created_at", self.created_at)
        writer.write_bool_value("dry_run", self.dry_run)
        writer.write_int_value("failed_count", self.failed_count)
        writer.write_datetime_value("finished_at", self.finished_at)
        writer.write_uuid_value("id", self.id)
        writer.write_enum_value("kind", self.kind)
        writer.write_int_value("pending_count", self.pending_count)
        writer.write_datetime_value("started_at", self.started_at)
        writer.write_enum_value("status", self.status)
        writer.write_str_value("status_reason", self.status_reason)
        writer.write_int_value("succeeded_count", self.succeeded_count)
        writer.write_int_value("total_count", self.total_count)
    

