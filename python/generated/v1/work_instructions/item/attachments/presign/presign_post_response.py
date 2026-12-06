from __future__ import annotations
import datetime
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union
from uuid import UUID

if TYPE_CHECKING:
    from .presign_post_response_method import PresignPostResponse_method
    from .presign_post_response_required_headers import PresignPostResponse_required_headers

@dataclass
class PresignPostResponse(Parsable):
    # The attachment_id property
    attachment_id: Optional[UUID] = None
    # The expires_at property
    expires_at: Optional[datetime.datetime] = None
    # The method property
    method: Optional[PresignPostResponse_method] = None
    # The required_headers property
    required_headers: Optional[PresignPostResponse_required_headers] = None
    # The storage_key property
    storage_key: Optional[str] = None
    # The upload_url property
    upload_url: Optional[str] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> PresignPostResponse:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: PresignPostResponse
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return PresignPostResponse()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .presign_post_response_method import PresignPostResponse_method
        from .presign_post_response_required_headers import PresignPostResponse_required_headers

        from .presign_post_response_method import PresignPostResponse_method
        from .presign_post_response_required_headers import PresignPostResponse_required_headers

        fields: dict[str, Callable[[Any], None]] = {
            "attachment_id": lambda n : setattr(self, 'attachment_id', n.get_uuid_value()),
            "expires_at": lambda n : setattr(self, 'expires_at', n.get_datetime_value()),
            "method": lambda n : setattr(self, 'method', n.get_enum_value(PresignPostResponse_method)),
            "required_headers": lambda n : setattr(self, 'required_headers', n.get_object_value(PresignPostResponse_required_headers)),
            "storage_key": lambda n : setattr(self, 'storage_key', n.get_str_value()),
            "upload_url": lambda n : setattr(self, 'upload_url', n.get_str_value()),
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
        writer.write_uuid_value("attachment_id", self.attachment_id)
        writer.write_datetime_value("expires_at", self.expires_at)
        writer.write_enum_value("method", self.method)
        writer.write_object_value("required_headers", self.required_headers)
        writer.write_str_value("storage_key", self.storage_key)
        writer.write_str_value("upload_url", self.upload_url)
    

