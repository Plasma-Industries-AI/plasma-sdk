from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union
from uuid import UUID

@dataclass
class WorkInstructionsGetResponse_data_external_ids(Parsable):
    # The external_id property
    external_id: Optional[str] = None
    # The source_system_id property
    source_system_id: Optional[UUID] = None
    # The source_system_name property
    source_system_name: Optional[str] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> WorkInstructionsGetResponse_data_external_ids:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: WorkInstructionsGetResponse_data_external_ids
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return WorkInstructionsGetResponse_data_external_ids()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        fields: dict[str, Callable[[Any], None]] = {
            "external_id": lambda n : setattr(self, 'external_id', n.get_str_value()),
            "source_system_id": lambda n : setattr(self, 'source_system_id', n.get_uuid_value()),
            "source_system_name": lambda n : setattr(self, 'source_system_name', n.get_str_value()),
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
        writer.write_str_value("external_id", self.external_id)
        writer.write_uuid_value("source_system_id", self.source_system_id)
        writer.write_str_value("source_system_name", self.source_system_name)
    

