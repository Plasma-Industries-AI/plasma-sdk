from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .bom_put_request_body_lines import BomPutRequestBody_lines

@dataclass
class BomPutRequestBody(Parsable):
    # The complete BOM in position order. An empty array clears the BOM.
    lines: Optional[list[BomPutRequestBody_lines]] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> BomPutRequestBody:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: BomPutRequestBody
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return BomPutRequestBody()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .bom_put_request_body_lines import BomPutRequestBody_lines

        from .bom_put_request_body_lines import BomPutRequestBody_lines

        fields: dict[str, Callable[[Any], None]] = {
            "lines": lambda n : setattr(self, 'lines', n.get_collection_of_object_values(BomPutRequestBody_lines)),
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
    

