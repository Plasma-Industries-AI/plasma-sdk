from __future__ import annotations
import datetime
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .external_release_post_response_signature_meaning import ExternalReleasePostResponse_signature_meaning

@dataclass
class ExternalReleasePostResponse_signature(Parsable):
    """
    Electronic signature for a signed Plasma release; null for drafts, external releases, or pre-signature releases.
    """
    # Meaning of the electronic signature recorded on a Plasma release.
    meaning: Optional[ExternalReleasePostResponse_signature_meaning] = None
    # UTC timestamp when the signature was recorded.
    signed_at: Optional[datetime.datetime] = None
    # Display name of the member who signed, or "Former member" when unavailable. Joined from users and outside part_revisions.updated_at.
    signer_name: Optional[str] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> ExternalReleasePostResponse_signature:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: ExternalReleasePostResponse_signature
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return ExternalReleasePostResponse_signature()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .external_release_post_response_signature_meaning import ExternalReleasePostResponse_signature_meaning

        from .external_release_post_response_signature_meaning import ExternalReleasePostResponse_signature_meaning

        fields: dict[str, Callable[[Any], None]] = {
            "meaning": lambda n : setattr(self, 'meaning', n.get_enum_value(ExternalReleasePostResponse_signature_meaning)),
            "signed_at": lambda n : setattr(self, 'signed_at', n.get_datetime_value()),
            "signer_name": lambda n : setattr(self, 'signer_name', n.get_str_value()),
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
        writer.write_enum_value("meaning", self.meaning)
        writer.write_datetime_value("signed_at", self.signed_at)
        writer.write_str_value("signer_name", self.signer_name)
    

