from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .presign_post_request_body_media_type import PresignPostRequestBody_media_type

@dataclass
class PresignPostRequestBody(Parsable):
    # The filename property
    filename: Optional[str] = None
    # The media_type property
    media_type: Optional[PresignPostRequestBody_media_type] = None
    # The position property
    position: Optional[int] = None
    # The size_bytes property
    size_bytes: Optional[int] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> PresignPostRequestBody:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: PresignPostRequestBody
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return PresignPostRequestBody()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .presign_post_request_body_media_type import PresignPostRequestBody_media_type

        from .presign_post_request_body_media_type import PresignPostRequestBody_media_type

        fields: dict[str, Callable[[Any], None]] = {
            "filename": lambda n : setattr(self, 'filename', n.get_str_value()),
            "media_type": lambda n : setattr(self, 'media_type', n.get_enum_value(PresignPostRequestBody_media_type)),
            "position": lambda n : setattr(self, 'position', n.get_int_value()),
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
        writer.write_str_value("filename", self.filename)
        writer.write_enum_value("media_type", self.media_type)
        writer.write_int_value("position", self.position)
        writer.write_int_value("size_bytes", self.size_bytes)
    

