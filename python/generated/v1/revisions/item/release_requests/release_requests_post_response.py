from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union
from uuid import UUID

if TYPE_CHECKING:
    from .release_requests_post_response_status import ReleaseRequestsPostResponse_status

@dataclass
class ReleaseRequestsPostResponse(Parsable):
    # The id property
    id: Optional[UUID] = None
    # The signing_url property
    signing_url: Optional[str] = None
    # The status property
    status: Optional[ReleaseRequestsPostResponse_status] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> ReleaseRequestsPostResponse:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: ReleaseRequestsPostResponse
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return ReleaseRequestsPostResponse()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .release_requests_post_response_status import ReleaseRequestsPostResponse_status

        from .release_requests_post_response_status import ReleaseRequestsPostResponse_status

        fields: dict[str, Callable[[Any], None]] = {
            "id": lambda n : setattr(self, 'id', n.get_uuid_value()),
            "signing_url": lambda n : setattr(self, 'signing_url', n.get_str_value()),
            "status": lambda n : setattr(self, 'status', n.get_enum_value(ReleaseRequestsPostResponse_status)),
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
        writer.write_uuid_value("id", self.id)
        writer.write_str_value("signing_url", self.signing_url)
        writer.write_enum_value("status", self.status)
    

