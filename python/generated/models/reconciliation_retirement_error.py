from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .reconciliation_retirement_error_status import ReconciliationRetirementError_status

@dataclass
class ReconciliationRetirementError(Parsable):
    # The error_code property
    error_code: Optional[str] = None
    # The status property
    status: Optional[ReconciliationRetirementError_status] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> ReconciliationRetirementError:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: ReconciliationRetirementError
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return ReconciliationRetirementError()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .reconciliation_retirement_error_status import ReconciliationRetirementError_status

        from .reconciliation_retirement_error_status import ReconciliationRetirementError_status

        fields: dict[str, Callable[[Any], None]] = {
            "error_code": lambda n : setattr(self, 'error_code', n.get_str_value()),
            "status": lambda n : setattr(self, 'status', n.get_enum_value(ReconciliationRetirementError_status)),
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
        writer.write_str_value("error_code", self.error_code)
        writer.write_enum_value("status", self.status)
    

