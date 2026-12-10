from __future__ import annotations
import datetime
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union
from uuid import UUID

if TYPE_CHECKING:
    from .findings_get_response_findings_evidence import FindingsGetResponse_findings_evidence
    from .findings_get_response_findings_finality import FindingsGetResponse_findings_finality
    from .findings_get_response_findings_type import FindingsGetResponse_findings_type

@dataclass
class FindingsGetResponse_findings(Parsable):
    # The created_at property
    created_at: Optional[datetime.datetime] = None
    # The description property
    description: Optional[str] = None
    # The evidence property
    evidence: Optional[list[FindingsGetResponse_findings_evidence]] = None
    # provisional: the session is not complete and results may still change; complete: the session is complete but has no approved, unarchived report record; final: the session is complete and its report record is approved and unarchived.
    finality: Optional[FindingsGetResponse_findings_finality] = None
    # The id property
    id: Optional[UUID] = None
    # The severity property
    severity: Optional[str] = None
    # The step_id property
    step_id: Optional[UUID] = None
    # The type property
    type: Optional[FindingsGetResponse_findings_type] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> FindingsGetResponse_findings:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: FindingsGetResponse_findings
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return FindingsGetResponse_findings()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .findings_get_response_findings_evidence import FindingsGetResponse_findings_evidence
        from .findings_get_response_findings_finality import FindingsGetResponse_findings_finality
        from .findings_get_response_findings_type import FindingsGetResponse_findings_type

        from .findings_get_response_findings_evidence import FindingsGetResponse_findings_evidence
        from .findings_get_response_findings_finality import FindingsGetResponse_findings_finality
        from .findings_get_response_findings_type import FindingsGetResponse_findings_type

        fields: dict[str, Callable[[Any], None]] = {
            "created_at": lambda n : setattr(self, 'created_at', n.get_datetime_value()),
            "description": lambda n : setattr(self, 'description', n.get_str_value()),
            "evidence": lambda n : setattr(self, 'evidence', n.get_collection_of_object_values(FindingsGetResponse_findings_evidence)),
            "finality": lambda n : setattr(self, 'finality', n.get_enum_value(FindingsGetResponse_findings_finality)),
            "id": lambda n : setattr(self, 'id', n.get_uuid_value()),
            "severity": lambda n : setattr(self, 'severity', n.get_str_value()),
            "step_id": lambda n : setattr(self, 'step_id', n.get_uuid_value()),
            "type": lambda n : setattr(self, 'type', n.get_enum_value(FindingsGetResponse_findings_type)),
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
        writer.write_datetime_value("created_at", self.created_at)
        writer.write_str_value("description", self.description)
        writer.write_collection_of_object_values("evidence", self.evidence)
        writer.write_enum_value("finality", self.finality)
        writer.write_uuid_value("id", self.id)
        writer.write_str_value("severity", self.severity)
        writer.write_uuid_value("step_id", self.step_id)
        writer.write_enum_value("type", self.type)
    

