from __future__ import annotations
import datetime
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union
from uuid import UUID

if TYPE_CHECKING:
    from .download_get_response_content_disposition import DownloadGetResponse_content_disposition
    from .download_get_response_media_type import DownloadGetResponse_media_type

@dataclass
class DownloadGetResponse(Parsable):
    # The attachment_id property
    attachment_id: Optional[UUID] = None
    # The content_disposition property
    content_disposition: Optional[DownloadGetResponse_content_disposition] = None
    # The download_url property
    download_url: Optional[str] = None
    # The expires_at property
    expires_at: Optional[datetime.datetime] = None
    # The filename property
    filename: Optional[str] = None
    # The media_type property
    media_type: Optional[DownloadGetResponse_media_type] = None
    # The size_bytes property
    size_bytes: Optional[int] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> DownloadGetResponse:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: DownloadGetResponse
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return DownloadGetResponse()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .download_get_response_content_disposition import DownloadGetResponse_content_disposition
        from .download_get_response_media_type import DownloadGetResponse_media_type

        from .download_get_response_content_disposition import DownloadGetResponse_content_disposition
        from .download_get_response_media_type import DownloadGetResponse_media_type

        fields: dict[str, Callable[[Any], None]] = {
            "attachment_id": lambda n : setattr(self, 'attachment_id', n.get_uuid_value()),
            "content_disposition": lambda n : setattr(self, 'content_disposition', n.get_enum_value(DownloadGetResponse_content_disposition)),
            "download_url": lambda n : setattr(self, 'download_url', n.get_str_value()),
            "expires_at": lambda n : setattr(self, 'expires_at', n.get_datetime_value()),
            "filename": lambda n : setattr(self, 'filename', n.get_str_value()),
            "media_type": lambda n : setattr(self, 'media_type', n.get_enum_value(DownloadGetResponse_media_type)),
            "size_bytes": lambda n : setattr(self, 'size_bytes', n.get_int_value()),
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
        writer.write_enum_value("content_disposition", self.content_disposition)
        writer.write_str_value("download_url", self.download_url)
        writer.write_datetime_value("expires_at", self.expires_at)
        writer.write_str_value("filename", self.filename)
        writer.write_enum_value("media_type", self.media_type)
        writer.write_int_value("size_bytes", self.size_bytes)
    

