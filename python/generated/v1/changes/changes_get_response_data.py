from __future__ import annotations
import datetime
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union
from uuid import UUID

if TYPE_CHECKING:
    from .changes_get_response_data_op import ChangesGetResponse_data_op
    from .changes_get_response_data_record_type import ChangesGetResponse_data_record_type

@dataclass
class ChangesGetResponse_data(Parsable):
    # The changed_at property
    changed_at: Optional[datetime.datetime] = None
    # The id property
    id: Optional[str] = None
    # The op property
    op: Optional[ChangesGetResponse_data_op] = None
    # The record_id property
    record_id: Optional[UUID] = None
    # Session rows signal dispatch claims and changes to session status, report finality, or visibility. Results content that is not final can change without a feed row.
    record_type: Optional[ChangesGetResponse_data_record_type] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> ChangesGetResponse_data:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: ChangesGetResponse_data
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return ChangesGetResponse_data()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .changes_get_response_data_op import ChangesGetResponse_data_op
        from .changes_get_response_data_record_type import ChangesGetResponse_data_record_type

        from .changes_get_response_data_op import ChangesGetResponse_data_op
        from .changes_get_response_data_record_type import ChangesGetResponse_data_record_type

        fields: dict[str, Callable[[Any], None]] = {
            "changed_at": lambda n : setattr(self, 'changed_at', n.get_datetime_value()),
            "id": lambda n : setattr(self, 'id', n.get_str_value()),
            "op": lambda n : setattr(self, 'op', n.get_enum_value(ChangesGetResponse_data_op)),
            "record_id": lambda n : setattr(self, 'record_id', n.get_uuid_value()),
            "record_type": lambda n : setattr(self, 'record_type', n.get_enum_value(ChangesGetResponse_data_record_type)),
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
        writer.write_datetime_value("changed_at", self.changed_at)
        writer.write_str_value("id", self.id)
        writer.write_enum_value("op", self.op)
        writer.write_uuid_value("record_id", self.record_id)
        writer.write_enum_value("record_type", self.record_type)
    

