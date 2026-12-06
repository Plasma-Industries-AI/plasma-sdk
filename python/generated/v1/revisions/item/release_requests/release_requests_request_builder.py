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
    from .item.with_request_item_request_builder import WithRequestItemRequestBuilder
    from .release_requests429_error import ReleaseRequests429Error
    from .release_requests4_x_x_error import ReleaseRequests4XXError
    from .release_requests5_x_x_error import ReleaseRequests5XXError
    from .release_requests_post_request_body import ReleaseRequestsPostRequestBody
    from .release_requests_post_response import ReleaseRequestsPostResponse

class ReleaseRequestsRequestBuilder(BaseRequestBuilder):
    """
    Builds and executes requests for operations under /v1/revisions/{-id}/release-requests
    """
    def __init__(self,request_adapter: RequestAdapter, path_parameters: Union[str, dict[str, Any]]) -> None:
        """
        Instantiates a new ReleaseRequestsRequestBuilder and sets the default values.
        param path_parameters: The raw url or the url-template parameters for the request.
        param request_adapter: The request adapter to use to execute the requests.
        Returns: None
        """
        super().__init__(request_adapter, "{+baseurl}/v1/revisions/{%2Did}/release-requests", path_parameters)
    
    def by_request_id(self,request_id: UUID) -> WithRequestItemRequestBuilder:
        """
        Gets an item from the plasma_sdk.v1.revisions.item.releaseRequests.item collection
        param request_id: Unique identifier of the item
        Returns: WithRequestItemRequestBuilder
        """
        if request_id is None:
            raise TypeError("request_id cannot be null.")
        from .item.with_request_item_request_builder import WithRequestItemRequestBuilder

        url_tpl_params = get_path_parameters(self.path_parameters)
        url_tpl_params["requestId"] = request_id
        return WithRequestItemRequestBuilder(self.request_adapter, url_tpl_params)
    
    async def post(self,body: ReleaseRequestsPostRequestBody, request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> Optional[ReleaseRequestsPostResponse]:
        """
        Requires revisions:release and Idempotency-Key. The request expires after 24 hours. Open the signing URL in Plasma to sign.
        param body: The request body
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: Optional[ReleaseRequestsPostResponse]
        """
        if body is None:
            raise TypeError("body cannot be null.")
        request_info = self.to_post_request_information(
            body, request_configuration
        )
        from .release_requests429_error import ReleaseRequests429Error
        from .release_requests4_x_x_error import ReleaseRequests4XXError
        from .release_requests5_x_x_error import ReleaseRequests5XXError

        error_mapping: dict[str, type[ParsableFactory]] = {
            "429": ReleaseRequests429Error,
            "4XX": ReleaseRequests4XXError,
            "5XX": ReleaseRequests5XXError,
        }
        if not self.request_adapter:
            raise Exception("Http core is null") 
        from .release_requests_post_response import ReleaseRequestsPostResponse

        return await self.request_adapter.send_async(request_info, ReleaseRequestsPostResponse, error_mapping)
    
    def to_post_request_information(self,body: ReleaseRequestsPostRequestBody, request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> RequestInformation:
        """
        Requires revisions:release and Idempotency-Key. The request expires after 24 hours. Open the signing URL in Plasma to sign.
        param body: The request body
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: RequestInformation
        """
        if body is None:
            raise TypeError("body cannot be null.")
        request_info = RequestInformation(Method.POST, self.url_template, self.path_parameters)
        request_info.configure(request_configuration)
        request_info.headers.try_add("Accept", "application/json")
        request_info.set_content_from_parsable(self.request_adapter, "application/json", body)
        return request_info
    
    def with_url(self,raw_url: str) -> ReleaseRequestsRequestBuilder:
        """
        Returns a request builder with the provided arbitrary URL. Using this method means any other path or query parameters are ignored.
        param raw_url: The raw URL to use for the request builder.
        Returns: ReleaseRequestsRequestBuilder
        """
        if raw_url is None:
            raise TypeError("raw_url cannot be null.")
        return ReleaseRequestsRequestBuilder(self.request_adapter, raw_url)
    
    @dataclass
    class ReleaseRequestsRequestBuilderPostRequestConfiguration(RequestConfiguration[QueryParameters]):
        """
        Configuration for the request such as headers, query parameters, and middleware options.
        """
        warn("This class is deprecated. Please use the generic RequestConfiguration class generated by the generator.", DeprecationWarning)
    

