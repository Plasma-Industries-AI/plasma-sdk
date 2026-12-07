from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import ComposedTypeWrapper, Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .....models.reconciliation_difference_different import ReconciliationDifferenceDifferent
    from .....models.reconciliation_difference_missing_in_plasma import ReconciliationDifferenceMissingInPlasma
    from .....models.reconciliation_difference_missing_in_source import ReconciliationDifferenceMissingInSource

@dataclass
class ReportGetResponse_data(ComposedTypeWrapper, Parsable):
    """
    Composed type wrapper for classes ReconciliationDifferenceDifferent, ReconciliationDifferenceMissingInPlasma, ReconciliationDifferenceMissingInSource
    """
    # Composed type representation for type ReconciliationDifferenceDifferent
    reconciliation_difference_different: Optional[ReconciliationDifferenceDifferent] = None
    # Composed type representation for type ReconciliationDifferenceMissingInPlasma
    reconciliation_difference_missing_in_plasma: Optional[ReconciliationDifferenceMissingInPlasma] = None
    # Composed type representation for type ReconciliationDifferenceMissingInSource
    reconciliation_difference_missing_in_source: Optional[ReconciliationDifferenceMissingInSource] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> ReportGetResponse_data:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: ReportGetResponse_data
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        try:
            child_node = parse_node.get_child_node("difference")
            mapping_value = child_node.get_str_value() if child_node else None
        except AttributeError:
            mapping_value = None
        result = ReportGetResponse_data()
        if mapping_value and mapping_value.casefold() == "different".casefold():
            from .....models.reconciliation_difference_different import ReconciliationDifferenceDifferent

            result.reconciliation_difference_different = ReconciliationDifferenceDifferent()
        elif mapping_value and mapping_value.casefold() == "missing_in_plasma".casefold():
            from .....models.reconciliation_difference_missing_in_plasma import ReconciliationDifferenceMissingInPlasma

            result.reconciliation_difference_missing_in_plasma = ReconciliationDifferenceMissingInPlasma()
        elif mapping_value and mapping_value.casefold() == "missing_in_source".casefold():
            from .....models.reconciliation_difference_missing_in_source import ReconciliationDifferenceMissingInSource

            result.reconciliation_difference_missing_in_source = ReconciliationDifferenceMissingInSource()
        return result
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .....models.reconciliation_difference_different import ReconciliationDifferenceDifferent
        from .....models.reconciliation_difference_missing_in_plasma import ReconciliationDifferenceMissingInPlasma
        from .....models.reconciliation_difference_missing_in_source import ReconciliationDifferenceMissingInSource

        if self.reconciliation_difference_different:
            return self.reconciliation_difference_different.get_field_deserializers()
        if self.reconciliation_difference_missing_in_plasma:
            return self.reconciliation_difference_missing_in_plasma.get_field_deserializers()
        if self.reconciliation_difference_missing_in_source:
            return self.reconciliation_difference_missing_in_source.get_field_deserializers()
        return {}
    
    def serialize(self,writer: SerializationWriter) -> None:
        """
        Serializes information the current object
        param writer: Serialization writer to use to serialize this model
        Returns: None
        """
        if writer is None:
            raise TypeError("writer cannot be null.")
        if self.reconciliation_difference_different is not None:
            writer.write_object_value(None, self.reconciliation_difference_different)
        elif self.reconciliation_difference_missing_in_plasma is not None:
            writer.write_object_value(None, self.reconciliation_difference_missing_in_plasma)
        elif self.reconciliation_difference_missing_in_source is not None:
            writer.write_object_value(None, self.reconciliation_difference_missing_in_source)
    

