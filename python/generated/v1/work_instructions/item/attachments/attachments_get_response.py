from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .attachments_get_response_attachments import AttachmentsGetResponse_attachments

@dataclass
class AttachmentsGetResponse(Parsable):
    # The attachments property
    attachments: Optional[list[AttachmentsGetResponse_attachments]] = None
    # The can_edit property
    can_edit: Optional[bool] = None
    # The owner_source_name property
    owner_source_name: Optional[str] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> AttachmentsGetResponse:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: AttachmentsGetResponse
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return AttachmentsGetResponse()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .attachments_get_response_attachments import AttachmentsGetResponse_attachments

        from .attachments_get_response_attachments import AttachmentsGetResponse_attachments

        fields: dict[str, Callable[[Any], None]] = {
            "attachments": lambda n : setattr(self, 'attachments', n.get_collection_of_object_values(AttachmentsGetResponse_attachments)),
            "can_edit": lambda n : setattr(self, 'can_edit', n.get_bool_value()),
            "owner_source_name": lambda n : setattr(self, 'owner_source_name', n.get_str_value()),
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
        writer.write_collection_of_object_values("attachments", self.attachments)
        writer.write_bool_value("can_edit", self.can_edit)
        writer.write_str_value("owner_source_name", self.owner_source_name)
    

