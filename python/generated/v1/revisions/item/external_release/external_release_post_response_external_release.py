from __future__ import annotations
import datetime
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

@dataclass
class ExternalReleasePostResponse_external_release(Parsable):
    """
    Structured external release metadata; null when release_source is plasma.
    """
    # Approver recorded by the external system.
    approved_by: Optional[str] = None
    # UTC release timestamp recorded by the external system.
    released_at: Optional[datetime.datetime] = None
    # Display name of the owning source system, or null if part ownership moved back to Plasma. Derived from the parent part and outside part_revisions.updated_at.
    source_system: Optional[str] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> ExternalReleasePostResponse_external_release:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: ExternalReleasePostResponse_external_release
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return ExternalReleasePostResponse_external_release()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        fields: dict[str, Callable[[Any], None]] = {
            "approved_by": lambda n : setattr(self, 'approved_by', n.get_str_value()),
            "released_at": lambda n : setattr(self, 'released_at', n.get_datetime_value()),
            "source_system": lambda n : setattr(self, 'source_system', n.get_str_value()),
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
        writer.write_str_value("source_system", self.source_system)
    

