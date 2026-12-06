from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import ComposedTypeWrapper, Parsable, ParseNode, ParseNodeHelper, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .import_jobs_post_request_body_rows_payload_member1 import ImportJobsPostRequestBody_rows_payloadMember1
    from .import_jobs_post_request_body_rows_payload_member2 import ImportJobsPostRequestBody_rows_payloadMember2

@dataclass
class ImportJobsPostRequestBody_rows_payload(ComposedTypeWrapper, Parsable):
    """
    Composed type wrapper for classes bool, float, ImportJobsPostRequestBody_rows_payloadMember1, ImportJobsPostRequestBody_rows_payloadMember2, str
    """
    # Composed type representation for type bool
    boolean: Optional[bool] = None
    # Composed type representation for type float
    double: Optional[float] = None
    # Composed type representation for type ImportJobsPostRequestBody_rows_payloadMember1
    import_jobs_post_request_body_rows_payload_member1: Optional[ImportJobsPostRequestBody_rows_payloadMember1] = None
    # Composed type representation for type ImportJobsPostRequestBody_rows_payloadMember2
    import_jobs_post_request_body_rows_payload_member2: Optional[ImportJobsPostRequestBody_rows_payloadMember2] = None
    # Composed type representation for type str
    string: Optional[str] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> ImportJobsPostRequestBody_rows_payload:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: ImportJobsPostRequestBody_rows_payload
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        result = ImportJobsPostRequestBody_rows_payload()
        if boolean_value := parse_node.get_bool_value():
            result.boolean = boolean_value
        elif double_value := parse_node.get_float_value():
            result.double = double_value
        elif string_value := parse_node.get_str_value():
            result.string = string_value
        else:
            from .import_jobs_post_request_body_rows_payload_member1 import ImportJobsPostRequestBody_rows_payloadMember1

            result.import_jobs_post_request_body_rows_payload_member1 = ImportJobsPostRequestBody_rows_payloadMember1()
            from .import_jobs_post_request_body_rows_payload_member2 import ImportJobsPostRequestBody_rows_payloadMember2

            result.import_jobs_post_request_body_rows_payload_member2 = ImportJobsPostRequestBody_rows_payloadMember2()
        return result
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .import_jobs_post_request_body_rows_payload_member1 import ImportJobsPostRequestBody_rows_payloadMember1
        from .import_jobs_post_request_body_rows_payload_member2 import ImportJobsPostRequestBody_rows_payloadMember2

        if self.import_jobs_post_request_body_rows_payload_member1 or self.import_jobs_post_request_body_rows_payload_member2:
            return ParseNodeHelper.merge_deserializers_for_intersection_wrapper(self.import_jobs_post_request_body_rows_payload_member1, self.import_jobs_post_request_body_rows_payload_member2)
        return {}
    
    def serialize(self,writer: SerializationWriter) -> None:
        """
        Serializes information the current object
        param writer: Serialization writer to use to serialize this model
        Returns: None
        """
        if writer is None:
            raise TypeError("writer cannot be null.")
        if self.boolean:
            writer.write_bool_value(None, self.boolean)
        elif self.double:
            writer.write_float_value(None, self.double)
        elif self.string:
            writer.write_str_value(None, self.string)
        else:
            writer.write_object_value(None, self.import_jobs_post_request_body_rows_payload_member1, self.import_jobs_post_request_body_rows_payload_member2)
    

