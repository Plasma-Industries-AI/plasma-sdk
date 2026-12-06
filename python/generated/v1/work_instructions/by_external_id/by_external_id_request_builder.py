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
    from .by_external_id400_error import ByExternalId400Error
    from .by_external_id404_error import ByExternalId404Error
    from .by_external_id409_error import ByExternalId409Error
    from .by_external_id412_error import ByExternalId412Error
    from .by_external_id428_error import ByExternalId428Error
    from .by_external_id429_error import ByExternalId429Error
    from .by_external_id4_x_x_error import ByExternalId4XXError
    from .by_external_id5_x_x_error import ByExternalId5XXError
    from .by_external_id_put_request_body import ByExternalIdPutRequestBody
    from .by_external_id_put_response import ByExternalIdPutResponse

class ByExternalIdRequestBuilder(BaseRequestBuilder):
    """
    Builds and executes requests for operations under /v1/work-instructions/by-external-id
    """
    def __init__(self,request_adapter: RequestAdapter, path_parameters: Union[str, dict[str, Any]]) -> None:
        """
        Instantiates a new ByExternalIdRequestBuilder and sets the default values.
        param path_parameters: The raw url or the url-template parameters for the request.
        param request_adapter: The request adapter to use to execute the requests.
        Returns: None
        """
        super().__init__(request_adapter, "{+baseurl}/v1/work-instructions/by-external-id?external_id={external_id}", path_parameters)
    
    async def put(self,body: ByExternalIdPutRequestBody, request_configuration: Optional[RequestConfiguration[ByExternalIdRequestBuilderPutQueryParameters]] = None) -> Optional[ByExternalIdPutResponse]:
        """
        Requires work-instructions:write and a service principal bound to an active source system. A new instruction is owned by that source system and receives a generated stable key. If-Match is required for an existing live mapping. A version-changing update with a pending draft returns 409.
        param body: The request body
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: Optional[ByExternalIdPutResponse]
        """
        if body is None:
            raise TypeError("body cannot be null.")
        request_info = self.to_put_request_information(
            body, request_configuration
        )
        from .by_external_id400_error import ByExternalId400Error
        from .by_external_id404_error import ByExternalId404Error
        from .by_external_id409_error import ByExternalId409Error
        from .by_external_id412_error import ByExternalId412Error
        from .by_external_id428_error import ByExternalId428Error
        from .by_external_id429_error import ByExternalId429Error
        from .by_external_id4_x_x_error import ByExternalId4XXError
        from .by_external_id5_x_x_error import ByExternalId5XXError

        error_mapping: dict[str, type[ParsableFactory]] = {
            "400": ByExternalId400Error,
            "404": ByExternalId404Error,
            "409": ByExternalId409Error,
            "412": ByExternalId412Error,
            "428": ByExternalId428Error,
            "429": ByExternalId429Error,
            "4XX": ByExternalId4XXError,
            "5XX": ByExternalId5XXError,
        }
        if not self.request_adapter:
            raise Exception("Http core is null") 
        from .by_external_id_put_response import ByExternalIdPutResponse

        return await self.request_adapter.send_async(request_info, ByExternalIdPutResponse, error_mapping)
    
    def to_put_request_information(self,body: ByExternalIdPutRequestBody, request_configuration: Optional[RequestConfiguration[ByExternalIdRequestBuilderPutQueryParameters]] = None) -> RequestInformation:
        """
        Requires work-instructions:write and a service principal bound to an active source system. A new instruction is owned by that source system and receives a generated stable key. If-Match is required for an existing live mapping. A version-changing update with a pending draft returns 409.
        param body: The request body
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: RequestInformation
        """
        if body is None:
            raise TypeError("body cannot be null.")
        request_info = RequestInformation(Method.PUT, self.url_template, self.path_parameters)
        request_info.configure(request_configuration)
        request_info.headers.try_add("Accept", "application/json")
        request_info.set_content_from_parsable(self.request_adapter, "application/json", body)
        return request_info
    
    def with_url(self,raw_url: str) -> ByExternalIdRequestBuilder:
        """
        Returns a request builder with the provided arbitrary URL. Using this method means any other path or query parameters are ignored.
        param raw_url: The raw URL to use for the request builder.
        Returns: ByExternalIdRequestBuilder
        """
        if raw_url is None:
            raise TypeError("raw_url cannot be null.")
        return ByExternalIdRequestBuilder(self.request_adapter, raw_url)
    
    @dataclass
    class ByExternalIdRequestBuilderPutQueryParameters():
        """
        Requires work-instructions:write and a service principal bound to an active source system. A new instruction is owned by that source system and receives a generated stable key. If-Match is required for an existing live mapping. A version-changing update with a pending draft returns 409.
        """
        # Verbatim, case-sensitive identifier in the calling source system (1–512 UTF-16 code units).
        external_id: Optional[str] = None

    
    @dataclass
    class ByExternalIdRequestBuilderPutRequestConfiguration(RequestConfiguration[ByExternalIdRequestBuilderPutQueryParameters]):
        """
        Configuration for the request such as headers, query parameters, and middleware options.
        """
        warn("This class is deprecated. Please use the generic RequestConfiguration class generated by the generator.", DeprecationWarning)
    

