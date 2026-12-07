from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.api_error import APIError
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union
from uuid import UUID

if TYPE_CHECKING:
    from .error_response_positions import ErrorResponse_positions
    from .error_response_violations import ErrorResponse_violations

@dataclass
class ErrorResponse(APIError, Parsable):
    # Stable error code. Invalid external actor headers return invalid_external_actor.
    code: Optional[str] = None
    # The dispatch_id property
    dispatch_id: Optional[UUID] = None
    # The error property
    error: Optional[str] = None
    # Part numbers in the BOM cycle, including the repeated part at the end.
    path: Optional[list[str]] = None
    # Present only with invalid_component: every BOM line whose component is not usable, by position.
    positions: Optional[list[ErrorResponse_positions]] = None
    # The request_id property
    request_id: Optional[str] = None
    # The violations property
    violations: Optional[list[ErrorResponse_violations]] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> ErrorResponse:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: ErrorResponse
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return ErrorResponse()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .error_response_positions import ErrorResponse_positions
        from .error_response_violations import ErrorResponse_violations

        from .error_response_positions import ErrorResponse_positions
        from .error_response_violations import ErrorResponse_violations

        fields: dict[str, Callable[[Any], None]] = {
            "code": lambda n : setattr(self, 'code', n.get_str_value()),
            "dispatch_id": lambda n : setattr(self, 'dispatch_id', n.get_uuid_value()),
            "error": lambda n : setattr(self, 'error', n.get_str_value()),
            "path": lambda n : setattr(self, 'path', n.get_collection_of_primitive_values(str)),
            "positions": lambda n : setattr(self, 'positions', n.get_collection_of_object_values(ErrorResponse_positions)),
            "request_id": lambda n : setattr(self, 'request_id', n.get_str_value()),
            "violations": lambda n : setattr(self, 'violations', n.get_collection_of_object_values(ErrorResponse_violations)),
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
        writer.write_collection_of_primitive_values("path", self.path)
        writer.write_collection_of_object_values("positions", self.positions)
        writer.write_str_value("request_id", self.request_id)
        writer.write_collection_of_object_values("violations", self.violations)
    
    @property
    def primary_message(self) -> Optional[str]:
        """
        The primary error message.
        """
        return super().message

