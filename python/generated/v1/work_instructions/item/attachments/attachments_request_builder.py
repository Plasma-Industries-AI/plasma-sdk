from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.base_request_builder import BaseRequestBuilder
from kiota_abstractions.base_request_configuration import RequestConfiguration
from kiota_abstractions.default_query_parameters import QueryParameters
from kiota_abstractions.get_path_parameters import get_path_parameters
from kiota_abstractions.method import Method
from kiota_abstractions.request_adapter import RequestAdapter
from kiota_abstractions.request_information import RequestInformation
from kiota_abstractions.request_option import RequestOption
from kiota_abstractions.serialization import Parsable, ParsableFactory
from typing import Any, Optional, TYPE_CHECKING, Union
from uuid import UUID
from warnings import warn

if TYPE_CHECKING:
    from .attachments429_error import Attachments429Error
    from .attachments4_x_x_error import Attachments4XXError
    from .attachments5_x_x_error import Attachments5XXError
    from .attachments_get_response import AttachmentsGetResponse
    from .item.with_attachment_item_request_builder import WithAttachmentItemRequestBuilder
    from .presign.presign_request_builder import PresignRequestBuilder

class AttachmentsRequestBuilder(BaseRequestBuilder):
    """
    Builds and executes requests for operations under /v1/work-instructions/{-id}/attachments
    """
    def __init__(self,request_adapter: RequestAdapter, path_parameters: Union[str, dict[str, Any]]) -> None:
        """
        Instantiates a new AttachmentsRequestBuilder and sets the default values.
        param path_parameters: The raw url or the url-template parameters for the request.
        param request_adapter: The request adapter to use to execute the requests.
        Returns: None
        """
        super().__init__(request_adapter, "{+baseurl}/v1/work-instructions/{%2Did}/attachments", path_parameters)
    
    def by_attachment_id(self,attachment_id: UUID) -> WithAttachmentItemRequestBuilder:
        """
        Gets an item from the plasma_sdk.v1.workInstructions.item.attachments.item collection
        param attachment_id: Unique identifier of the item
        Returns: WithAttachmentItemRequestBuilder
        """
        if attachment_id is None:
            raise TypeError("attachment_id cannot be null.")
        from .item.with_attachment_item_request_builder import WithAttachmentItemRequestBuilder

        url_tpl_params = get_path_parameters(self.path_parameters)
        url_tpl_params["attachmentId"] = attachment_id
        return WithAttachmentItemRequestBuilder(self.request_adapter, url_tpl_params)
    
    async def get(self,request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> Optional[AttachmentsGetResponse]:
        """
        List confirmed attachments on a work instruction
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: Optional[AttachmentsGetResponse]
        """
        request_info = self.to_get_request_information(
            request_configuration
        )
        from .attachments429_error import Attachments429Error
        from .attachments4_x_x_error import Attachments4XXError
        from .attachments5_x_x_error import Attachments5XXError

        error_mapping: dict[str, type[ParsableFactory]] = {
            "429": Attachments429Error,
            "4XX": Attachments4XXError,
            "5XX": Attachments5XXError,
        }
        if not self.request_adapter:
            raise Exception("Http core is null") 
        from .attachments_get_response import AttachmentsGetResponse

        return await self.request_adapter.send_async(request_info, AttachmentsGetResponse, error_mapping)
    
    def to_get_request_information(self,request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> RequestInformation:
        """
        List confirmed attachments on a work instruction
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: RequestInformation
        """
        request_info = RequestInformation(Method.GET, self.url_template, self.path_parameters)
        request_info.configure(request_configuration)
        request_info.headers.try_add("Accept", "application/json")
        return request_info
    
    def with_url(self,raw_url: str) -> AttachmentsRequestBuilder:
        """
        Returns a request builder with the provided arbitrary URL. Using this method means any other path or query parameters are ignored.
        param raw_url: The raw URL to use for the request builder.
        Returns: AttachmentsRequestBuilder
        """
        if raw_url is None:
            raise TypeError("raw_url cannot be null.")
        return AttachmentsRequestBuilder(self.request_adapter, raw_url)
    
    @property
    def presign(self) -> PresignRequestBuilder:
        """
        The presign property
        """
        from .presign.presign_request_builder import PresignRequestBuilder

        return PresignRequestBuilder(self.request_adapter, self.path_parameters)
    
    @dataclass
    class AttachmentsRequestBuilderGetRequestConfiguration(RequestConfiguration[QueryParameters]):
        """
        Configuration for the request such as headers, query parameters, and middleware options.
        """
        warn("This class is deprecated. Please use the generic RequestConfiguration class generated by the generator.", DeprecationWarning)
    

