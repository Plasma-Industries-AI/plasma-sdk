from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .import_jobs_post_request_body_rows_payload import ImportJobsPostRequestBody_rows_payload

@dataclass
class ImportJobsPostRequestBody_rows(Parsable):
    # The payload property
    payload: Optional[ImportJobsPostRequestBody_rows_payload] = None
    # The record_type property
    record_type: Optional[str] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> ImportJobsPostRequestBody_rows:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: ImportJobsPostRequestBody_rows
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return ImportJobsPostRequestBody_rows()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .import_jobs_post_request_body_rows_payload import ImportJobsPostRequestBody_rows_payload

        from .import_jobs_post_request_body_rows_payload import ImportJobsPostRequestBody_rows_payload

        fields: dict[str, Callable[[Any], None]] = {
            "payload": lambda n : setattr(self, 'payload', n.get_object_value(ImportJobsPostRequestBody_rows_payload)),
            "record_type": lambda n : setattr(self, 'record_type', n.get_str_value()),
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
        writer.write_object_value("payload", self.payload)
        writer.write_str_value("record_type", self.record_type)
    

