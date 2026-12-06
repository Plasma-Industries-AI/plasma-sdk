from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import ComposedTypeWrapper, Parsable, ParseNode, ParseNodeHelper, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .patch_request_body_member1 import PatchRequestBodyMember1
    from .patch_request_body_member2 import PatchRequestBodyMember2

@dataclass
class PatchRequestBody(ComposedTypeWrapper, Parsable):
    """
    Composed type wrapper for classes PatchRequestBodyMember1, PatchRequestBodyMember2
    """
    # Composed type representation for type PatchRequestBodyMember1
    patch_request_body_member1: Optional[PatchRequestBodyMember1] = None
    # Composed type representation for type PatchRequestBodyMember2
    patch_request_body_member2: Optional[PatchRequestBodyMember2] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> PatchRequestBody:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: PatchRequestBody
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        result = PatchRequestBody()
        from .patch_request_body_member1 import PatchRequestBodyMember1

        result.patch_request_body_member1 = PatchRequestBodyMember1()
        from .patch_request_body_member2 import PatchRequestBodyMember2

        result.patch_request_body_member2 = PatchRequestBodyMember2()
        return result
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .patch_request_body_member1 import PatchRequestBodyMember1
        from .patch_request_body_member2 import PatchRequestBodyMember2

        if self.patch_request_body_member1 or self.patch_request_body_member2:
            return ParseNodeHelper.merge_deserializers_for_intersection_wrapper(self.patch_request_body_member1, self.patch_request_body_member2)
        return {}
    
    def serialize(self,writer: SerializationWriter) -> None:
        """
        Serializes information the current object
        param writer: Serialization writer to use to serialize this model
        Returns: None
        """
        if writer is None:
            raise TypeError("writer cannot be null.")
        writer.write_object_value(None, self.patch_request_body_member1, self.patch_request_body_member2)
    

