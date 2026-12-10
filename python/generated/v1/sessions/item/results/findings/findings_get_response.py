from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union
from uuid import UUID

if TYPE_CHECKING:
    from .findings_get_response_finality import FindingsGetResponse_finality
    from .findings_get_response_findings import FindingsGetResponse_findings

@dataclass
class FindingsGetResponse(Parsable):
    # provisional: the session is not complete and results may still change; complete: the session is complete but has no approved, unarchived report record; final: the session is complete and its report record is approved and unarchived.
    finality: Optional[FindingsGetResponse_finality] = None
    # The findings property
    findings: Optional[list[FindingsGetResponse_findings]] = None
    # The session_id property
    session_id: Optional[UUID] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> FindingsGetResponse:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: FindingsGetResponse
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return FindingsGetResponse()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .findings_get_response_finality import FindingsGetResponse_finality
        from .findings_get_response_findings import FindingsGetResponse_findings

        from .findings_get_response_finality import FindingsGetResponse_finality
        from .findings_get_response_findings import FindingsGetResponse_findings

        fields: dict[str, Callable[[Any], None]] = {
            "finality": lambda n : setattr(self, 'finality', n.get_enum_value(FindingsGetResponse_finality)),
            "findings": lambda n : setattr(self, 'findings', n.get_collection_of_object_values(FindingsGetResponse_findings)),
            "session_id": lambda n : setattr(self, 'session_id', n.get_uuid_value()),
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
        writer.write_enum_value("finality", self.finality)
        writer.write_collection_of_object_values("findings", self.findings)
        writer.write_uuid_value("session_id", self.session_id)
    

