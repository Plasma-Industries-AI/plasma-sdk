from __future__ import annotations
import datetime
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union
from uuid import UUID

if TYPE_CHECKING:
    from .with_media_get_response_delivery import WithMediaGetResponse_delivery
    from .with_media_get_response_kind import WithMediaGetResponse_kind

@dataclass
class WithMediaGetResponse(Parsable):
    # The delivery property
    delivery: Optional[WithMediaGetResponse_delivery] = None
    # The expires_at property
    expires_at: Optional[datetime.datetime] = None
    # The kind property
    kind: Optional[WithMediaGetResponse_kind] = None
    # The media_id property
    media_id: Optional[UUID] = None
    # The url property
    url: Optional[str] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> WithMediaGetResponse:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: WithMediaGetResponse
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return WithMediaGetResponse()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .with_media_get_response_delivery import WithMediaGetResponse_delivery
        from .with_media_get_response_kind import WithMediaGetResponse_kind

        from .with_media_get_response_delivery import WithMediaGetResponse_delivery
        from .with_media_get_response_kind import WithMediaGetResponse_kind

        fields: dict[str, Callable[[Any], None]] = {
            "delivery": lambda n : setattr(self, 'delivery', n.get_enum_value(WithMediaGetResponse_delivery)),
            "expires_at": lambda n : setattr(self, 'expires_at', n.get_datetime_value()),
            "kind": lambda n : setattr(self, 'kind', n.get_enum_value(WithMediaGetResponse_kind)),
            "media_id": lambda n : setattr(self, 'media_id', n.get_uuid_value()),
            "url": lambda n : setattr(self, 'url', n.get_str_value()),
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
        writer.write_enum_value("delivery", self.delivery)
        writer.write_datetime_value("expires_at", self.expires_at)
        writer.write_enum_value("kind", self.kind)
        writer.write_uuid_value("media_id", self.media_id)
        writer.write_str_value("url", self.url)
    

