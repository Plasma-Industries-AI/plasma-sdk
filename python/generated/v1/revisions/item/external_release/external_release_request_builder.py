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
    from .external_release400_error import ExternalRelease400Error
    from .external_release403_error import ExternalRelease403Error
    from .external_release404_error import ExternalRelease404Error
    from .external_release409_error import ExternalRelease409Error
    from .external_release422_error import ExternalRelease422Error
    from .external_release429_error import ExternalRelease429Error
    from .external_release4_x_x_error import ExternalRelease4XXError
    from .external_release5_x_x_error import ExternalRelease5XXError
    from .external_release_post_request_body import ExternalReleasePostRequestBody
    from .external_release_post_response import ExternalReleasePostResponse

class ExternalReleaseRequestBuilder(BaseRequestBuilder):
    """
    Builds and executes requests for operations under /v1/revisions/{-id}/external-release
    """
    def __init__(self,request_adapter: RequestAdapter, path_parameters: Union[str, dict[str, Any]]) -> None:
        """
        Instantiates a new ExternalReleaseRequestBuilder and sets the default values.
        param path_parameters: The raw url or the url-template parameters for the request.
        param request_adapter: The request adapter to use to execute the requests.
        Returns: None
        """
        super().__init__(request_adapter, "{+baseurl}/v1/revisions/{%2Did}/external-release", path_parameters)
    
    async def post(self,body: ExternalReleasePostRequestBody, request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> Optional[ExternalReleasePostResponse]:
        """
        Requires revisions:release and a service principal whose source system owns the part and its revisions. Send the oldest release first. Older dates return 409 external_release_out_of_order. A concurrent release returns 409 revision_busy. Reuse Idempotency-Key with the same payload to replay a success.
        param body: The request body
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: Optional[ExternalReleasePostResponse]
        """
        if body is None:
            raise TypeError("body cannot be null.")
        request_info = self.to_post_request_information(
            body, request_configuration
        )
        from .external_release400_error import ExternalRelease400Error
        from .external_release403_error import ExternalRelease403Error
        from .external_release404_error import ExternalRelease404Error
        from .external_release409_error import ExternalRelease409Error
        from .external_release422_error import ExternalRelease422Error
        from .external_release429_error import ExternalRelease429Error
        from .external_release4_x_x_error import ExternalRelease4XXError
        from .external_release5_x_x_error import ExternalRelease5XXError

        error_mapping: dict[str, type[ParsableFactory]] = {
            "400": ExternalRelease400Error,
            "403": ExternalRelease403Error,
            "404": ExternalRelease404Error,
            "409": ExternalRelease409Error,
            "422": ExternalRelease422Error,
            "429": ExternalRelease429Error,
            "4XX": ExternalRelease4XXError,
            "5XX": ExternalRelease5XXError,
        }
        if not self.request_adapter:
            raise Exception("Http core is null") 
        from .external_release_post_response import ExternalReleasePostResponse

        return await self.request_adapter.send_async(request_info, ExternalReleasePostResponse, error_mapping)
    
    def to_post_request_information(self,body: ExternalReleasePostRequestBody, request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> RequestInformation:
        """
        Requires revisions:release and a service principal whose source system owns the part and its revisions. Send the oldest release first. Older dates return 409 external_release_out_of_order. A concurrent release returns 409 revision_busy. Reuse Idempotency-Key with the same payload to replay a success.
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
    
    def with_url(self,raw_url: str) -> ExternalReleaseRequestBuilder:
        """
        Returns a request builder with the provided arbitrary URL. Using this method means any other path or query parameters are ignored.
        param raw_url: The raw URL to use for the request builder.
        Returns: ExternalReleaseRequestBuilder
        """
        if raw_url is None:
            raise TypeError("raw_url cannot be null.")
        return ExternalReleaseRequestBuilder(self.request_adapter, raw_url)
    
    @dataclass
    class ExternalReleaseRequestBuilderPostRequestConfiguration(RequestConfiguration[QueryParameters]):
        """
        Configuration for the request such as headers, query parameters, and middleware options.
        """
        warn("This class is deprecated. Please use the generic RequestConfiguration class generated by the generator.", DeprecationWarning)
    

