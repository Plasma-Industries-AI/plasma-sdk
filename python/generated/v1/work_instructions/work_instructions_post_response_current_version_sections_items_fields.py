from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union
from uuid import UUID

if TYPE_CHECKING:
    from .work_instructions_post_response_current_version_sections_items_fields_number_kind import WorkInstructionsPostResponse_current_version_sections_items_fields_number_kind
    from .work_instructions_post_response_current_version_sections_items_fields_numeric_direction import WorkInstructionsPostResponse_current_version_sections_items_fields_numeric_direction
    from .work_instructions_post_response_current_version_sections_items_fields_options import WorkInstructionsPostResponse_current_version_sections_items_fields_options
    from .work_instructions_post_response_current_version_sections_items_fields_required_media_kind import WorkInstructionsPostResponse_current_version_sections_items_fields_required_media_kind
    from .work_instructions_post_response_current_version_sections_items_fields_type import WorkInstructionsPostResponse_current_version_sections_items_fields_type

@dataclass
class WorkInstructionsPostResponse_current_version_sections_items_fields(Parsable):
    # The required property
    required: Optional[bool] = False
    # The decimal_places property
    decimal_places: Optional[int] = None
    # The field_key property
    field_key: Optional[str] = None
    # The green_label property
    green_label: Optional[str] = None
    # The green_max property
    green_max: Optional[float] = None
    # The green_min property
    green_min: Optional[float] = None
    # The id property
    id: Optional[UUID] = None
    # The name property
    name: Optional[str] = None
    # The number_kind property
    number_kind: Optional[WorkInstructionsPostResponse_current_version_sections_items_fields_number_kind] = None
    # The numeric_direction property
    numeric_direction: Optional[WorkInstructionsPostResponse_current_version_sections_items_fields_numeric_direction] = None
    # The options property
    options: Optional[list[WorkInstructionsPostResponse_current_version_sections_items_fields_options]] = None
    # The position property
    position: Optional[int] = None
    # The red_label property
    red_label: Optional[str] = None
    # The required_media_kind property
    required_media_kind: Optional[WorkInstructionsPostResponse_current_version_sections_items_fields_required_media_kind] = None
    # The type property
    type: Optional[WorkInstructionsPostResponse_current_version_sections_items_fields_type] = None
    # The unit property
    unit: Optional[str] = None
    # The yellow_label property
    yellow_label: Optional[str] = None
    # The yellow_max property
    yellow_max: Optional[float] = None
    # The yellow_min property
    yellow_min: Optional[float] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> WorkInstructionsPostResponse_current_version_sections_items_fields:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: WorkInstructionsPostResponse_current_version_sections_items_fields
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return WorkInstructionsPostResponse_current_version_sections_items_fields()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .work_instructions_post_response_current_version_sections_items_fields_number_kind import WorkInstructionsPostResponse_current_version_sections_items_fields_number_kind
        from .work_instructions_post_response_current_version_sections_items_fields_numeric_direction import WorkInstructionsPostResponse_current_version_sections_items_fields_numeric_direction
        from .work_instructions_post_response_current_version_sections_items_fields_options import WorkInstructionsPostResponse_current_version_sections_items_fields_options
        from .work_instructions_post_response_current_version_sections_items_fields_required_media_kind import WorkInstructionsPostResponse_current_version_sections_items_fields_required_media_kind
        from .work_instructions_post_response_current_version_sections_items_fields_type import WorkInstructionsPostResponse_current_version_sections_items_fields_type

        from .work_instructions_post_response_current_version_sections_items_fields_number_kind import WorkInstructionsPostResponse_current_version_sections_items_fields_number_kind
        from .work_instructions_post_response_current_version_sections_items_fields_numeric_direction import WorkInstructionsPostResponse_current_version_sections_items_fields_numeric_direction
        from .work_instructions_post_response_current_version_sections_items_fields_options import WorkInstructionsPostResponse_current_version_sections_items_fields_options
        from .work_instructions_post_response_current_version_sections_items_fields_required_media_kind import WorkInstructionsPostResponse_current_version_sections_items_fields_required_media_kind
        from .work_instructions_post_response_current_version_sections_items_fields_type import WorkInstructionsPostResponse_current_version_sections_items_fields_type

        fields: dict[str, Callable[[Any], None]] = {
            "decimal_places": lambda n : setattr(self, 'decimal_places', n.get_int_value()),
            "field_key": lambda n : setattr(self, 'field_key', n.get_str_value()),
            "green_label": lambda n : setattr(self, 'green_label', n.get_str_value()),
            "green_max": lambda n : setattr(self, 'green_max', n.get_float_value()),
            "green_min": lambda n : setattr(self, 'green_min', n.get_float_value()),
            "id": lambda n : setattr(self, 'id', n.get_uuid_value()),
            "name": lambda n : setattr(self, 'name', n.get_str_value()),
            "number_kind": lambda n : setattr(self, 'number_kind', n.get_enum_value(WorkInstructionsPostResponse_current_version_sections_items_fields_number_kind)),
            "numeric_direction": lambda n : setattr(self, 'numeric_direction', n.get_enum_value(WorkInstructionsPostResponse_current_version_sections_items_fields_numeric_direction)),
            "options": lambda n : setattr(self, 'options', n.get_collection_of_object_values(WorkInstructionsPostResponse_current_version_sections_items_fields_options)),
            "position": lambda n : setattr(self, 'position', n.get_int_value()),
            "red_label": lambda n : setattr(self, 'red_label', n.get_str_value()),
            "required": lambda n : setattr(self, 'required', n.get_bool_value()),
            "required_media_kind": lambda n : setattr(self, 'required_media_kind', n.get_enum_value(WorkInstructionsPostResponse_current_version_sections_items_fields_required_media_kind)),
            "type": lambda n : setattr(self, 'type', n.get_enum_value(WorkInstructionsPostResponse_current_version_sections_items_fields_type)),
            "unit": lambda n : setattr(self, 'unit', n.get_str_value()),
            "yellow_label": lambda n : setattr(self, 'yellow_label', n.get_str_value()),
            "yellow_max": lambda n : setattr(self, 'yellow_max', n.get_float_value()),
            "yellow_min": lambda n : setattr(self, 'yellow_min', n.get_float_value()),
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
        writer.write_int_value("decimal_places", self.decimal_places)
        writer.write_str_value("field_key", self.field_key)
        writer.write_str_value("green_label", self.green_label)
        writer.write_float_value("green_max", self.green_max)
        writer.write_float_value("green_min", self.green_min)
        writer.write_uuid_value("id", self.id)
        writer.write_str_value("name", self.name)
        writer.write_enum_value("number_kind", self.number_kind)
        writer.write_enum_value("numeric_direction", self.numeric_direction)
        writer.write_collection_of_object_values("options", self.options)
        writer.write_int_value("position", self.position)
        writer.write_str_value("red_label", self.red_label)
        writer.write_bool_value("required", self.required)
        writer.write_enum_value("required_media_kind", self.required_media_kind)
        writer.write_enum_value("type", self.type)
        writer.write_str_value("unit", self.unit)
        writer.write_str_value("yellow_label", self.yellow_label)
        writer.write_float_value("yellow_max", self.yellow_max)
        writer.write_float_value("yellow_min", self.yellow_min)
    

