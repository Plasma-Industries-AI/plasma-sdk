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
    from .unarchive400_error import Unarchive400Error
    from .unarchive404_error import Unarchive404Error
    from .unarchive409_error import Unarchive409Error
    from .unarchive412_error import Unarchive412Error
    from .unarchive428_error import Unarchive428Error
    from .unarchive429_error import Unarchive429Error
    from .unarchive4_x_x_error import Unarchive4XXError
    from .unarchive5_x_x_error import Unarchive5XXError
    from .unarchive_post_response import UnarchivePostResponse

class UnarchiveRequestBuilder(BaseRequestBuilder):
    """
    Builds and executes requests for operations under /v1/parts/{id}/unarchive
    """
    def __init__(self,request_adapter: RequestAdapter, path_parameters: Union[str, dict[str, Any]]) -> None:
        """
        Instantiates a new UnarchiveRequestBuilder and sets the default values.
        param path_parameters: The raw url or the url-template parameters for the request.
        param request_adapter: The request adapter to use to execute the requests.
        Returns: None
        """
        super().__init__(request_adapter, "{+baseurl}/v1/parts/{id}/unarchive", path_parameters)
    
    async def post(self,request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> Optional[UnarchivePostResponse]:
        """
        Requires parts:write and permission to edit the owning record. Send no body.
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: Optional[UnarchivePostResponse]
        """
        request_info = self.to_post_request_information(
            request_configuration
        )
        from .unarchive400_error import Unarchive400Error
        from .unarchive404_error import Unarchive404Error
        from .unarchive409_error import Unarchive409Error
        from .unarchive412_error import Unarchive412Error
        from .unarchive428_error import Unarchive428Error
        from .unarchive429_error import Unarchive429Error
        from .unarchive4_x_x_error import Unarchive4XXError
        from .unarchive5_x_x_error import Unarchive5XXError

        error_mapping: dict[str, type[ParsableFactory]] = {
            "400": Unarchive400Error,
            "404": Unarchive404Error,
            "409": Unarchive409Error,
            "412": Unarchive412Error,
            "428": Unarchive428Error,
            "429": Unarchive429Error,
            "4XX": Unarchive4XXError,
            "5XX": Unarchive5XXError,
        }
        if not self.request_adapter:
            raise Exception("Http core is null") 
        from .unarchive_post_response import UnarchivePostResponse

        return await self.request_adapter.send_async(request_info, UnarchivePostResponse, error_mapping)
    
    def to_post_request_information(self,request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> RequestInformation:
        """
        Requires parts:write and permission to edit the owning record. Send no body.
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: RequestInformation
        """
        request_info = RequestInformation(Method.POST, self.url_template, self.path_parameters)
        request_info.configure(request_configuration)
        request_info.headers.try_add("Accept", "application/json")
        return request_info
    
    def with_url(self,raw_url: str) -> UnarchiveRequestBuilder:
        """
        Returns a request builder with the provided arbitrary URL. Using this method means any other path or query parameters are ignored.
        param raw_url: The raw URL to use for the request builder.
        Returns: UnarchiveRequestBuilder
        """
        if raw_url is None:
            raise TypeError("raw_url cannot be null.")
        return UnarchiveRequestBuilder(self.request_adapter, raw_url)
    
    @dataclass
    class UnarchiveRequestBuilderPostRequestConfiguration(RequestConfiguration[QueryParameters]):
        """
        Configuration for the request such as headers, query parameters, and middleware options.
        """
        warn("This class is deprecated. Please use the generic RequestConfiguration class generated by the generator.", DeprecationWarning)
    

