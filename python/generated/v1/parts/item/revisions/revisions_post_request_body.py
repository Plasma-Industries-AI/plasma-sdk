from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .revisions_post_request_body_custom_attributes import RevisionsPostRequestBody_custom_attributes

@dataclass
class RevisionsPostRequestBody(Parsable):
    # Customer-defined key/value attributes (up to 100 keys, string/number/boolean values); empty object when none.
    custom_attributes: Optional[RevisionsPostRequestBody_custom_attributes] = None
    # The label property
    label: Optional[str] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> RevisionsPostRequestBody:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: RevisionsPostRequestBody
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return RevisionsPostRequestBody()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .revisions_post_request_body_custom_attributes import RevisionsPostRequestBody_custom_attributes

        from .revisions_post_request_body_custom_attributes import RevisionsPostRequestBody_custom_attributes

        fields: dict[str, Callable[[Any], None]] = {
            "custom_attributes": lambda n : setattr(self, 'custom_attributes', n.get_object_value(RevisionsPostRequestBody_custom_attributes)),
            "label": lambda n : setattr(self, 'label', n.get_str_value()),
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
        writer.write_object_value("custom_attributes", self.custom_attributes)
        writer.write_str_value("label", self.label)
    

