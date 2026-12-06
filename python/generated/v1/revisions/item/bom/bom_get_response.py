from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union
from uuid import UUID

if TYPE_CHECKING:
    from .bom_get_response_lines import BomGetResponse_lines

@dataclass
class BomGetResponse(Parsable):
    # The lines property
    lines: Optional[list[BomGetResponse_lines]] = None
    # The revision_id property
    revision_id: Optional[UUID] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> BomGetResponse:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: BomGetResponse
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return BomGetResponse()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .bom_get_response_lines import BomGetResponse_lines

        from .bom_get_response_lines import BomGetResponse_lines

        fields: dict[str, Callable[[Any], None]] = {
            "lines": lambda n : setattr(self, 'lines', n.get_collection_of_object_values(BomGetResponse_lines)),
            "revision_id": lambda n : setattr(self, 'revision_id', n.get_uuid_value()),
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
        writer.write_collection_of_object_values("lines", self.lines)
        writer.write_uuid_value("revision_id", self.revision_id)
    

