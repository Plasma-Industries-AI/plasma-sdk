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
from warnings import warn

if TYPE_CHECKING:
    from ......models.error_response import ErrorResponse
    from .findings_get_response import FindingsGetResponse

class FindingsRequestBuilder(BaseRequestBuilder):
    """
    Builds and executes requests for operations under /v1/sessions/{id}/results/findings
    """
    def __init__(self,request_adapter: RequestAdapter, path_parameters: Union[str, dict[str, Any]]) -> None:
        """
        Instantiates a new FindingsRequestBuilder and sets the default values.
        param path_parameters: The raw url or the url-template parameters for the request.
        param request_adapter: The request adapter to use to execute the requests.
        Returns: None
        """
        super().__init__(request_adapter, "{+baseurl}/v1/sessions/{id}/results/findings", path_parameters)
    
    async def get(self,request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> Optional[FindingsGetResponse]:
        """
        Returns current findings for the session along with result finality. The path parameter `id` accepts either a live `session_id` or a live claimed `dispatch_id`. Requires `results:read` and an org reviewer role (`owner`, `admin`, or `service_advisor`). Returns `403 forbidden` for a disallowed role. Evidence links (valid for at most 15 minutes) are included only when the caller also holds `results:media`. Completed segmented recordings with confirmed media use a recording-scoped HLS playlist with `delivery: hls`. Past-retention uploaded media remain listed with `url: null` and `expires_at: null`, while missing objects omit only that link.
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: Optional[FindingsGetResponse]
        """
        request_info = self.to_get_request_information(
            request_configuration
        )
        from ......models.error_response import ErrorResponse

        error_mapping: dict[str, type[ParsableFactory]] = {
            "429": ErrorResponse,
            "XXX": ErrorResponse,
        }
        if not self.request_adapter:
            raise Exception("Http core is null") 
        from .findings_get_response import FindingsGetResponse

        return await self.request_adapter.send_async(request_info, FindingsGetResponse, error_mapping)
    
    def to_get_request_information(self,request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> RequestInformation:
        """
        Returns current findings for the session along with result finality. The path parameter `id` accepts either a live `session_id` or a live claimed `dispatch_id`. Requires `results:read` and an org reviewer role (`owner`, `admin`, or `service_advisor`). Returns `403 forbidden` for a disallowed role. Evidence links (valid for at most 15 minutes) are included only when the caller also holds `results:media`. Completed segmented recordings with confirmed media use a recording-scoped HLS playlist with `delivery: hls`. Past-retention uploaded media remain listed with `url: null` and `expires_at: null`, while missing objects omit only that link.
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: RequestInformation
        """
        request_info = RequestInformation(Method.GET, self.url_template, self.path_parameters)
        request_info.configure(request_configuration)
        request_info.headers.try_add("Accept", "application/json")
        return request_info
    
    def with_url(self,raw_url: str) -> FindingsRequestBuilder:
        """
        Returns a request builder with the provided arbitrary URL. Using this method means any other path or query parameters are ignored.
        param raw_url: The raw URL to use for the request builder.
        Returns: FindingsRequestBuilder
        """
        if raw_url is None:
            raise TypeError("raw_url cannot be null.")
        return FindingsRequestBuilder(self.request_adapter, raw_url)
    
    @dataclass
    class FindingsRequestBuilderGetRequestConfiguration(RequestConfiguration[QueryParameters]):
        """
        Configuration for the request such as headers, query parameters, and middleware options.
        """
        warn("This class is deprecated. Please use the generic RequestConfiguration class generated by the generator.", DeprecationWarning)
    

