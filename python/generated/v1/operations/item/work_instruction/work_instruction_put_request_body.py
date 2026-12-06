from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import ComposedTypeWrapper, Parsable, ParseNode, ParseNodeHelper, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .work_instruction_put_request_body_member1 import WorkInstructionPutRequestBodyMember1
    from .work_instruction_put_request_body_member2 import WorkInstructionPutRequestBodyMember2

@dataclass
class WorkInstructionPutRequestBody(ComposedTypeWrapper, Parsable):
    """
    Composed type wrapper for classes WorkInstructionPutRequestBodyMember1, WorkInstructionPutRequestBodyMember2
    """
    # Composed type representation for type WorkInstructionPutRequestBodyMember1
    work_instruction_put_request_body_member1: Optional[WorkInstructionPutRequestBodyMember1] = None
    # Composed type representation for type WorkInstructionPutRequestBodyMember2
    work_instruction_put_request_body_member2: Optional[WorkInstructionPutRequestBodyMember2] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> WorkInstructionPutRequestBody:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: WorkInstructionPutRequestBody
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        result = WorkInstructionPutRequestBody()
        from .work_instruction_put_request_body_member1 import WorkInstructionPutRequestBodyMember1

        result.work_instruction_put_request_body_member1 = WorkInstructionPutRequestBodyMember1()
        from .work_instruction_put_request_body_member2 import WorkInstructionPutRequestBodyMember2

        result.work_instruction_put_request_body_member2 = WorkInstructionPutRequestBodyMember2()
        return result
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .work_instruction_put_request_body_member1 import WorkInstructionPutRequestBodyMember1
        from .work_instruction_put_request_body_member2 import WorkInstructionPutRequestBodyMember2

        if self.work_instruction_put_request_body_member1 or self.work_instruction_put_request_body_member2:
            return ParseNodeHelper.merge_deserializers_for_intersection_wrapper(self.work_instruction_put_request_body_member1, self.work_instruction_put_request_body_member2)
        return {}
    
    def serialize(self,writer: SerializationWriter) -> None:
        """
        Serializes information the current object
        param writer: Serialization writer to use to serialize this model
        Returns: None
        """
        if writer is None:
            raise TypeError("writer cannot be null.")
        writer.write_object_value(None, self.work_instruction_put_request_body_member1, self.work_instruction_put_request_body_member2)
    

