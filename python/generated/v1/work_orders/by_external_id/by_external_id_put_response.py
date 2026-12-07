from __future__ import annotations
import datetime
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union
from uuid import UUID

if TYPE_CHECKING:
    from .by_external_id_put_response_custom_attributes import ByExternalIdPutResponse_custom_attributes
    from .by_external_id_put_response_external_ids import ByExternalIdPutResponse_external_ids
    from .by_external_id_put_response_operations_snapshot import ByExternalIdPutResponse_operations_snapshot
    from .by_external_id_put_response_part import ByExternalIdPutResponse_part
    from .by_external_id_put_response_plan import ByExternalIdPutResponse_plan
    from .by_external_id_put_response_status import ByExternalIdPutResponse_status

@dataclass
class ByExternalIdPutResponse(Parsable):
    # True when the caller may edit this record under its current state, role, and ownership policy.
    can_edit: Optional[bool] = None
    # The created_at property
    created_at: Optional[datetime.datetime] = None
    # Customer-defined key/value attributes (up to 100 keys, string/number/boolean values); empty object when none.
    custom_attributes: Optional[ByExternalIdPutResponse_custom_attributes] = None
    # External system identifiers mapped to this record; empty array when none.
    external_ids: Optional[list[ByExternalIdPutResponse_external_ids]] = None
    # The id property
    id: Optional[UUID] = None
    # The operations_snapshot property
    operations_snapshot: Optional[list[ByExternalIdPutResponse_operations_snapshot]] = None
    # Display name of the owning external source system; null when Plasma owns the record.
    owner_source_name: Optional[str] = None
    # The part property
    part: Optional[ByExternalIdPutResponse_part] = None
    # The plan property
    plan: Optional[ByExternalIdPutResponse_plan] = None
    # The serial_number property
    serial_number: Optional[str] = None
    # Owning external source system UUID; null when Plasma owns the record.
    source_system_id: Optional[UUID] = None
    # The status property
    status: Optional[ByExternalIdPutResponse_status] = None
    # The updated_at property
    updated_at: Optional[datetime.datetime] = None
    # The work_order_number property
    work_order_number: Optional[str] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> ByExternalIdPutResponse:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: ByExternalIdPutResponse
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return ByExternalIdPutResponse()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .by_external_id_put_response_custom_attributes import ByExternalIdPutResponse_custom_attributes
        from .by_external_id_put_response_external_ids import ByExternalIdPutResponse_external_ids
        from .by_external_id_put_response_operations_snapshot import ByExternalIdPutResponse_operations_snapshot
        from .by_external_id_put_response_part import ByExternalIdPutResponse_part
        from .by_external_id_put_response_plan import ByExternalIdPutResponse_plan
        from .by_external_id_put_response_status import ByExternalIdPutResponse_status

        from .by_external_id_put_response_custom_attributes import ByExternalIdPutResponse_custom_attributes
        from .by_external_id_put_response_external_ids import ByExternalIdPutResponse_external_ids
        from .by_external_id_put_response_operations_snapshot import ByExternalIdPutResponse_operations_snapshot
        from .by_external_id_put_response_part import ByExternalIdPutResponse_part
        from .by_external_id_put_response_plan import ByExternalIdPutResponse_plan
        from .by_external_id_put_response_status import ByExternalIdPutResponse_status

        fields: dict[str, Callable[[Any], None]] = {
            "can_edit": lambda n : setattr(self, 'can_edit', n.get_bool_value()),
            "created_at": lambda n : setattr(self, 'created_at', n.get_datetime_value()),
            "custom_attributes": lambda n : setattr(self, 'custom_attributes', n.get_object_value(ByExternalIdPutResponse_custom_attributes)),
            "external_ids": lambda n : setattr(self, 'external_ids', n.get_collection_of_object_values(ByExternalIdPutResponse_external_ids)),
            "id": lambda n : setattr(self, 'id', n.get_uuid_value()),
            "operations_snapshot": lambda n : setattr(self, 'operations_snapshot', n.get_collection_of_object_values(ByExternalIdPutResponse_operations_snapshot)),
            "owner_source_name": lambda n : setattr(self, 'owner_source_name', n.get_str_value()),
            "part": lambda n : setattr(self, 'part', n.get_object_value(ByExternalIdPutResponse_part)),
            "plan": lambda n : setattr(self, 'plan', n.get_object_value(ByExternalIdPutResponse_plan)),
            "serial_number": lambda n : setattr(self, 'serial_number', n.get_str_value()),
            "source_system_id": lambda n : setattr(self, 'source_system_id', n.get_uuid_value()),
            "status": lambda n : setattr(self, 'status', n.get_enum_value(ByExternalIdPutResponse_status)),
            "updated_at": lambda n : setattr(self, 'updated_at', n.get_datetime_value()),
            "work_order_number": lambda n : setattr(self, 'work_order_number', n.get_str_value()),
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
        writer.write_bool_value("can_edit", self.can_edit)
        writer.write_datetime_value("created_at", self.created_at)
        writer.write_object_value("custom_attributes", self.custom_attributes)
        writer.write_collection_of_object_values("external_ids", self.external_ids)
        writer.write_uuid_value("id", self.id)
        writer.write_collection_of_object_values("operations_snapshot", self.operations_snapshot)
        writer.write_str_value("owner_source_name", self.owner_source_name)
        writer.write_object_value("part", self.part)
        writer.write_object_value("plan", self.plan)
        writer.write_str_value("serial_number", self.serial_number)
        writer.write_uuid_value("source_system_id", self.source_system_id)
        writer.write_enum_value("status", self.status)
        writer.write_datetime_value("updated_at", self.updated_at)
        writer.write_str_value("work_order_number", self.work_order_number)
    

