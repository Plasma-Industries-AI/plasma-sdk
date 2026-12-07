from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union
from uuid import UUID

if TYPE_CHECKING:
    from .by_external_id_put_response_operations_snapshot_work_instructions import ByExternalIdPutResponse_operations_snapshot_work_instructions

@dataclass
class ByExternalIdPutResponse_operations_snapshot(Parsable):
    # The operation_id property
    operation_id: Optional[UUID] = None
    # The sequence property
    sequence: Optional[int] = None
    # The work_instructions property
    work_instructions: Optional[list[ByExternalIdPutResponse_operations_snapshot_work_instructions]] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> ByExternalIdPutResponse_operations_snapshot:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: ByExternalIdPutResponse_operations_snapshot
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return ByExternalIdPutResponse_operations_snapshot()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .by_external_id_put_response_operations_snapshot_work_instructions import ByExternalIdPutResponse_operations_snapshot_work_instructions

        from .by_external_id_put_response_operations_snapshot_work_instructions import ByExternalIdPutResponse_operations_snapshot_work_instructions

        fields: dict[str, Callable[[Any], None]] = {
            "operation_id": lambda n : setattr(self, 'operation_id', n.get_uuid_value()),
            "sequence": lambda n : setattr(self, 'sequence', n.get_int_value()),
            "work_instructions": lambda n : setattr(self, 'work_instructions', n.get_collection_of_object_values(ByExternalIdPutResponse_operations_snapshot_work_instructions)),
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
        writer.write_uuid_value("operation_id", self.operation_id)
        writer.write_int_value("sequence", self.sequence)
        writer.write_collection_of_object_values("work_instructions", self.work_instructions)
    

