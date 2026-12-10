from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union
from uuid import UUID

if TYPE_CHECKING:
    from .results_get_response_finality import ResultsGetResponse_finality
    from .results_get_response_steps import ResultsGetResponse_steps

@dataclass
class ResultsGetResponse(Parsable):
    # The dispatch_id property
    dispatch_id: Optional[UUID] = None
    # provisional: the session is not complete and results may still change; complete: the session is complete but has no approved, unarchived report record; final: the session is complete and its report record is approved and unarchived.
    finality: Optional[ResultsGetResponse_finality] = None
    # The session_id property
    session_id: Optional[UUID] = None
    # The steps property
    steps: Optional[list[ResultsGetResponse_steps]] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> ResultsGetResponse:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: ResultsGetResponse
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return ResultsGetResponse()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .results_get_response_finality import ResultsGetResponse_finality
        from .results_get_response_steps import ResultsGetResponse_steps

        from .results_get_response_finality import ResultsGetResponse_finality
        from .results_get_response_steps import ResultsGetResponse_steps

        fields: dict[str, Callable[[Any], None]] = {
            "dispatch_id": lambda n : setattr(self, 'dispatch_id', n.get_uuid_value()),
            "finality": lambda n : setattr(self, 'finality', n.get_enum_value(ResultsGetResponse_finality)),
            "session_id": lambda n : setattr(self, 'session_id', n.get_uuid_value()),
            "steps": lambda n : setattr(self, 'steps', n.get_collection_of_object_values(ResultsGetResponse_steps)),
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
        writer.write_uuid_value("dispatch_id", self.dispatch_id)
        writer.write_enum_value("finality", self.finality)
        writer.write_uuid_value("session_id", self.session_id)
        writer.write_collection_of_object_values("steps", self.steps)
    

