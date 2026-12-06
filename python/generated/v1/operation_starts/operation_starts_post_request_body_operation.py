from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import ComposedTypeWrapper, Parsable, ParseNode, ParseNodeHelper, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .operation_starts_post_request_body_operation_member1 import OperationStartsPostRequestBody_operationMember1
    from .operation_starts_post_request_body_operation_member2 import OperationStartsPostRequestBody_operationMember2

@dataclass
class OperationStartsPostRequestBody_operation(ComposedTypeWrapper, Parsable):
    """
    Composed type wrapper for classes OperationStartsPostRequestBody_operationMember1, OperationStartsPostRequestBody_operationMember2
    """
    # Composed type representation for type OperationStartsPostRequestBody_operationMember1
    operation_starts_post_request_body_operation_member1: Optional[OperationStartsPostRequestBody_operationMember1] = None
    # Composed type representation for type OperationStartsPostRequestBody_operationMember2
    operation_starts_post_request_body_operation_member2: Optional[OperationStartsPostRequestBody_operationMember2] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> OperationStartsPostRequestBody_operation:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: OperationStartsPostRequestBody_operation
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        result = OperationStartsPostRequestBody_operation()
        from .operation_starts_post_request_body_operation_member1 import OperationStartsPostRequestBody_operationMember1

        result.operation_starts_post_request_body_operation_member1 = OperationStartsPostRequestBody_operationMember1()
        from .operation_starts_post_request_body_operation_member2 import OperationStartsPostRequestBody_operationMember2

        result.operation_starts_post_request_body_operation_member2 = OperationStartsPostRequestBody_operationMember2()
        return result
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .operation_starts_post_request_body_operation_member1 import OperationStartsPostRequestBody_operationMember1
        from .operation_starts_post_request_body_operation_member2 import OperationStartsPostRequestBody_operationMember2

        if self.operation_starts_post_request_body_operation_member1 or self.operation_starts_post_request_body_operation_member2:
            return ParseNodeHelper.merge_deserializers_for_intersection_wrapper(self.operation_starts_post_request_body_operation_member1, self.operation_starts_post_request_body_operation_member2)
        return {}
    
    def serialize(self,writer: SerializationWriter) -> None:
        """
        Serializes information the current object
        param writer: Serialization writer to use to serialize this model
        Returns: None
        """
        if writer is None:
            raise TypeError("writer cannot be null.")
        writer.write_object_value(None, self.operation_starts_post_request_body_operation_member1, self.operation_starts_post_request_body_operation_member2)
    

