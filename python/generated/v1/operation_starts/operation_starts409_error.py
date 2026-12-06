from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.api_error import APIError
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union
from uuid import UUID

if TYPE_CHECKING:
    from .operation_starts409_error_positions import OperationStarts409Error_positions
    from .operation_starts409_error_violations import OperationStarts409Error_violations

@dataclass
class OperationStarts409Error(APIError, Parsable):
    # Stable error code. Invalid external actor headers return invalid_external_actor.
    code: Optional[str] = None
    # The dispatch_id property
    dispatch_id: Optional[UUID] = None
    # The error property
    error: Optional[str] = None
    # Present only with invalid_component: every BOM line whose component is not usable, by position.
    positions: Optional[list[OperationStarts409Error_positions]] = None
    # The request_id property
    request_id: Optional[str] = None
    # The violations property
    violations: Optional[list[OperationStarts409Error_violations]] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> OperationStarts409Error:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: OperationStarts409Error
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return OperationStarts409Error()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .operation_starts409_error_positions import OperationStarts409Error_positions
        from .operation_starts409_error_violations import OperationStarts409Error_violations

        from .operation_starts409_error_positions import OperationStarts409Error_positions
        from .operation_starts409_error_violations import OperationStarts409Error_violations

        fields: dict[str, Callable[[Any], None]] = {
            "code": lambda n : setattr(self, 'code', n.get_str_value()),
            "dispatch_id": lambda n : setattr(self, 'dispatch_id', n.get_uuid_value()),
            "error": lambda n : setattr(self, 'error', n.get_str_value()),
            "positions": lambda n : setattr(self, 'positions', n.get_collection_of_object_values(OperationStarts409Error_positions)),
            "request_id": lambda n : setattr(self, 'request_id', n.get_str_value()),
            "violations": lambda n : setattr(self, 'violations', n.get_collection_of_object_values(OperationStarts409Error_violations)),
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
        writer.write_str_value("code", self.code)
        writer.write_uuid_value("dispatch_id", self.dispatch_id)
        writer.write_str_value("error", self.error)
        writer.write_collection_of_object_values("positions", self.positions)
        writer.write_str_value("request_id", self.request_id)
        writer.write_collection_of_object_values("violations", self.violations)
    
    @property
    def primary_message(self) -> Optional[str]:
        """
        The primary error message.
        """
        return super().message

