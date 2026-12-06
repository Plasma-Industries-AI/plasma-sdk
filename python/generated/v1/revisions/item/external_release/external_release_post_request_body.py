from __future__ import annotations
import datetime
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

@dataclass
class ExternalReleasePostRequestBody(Parsable):
    # External approver, 1 to 200 characters after trimming.
    approved_by: Optional[str] = None
    # Release time recorded by the external system, with a time zone and at or before now.
    released_at: Optional[datetime.datetime] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> ExternalReleasePostRequestBody:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: ExternalReleasePostRequestBody
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return ExternalReleasePostRequestBody()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        fields: dict[str, Callable[[Any], None]] = {
            "approved_by": lambda n : setattr(self, 'approved_by', n.get_str_value()),
            "released_at": lambda n : setattr(self, 'released_at', n.get_datetime_value()),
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
        writer.write_str_value("approved_by", self.approved_by)
        writer.write_datetime_value("released_at", self.released_at)
    

