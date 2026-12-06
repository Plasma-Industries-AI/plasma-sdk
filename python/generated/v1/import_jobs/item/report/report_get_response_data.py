from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import ComposedTypeWrapper, Parsable, ParseNode, ParseNodeHelper, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .report_get_response_data_member1 import ReportGetResponse_dataMember1
    from .report_get_response_data_member2 import ReportGetResponse_dataMember2
    from .report_get_response_data_member3 import ReportGetResponse_dataMember3

@dataclass
class ReportGetResponse_data(ComposedTypeWrapper, Parsable):
    """
    Composed type wrapper for classes ReportGetResponse_dataMember1, ReportGetResponse_dataMember2, ReportGetResponse_dataMember3
    """
    # Composed type representation for type ReportGetResponse_dataMember1
    report_get_response_data_member1: Optional[ReportGetResponse_dataMember1] = None
    # Composed type representation for type ReportGetResponse_dataMember2
    report_get_response_data_member2: Optional[ReportGetResponse_dataMember2] = None
    # Composed type representation for type ReportGetResponse_dataMember3
    report_get_response_data_member3: Optional[ReportGetResponse_dataMember3] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> ReportGetResponse_data:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: ReportGetResponse_data
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        result = ReportGetResponse_data()
        from .report_get_response_data_member1 import ReportGetResponse_dataMember1

        result.report_get_response_data_member1 = ReportGetResponse_dataMember1()
        from .report_get_response_data_member2 import ReportGetResponse_dataMember2

        result.report_get_response_data_member2 = ReportGetResponse_dataMember2()
        from .report_get_response_data_member3 import ReportGetResponse_dataMember3

        result.report_get_response_data_member3 = ReportGetResponse_dataMember3()
        return result
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .report_get_response_data_member1 import ReportGetResponse_dataMember1
        from .report_get_response_data_member2 import ReportGetResponse_dataMember2
        from .report_get_response_data_member3 import ReportGetResponse_dataMember3

        if self.report_get_response_data_member1 or self.report_get_response_data_member2 or self.report_get_response_data_member3:
            return ParseNodeHelper.merge_deserializers_for_intersection_wrapper(self.report_get_response_data_member1, self.report_get_response_data_member2, self.report_get_response_data_member3)
        return {}
    
    def serialize(self,writer: SerializationWriter) -> None:
        """
        Serializes information the current object
        param writer: Serialization writer to use to serialize this model
        Returns: None
        """
        if writer is None:
            raise TypeError("writer cannot be null.")
        writer.write_object_value(None, self.report_get_response_data_member1, self.report_get_response_data_member2, self.report_get_response_data_member3)
    

