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
    from .with_version404_error import WithVersion404Error
    from .with_version429_error import WithVersion429Error
    from .with_version4_x_x_error import WithVersion4XXError
    from .with_version5_x_x_error import WithVersion5XXError
    from .with_version_get_response import WithVersionGetResponse

class WithVersionItemRequestBuilder(BaseRequestBuilder):
    """
    Builds and executes requests for operations under /v1/work-instructions/{-id}/versions/{versionId}
    """
    def __init__(self,request_adapter: RequestAdapter, path_parameters: Union[str, dict[str, Any]]) -> None:
        """
        Instantiates a new WithVersionItemRequestBuilder and sets the default values.
        param path_parameters: The raw url or the url-template parameters for the request.
        param request_adapter: The request adapter to use to execute the requests.
        Returns: None
        """
        super().__init__(request_adapter, "{+baseurl}/v1/work-instructions/{%2Did}/versions/{versionId}", path_parameters)
    
    async def get(self,request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> Optional[WithVersionGetResponse]:
        """
        Requires work-instructions:read. Draft versions are only visible to work-instruction editors. The ETag is the parent work instruction's updated_at, the same token the detail route returns. updated_since and the ETag track the work instruction row only: changes to its part link, owners, external IDs or draft versions do not move them.
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: Optional[WithVersionGetResponse]
        """
        request_info = self.to_get_request_information(
            request_configuration
        )
        from .with_version404_error import WithVersion404Error
        from .with_version429_error import WithVersion429Error
        from .with_version4_x_x_error import WithVersion4XXError
        from .with_version5_x_x_error import WithVersion5XXError

        error_mapping: dict[str, type[ParsableFactory]] = {
            "404": WithVersion404Error,
            "429": WithVersion429Error,
            "4XX": WithVersion4XXError,
            "5XX": WithVersion5XXError,
        }
        if not self.request_adapter:
            raise Exception("Http core is null") 
        from .with_version_get_response import WithVersionGetResponse

        return await self.request_adapter.send_async(request_info, WithVersionGetResponse, error_mapping)
    
    def to_get_request_information(self,request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> RequestInformation:
        """
        Requires work-instructions:read. Draft versions are only visible to work-instruction editors. The ETag is the parent work instruction's updated_at, the same token the detail route returns. updated_since and the ETag track the work instruction row only: changes to its part link, owners, external IDs or draft versions do not move them.
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: RequestInformation
        """
        request_info = RequestInformation(Method.GET, self.url_template, self.path_parameters)
        request_info.configure(request_configuration)
        request_info.headers.try_add("Accept", "application/json")
        return request_info
    
    def with_url(self,raw_url: str) -> WithVersionItemRequestBuilder:
        """
        Returns a request builder with the provided arbitrary URL. Using this method means any other path or query parameters are ignored.
        param raw_url: The raw URL to use for the request builder.
        Returns: WithVersionItemRequestBuilder
        """
        if raw_url is None:
            raise TypeError("raw_url cannot be null.")
        return WithVersionItemRequestBuilder(self.request_adapter, raw_url)
    
    @dataclass
    class WithVersionItemRequestBuilderGetRequestConfiguration(RequestConfiguration[QueryParameters]):
        """
        Configuration for the request such as headers, query parameters, and middleware options.
        """
        warn("This class is deprecated. Please use the generic RequestConfiguration class generated by the generator.", DeprecationWarning)
    

