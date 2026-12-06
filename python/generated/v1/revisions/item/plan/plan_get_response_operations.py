from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union
from uuid import UUID

if TYPE_CHECKING:
    from .plan_get_response_operations_external_ids import PlanGetResponse_operations_external_ids
    from .plan_get_response_operations_work_instruction import PlanGetResponse_operations_work_instruction

@dataclass
class PlanGetResponse_operations(Parsable):
    # Null when not set.
    description: Optional[str] = None
    # The external_ids property
    external_ids: Optional[list[PlanGetResponse_operations_external_ids]] = None
    # The id property
    id: Optional[UUID] = None
    # The name property
    name: Optional[str] = None
    # Orders the operations within the plan, ascending; unique per plan.
    sequence: Optional[int] = None
    # Null when not set.
    work_center: Optional[str] = None
    # The work_instruction property
    work_instruction: Optional[PlanGetResponse_operations_work_instruction] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> PlanGetResponse_operations:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: PlanGetResponse_operations
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return PlanGetResponse_operations()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .plan_get_response_operations_external_ids import PlanGetResponse_operations_external_ids
        from .plan_get_response_operations_work_instruction import PlanGetResponse_operations_work_instruction

        from .plan_get_response_operations_external_ids import PlanGetResponse_operations_external_ids
        from .plan_get_response_operations_work_instruction import PlanGetResponse_operations_work_instruction

        fields: dict[str, Callable[[Any], None]] = {
            "description": lambda n : setattr(self, 'description', n.get_str_value()),
            "external_ids": lambda n : setattr(self, 'external_ids', n.get_collection_of_object_values(PlanGetResponse_operations_external_ids)),
            "id": lambda n : setattr(self, 'id', n.get_uuid_value()),
            "name": lambda n : setattr(self, 'name', n.get_str_value()),
            "sequence": lambda n : setattr(self, 'sequence', n.get_int_value()),
            "work_center": lambda n : setattr(self, 'work_center', n.get_str_value()),
            "work_instruction": lambda n : setattr(self, 'work_instruction', n.get_object_value(PlanGetResponse_operations_work_instruction)),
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
        writer.write_str_value("description", self.description)
        writer.write_collection_of_object_values("external_ids", self.external_ids)
        writer.write_uuid_value("id", self.id)
        writer.write_str_value("name", self.name)
        writer.write_int_value("sequence", self.sequence)
        writer.write_str_value("work_center", self.work_center)
        writer.write_object_value("work_instruction", self.work_instruction)
    

