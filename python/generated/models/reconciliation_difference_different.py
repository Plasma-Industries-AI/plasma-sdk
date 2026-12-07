from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .reconciliation_difference_different_difference import ReconciliationDifferenceDifferent_difference

@dataclass
class ReconciliationDifferenceDifferent(Parsable):
    # The apply_error property
    apply_error: Optional[str] = None
    # The changed_fields property
    changed_fields: Optional[list[str]] = None
    # The difference property
    difference: Optional[ReconciliationDifferenceDifferent_difference] = None
    # The external_id property
    external_id: Optional[str] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> ReconciliationDifferenceDifferent:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: ReconciliationDifferenceDifferent
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return ReconciliationDifferenceDifferent()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .reconciliation_difference_different_difference import ReconciliationDifferenceDifferent_difference

        from .reconciliation_difference_different_difference import ReconciliationDifferenceDifferent_difference

        fields: dict[str, Callable[[Any], None]] = {
            "apply_error": lambda n : setattr(self, 'apply_error', n.get_str_value()),
            "changed_fields": lambda n : setattr(self, 'changed_fields', n.get_collection_of_primitive_values(str)),
            "difference": lambda n : setattr(self, 'difference', n.get_enum_value(ReconciliationDifferenceDifferent_difference)),
            "external_id": lambda n : setattr(self, 'external_id', n.get_str_value()),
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
        writer.write_str_value("apply_error", self.apply_error)
        writer.write_collection_of_primitive_values("changed_fields", self.changed_fields)
        writer.write_enum_value("difference", self.difference)
        writer.write_str_value("external_id", self.external_id)
    

