from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union
from uuid import UUID

if TYPE_CHECKING:
    from .by_external_id_put_request_body_custom_attributes import ByExternalIdPutRequestBody_custom_attributes
    from .by_external_id_put_request_body_operations import ByExternalIdPutRequestBody_operations
    from .by_external_id_put_request_body_status import ByExternalIdPutRequestBody_status

@dataclass
class ByExternalIdPutRequestBody(Parsable):
    # Customer-defined key/value attributes (up to 100 keys, string/number/boolean values); empty object when none.
    custom_attributes: Optional[ByExternalIdPutRequestBody_custom_attributes] = None
    # The operations property
    operations: Optional[list[ByExternalIdPutRequestBody_operations]] = None
    # The part_external_id property
    part_external_id: Optional[str] = None
    # The part_id property
    part_id: Optional[UUID] = None
    # The revision_external_id property
    revision_external_id: Optional[str] = None
    # The revision_id property
    revision_id: Optional[UUID] = None
    # The serial_number property
    serial_number: Optional[str] = None
    # The status property
    status: Optional[ByExternalIdPutRequestBody_status] = None
    # The work_order_number property
    work_order_number: Optional[str] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> ByExternalIdPutRequestBody:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: ByExternalIdPutRequestBody
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return ByExternalIdPutRequestBody()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .by_external_id_put_request_body_custom_attributes import ByExternalIdPutRequestBody_custom_attributes
        from .by_external_id_put_request_body_operations import ByExternalIdPutRequestBody_operations
        from .by_external_id_put_request_body_status import ByExternalIdPutRequestBody_status

        from .by_external_id_put_request_body_custom_attributes import ByExternalIdPutRequestBody_custom_attributes
        from .by_external_id_put_request_body_operations import ByExternalIdPutRequestBody_operations
        from .by_external_id_put_request_body_status import ByExternalIdPutRequestBody_status

        fields: dict[str, Callable[[Any], None]] = {
            "custom_attributes": lambda n : setattr(self, 'custom_attributes', n.get_object_value(ByExternalIdPutRequestBody_custom_attributes)),
            "operations": lambda n : setattr(self, 'operations', n.get_collection_of_object_values(ByExternalIdPutRequestBody_operations)),
            "part_external_id": lambda n : setattr(self, 'part_external_id', n.get_str_value()),
            "part_id": lambda n : setattr(self, 'part_id', n.get_uuid_value()),
            "revision_external_id": lambda n : setattr(self, 'revision_external_id', n.get_str_value()),
            "revision_id": lambda n : setattr(self, 'revision_id', n.get_uuid_value()),
            "serial_number": lambda n : setattr(self, 'serial_number', n.get_str_value()),
            "status": lambda n : setattr(self, 'status', n.get_enum_value(ByExternalIdPutRequestBody_status)),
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
        writer.write_object_value("custom_attributes", self.custom_attributes)
        writer.write_collection_of_object_values("operations", self.operations)
        writer.write_str_value("part_external_id", self.part_external_id)
        writer.write_uuid_value("part_id", self.part_id)
        writer.write_str_value("revision_external_id", self.revision_external_id)
        writer.write_uuid_value("revision_id", self.revision_id)
        writer.write_str_value("serial_number", self.serial_number)
        writer.write_enum_value("status", self.status)
        writer.write_str_value("work_order_number", self.work_order_number)
    

