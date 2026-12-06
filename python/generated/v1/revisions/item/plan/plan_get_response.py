from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union
from uuid import UUID

if TYPE_CHECKING:
    from .plan_get_response_operations import PlanGetResponse_operations

@dataclass
class PlanGetResponse(Parsable):
    # The id property
    id: Optional[UUID] = None
    # The name property
    name: Optional[str] = None
    # The operations property
    operations: Optional[list[PlanGetResponse_operations]] = None
    # The revision_id property
    revision_id: Optional[UUID] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> PlanGetResponse:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: PlanGetResponse
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return PlanGetResponse()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .plan_get_response_operations import PlanGetResponse_operations

        from .plan_get_response_operations import PlanGetResponse_operations

        fields: dict[str, Callable[[Any], None]] = {
            "id": lambda n : setattr(self, 'id', n.get_uuid_value()),
            "name": lambda n : setattr(self, 'name', n.get_str_value()),
            "operations": lambda n : setattr(self, 'operations', n.get_collection_of_object_values(PlanGetResponse_operations)),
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
        writer.write_uuid_value("id", self.id)
        writer.write_str_value("name", self.name)
        writer.write_collection_of_object_values("operations", self.operations)
        writer.write_uuid_value("revision_id", self.revision_id)
    

