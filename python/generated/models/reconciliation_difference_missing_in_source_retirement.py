from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import ComposedTypeWrapper, Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .reconciliation_retirement_error import ReconciliationRetirementError
    from .reconciliation_retirement_not_retired import ReconciliationRetirementNotRetired
    from .reconciliation_retirement_retired import ReconciliationRetirementRetired

@dataclass
class ReconciliationDifferenceMissingInSource_retirement(ComposedTypeWrapper, Parsable):
    """
    Composed type wrapper for classes ReconciliationRetirementError, ReconciliationRetirementNotRetired, ReconciliationRetirementRetired
    """
    # Composed type representation for type ReconciliationRetirementError
    reconciliation_retirement_error: Optional[ReconciliationRetirementError] = None
    # Composed type representation for type ReconciliationRetirementNotRetired
    reconciliation_retirement_not_retired: Optional[ReconciliationRetirementNotRetired] = None
    # Composed type representation for type ReconciliationRetirementRetired
    reconciliation_retirement_retired: Optional[ReconciliationRetirementRetired] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> ReconciliationDifferenceMissingInSource_retirement:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: ReconciliationDifferenceMissingInSource_retirement
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        try:
            child_node = parse_node.get_child_node("status")
            mapping_value = child_node.get_str_value() if child_node else None
        except AttributeError:
            mapping_value = None
        result = ReconciliationDifferenceMissingInSource_retirement()
        if mapping_value and mapping_value.casefold() == "retirement_error".casefold():
            from .reconciliation_retirement_error import ReconciliationRetirementError

            result.reconciliation_retirement_error = ReconciliationRetirementError()
        elif mapping_value and mapping_value.casefold() == "not_retired".casefold():
            from .reconciliation_retirement_not_retired import ReconciliationRetirementNotRetired

            result.reconciliation_retirement_not_retired = ReconciliationRetirementNotRetired()
        elif mapping_value and mapping_value.casefold() == "retired".casefold():
            from .reconciliation_retirement_retired import ReconciliationRetirementRetired

            result.reconciliation_retirement_retired = ReconciliationRetirementRetired()
        return result
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .reconciliation_retirement_error import ReconciliationRetirementError
        from .reconciliation_retirement_not_retired import ReconciliationRetirementNotRetired
        from .reconciliation_retirement_retired import ReconciliationRetirementRetired

        if self.reconciliation_retirement_error:
            return self.reconciliation_retirement_error.get_field_deserializers()
        if self.reconciliation_retirement_not_retired:
            return self.reconciliation_retirement_not_retired.get_field_deserializers()
        if self.reconciliation_retirement_retired:
            return self.reconciliation_retirement_retired.get_field_deserializers()
        return {}
    
    def serialize(self,writer: SerializationWriter) -> None:
        """
        Serializes information the current object
        param writer: Serialization writer to use to serialize this model
        Returns: None
        """
        if writer is None:
            raise TypeError("writer cannot be null.")
        if self.reconciliation_retirement_error is not None:
            writer.write_object_value(None, self.reconciliation_retirement_error)
        elif self.reconciliation_retirement_not_retired is not None:
            writer.write_object_value(None, self.reconciliation_retirement_not_retired)
        elif self.reconciliation_retirement_retired is not None:
            writer.write_object_value(None, self.reconciliation_retirement_retired)
    

