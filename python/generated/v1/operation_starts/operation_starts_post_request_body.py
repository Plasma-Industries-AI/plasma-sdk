from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .operation_starts_post_request_body_operation import OperationStartsPostRequestBody_operation
    from .operation_starts_post_request_body_work_order import OperationStartsPostRequestBody_work_order

@dataclass
class OperationStartsPostRequestBody(Parsable):
    # The operation property
    operation: Optional[OperationStartsPostRequestBody_operation] = None
    # The operator_badge property
    operator_badge: Optional[str] = None
    # The serial property
    serial: Optional[str] = None
    # The work_order property
    work_order: Optional[OperationStartsPostRequestBody_work_order] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> OperationStartsPostRequestBody:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: OperationStartsPostRequestBody
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return OperationStartsPostRequestBody()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .operation_starts_post_request_body_operation import OperationStartsPostRequestBody_operation
        from .operation_starts_post_request_body_work_order import OperationStartsPostRequestBody_work_order

        from .operation_starts_post_request_body_operation import OperationStartsPostRequestBody_operation
        from .operation_starts_post_request_body_work_order import OperationStartsPostRequestBody_work_order

        fields: dict[str, Callable[[Any], None]] = {
            "operation": lambda n : setattr(self, 'operation', n.get_object_value(OperationStartsPostRequestBody_operation)),
            "operator_badge": lambda n : setattr(self, 'operator_badge', n.get_str_value()),
            "serial": lambda n : setattr(self, 'serial', n.get_str_value()),
            "work_order": lambda n : setattr(self, 'work_order', n.get_object_value(OperationStartsPostRequestBody_work_order)),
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
        writer.write_object_value("operation", self.operation)
        writer.write_str_value("operator_badge", self.operator_badge)
        writer.write_str_value("serial", self.serial)
        writer.write_object_value("work_order", self.work_order)
    

