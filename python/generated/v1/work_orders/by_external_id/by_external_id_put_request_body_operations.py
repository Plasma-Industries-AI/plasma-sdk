from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import ComposedTypeWrapper, Parsable, ParseNode, ParseNodeHelper, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .by_external_id_put_request_body_operations_member1 import ByExternalIdPutRequestBody_operationsMember1
    from .by_external_id_put_request_body_operations_member2 import ByExternalIdPutRequestBody_operationsMember2

@dataclass
class ByExternalIdPutRequestBody_operations(ComposedTypeWrapper, Parsable):
    """
    Composed type wrapper for classes ByExternalIdPutRequestBody_operationsMember1, ByExternalIdPutRequestBody_operationsMember2
    """
    # Composed type representation for type ByExternalIdPutRequestBody_operationsMember1
    by_external_id_put_request_body_operations_member1: Optional[ByExternalIdPutRequestBody_operationsMember1] = None
    # Composed type representation for type ByExternalIdPutRequestBody_operationsMember2
    by_external_id_put_request_body_operations_member2: Optional[ByExternalIdPutRequestBody_operationsMember2] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> ByExternalIdPutRequestBody_operations:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: ByExternalIdPutRequestBody_operations
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        result = ByExternalIdPutRequestBody_operations()
        from .by_external_id_put_request_body_operations_member1 import ByExternalIdPutRequestBody_operationsMember1

        result.by_external_id_put_request_body_operations_member1 = ByExternalIdPutRequestBody_operationsMember1()
        from .by_external_id_put_request_body_operations_member2 import ByExternalIdPutRequestBody_operationsMember2

        result.by_external_id_put_request_body_operations_member2 = ByExternalIdPutRequestBody_operationsMember2()
        return result
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .by_external_id_put_request_body_operations_member1 import ByExternalIdPutRequestBody_operationsMember1
        from .by_external_id_put_request_body_operations_member2 import ByExternalIdPutRequestBody_operationsMember2

        if self.by_external_id_put_request_body_operations_member1 or self.by_external_id_put_request_body_operations_member2:
            return ParseNodeHelper.merge_deserializers_for_intersection_wrapper(self.by_external_id_put_request_body_operations_member1, self.by_external_id_put_request_body_operations_member2)
        return {}
    
    def serialize(self,writer: SerializationWriter) -> None:
        """
        Serializes information the current object
        param writer: Serialization writer to use to serialize this model
        Returns: None
        """
        if writer is None:
            raise TypeError("writer cannot be null.")
        writer.write_object_value(None, self.by_external_id_put_request_body_operations_member1, self.by_external_id_put_request_body_operations_member2)
    

