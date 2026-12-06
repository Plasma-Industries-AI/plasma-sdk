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
    from .report400_error import Report400Error
    from .report404_error import Report404Error
    from .report409_error import Report409Error
    from .report429_error import Report429Error
    from .report4_x_x_error import Report4XXError
    from .report5_x_x_error import Report5XXError
    from .report_get_response import ReportGetResponse

class ReportRequestBuilder(BaseRequestBuilder):
    """
    Builds and executes requests for operations under /v1/import-jobs/{id}/report
    """
    def __init__(self,request_adapter: RequestAdapter, path_parameters: Union[str, dict[str, Any]]) -> None:
        """
        Instantiates a new ReportRequestBuilder and sets the default values.
        param path_parameters: The raw url or the url-template parameters for the request.
        param request_adapter: The request adapter to use to execute the requests.
        Returns: None
        """
        super().__init__(request_adapter, "{+baseurl}/v1/import-jobs/{id}/report{?cursor*,limit*}", path_parameters)
    
    async def get(self,request_configuration: Optional[RequestConfiguration[ReportRequestBuilderGetQueryParameters]] = None) -> Optional[ReportGetResponse]:
        """
        Requires sync:read. Returns 409 until the job succeeds or if it terminates without a completed report.
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: Optional[ReportGetResponse]
        """
        request_info = self.to_get_request_information(
            request_configuration
        )
        from .report400_error import Report400Error
        from .report404_error import Report404Error
        from .report409_error import Report409Error
        from .report429_error import Report429Error
        from .report4_x_x_error import Report4XXError
        from .report5_x_x_error import Report5XXError

        error_mapping: dict[str, type[ParsableFactory]] = {
            "400": Report400Error,
            "404": Report404Error,
            "409": Report409Error,
            "429": Report429Error,
            "4XX": Report4XXError,
            "5XX": Report5XXError,
        }
        if not self.request_adapter:
            raise Exception("Http core is null") 
        from .report_get_response import ReportGetResponse

        return await self.request_adapter.send_async(request_info, ReportGetResponse, error_mapping)
    
    def to_get_request_information(self,request_configuration: Optional[RequestConfiguration[ReportRequestBuilderGetQueryParameters]] = None) -> RequestInformation:
        """
        Requires sync:read. Returns 409 until the job succeeds or if it terminates without a completed report.
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: RequestInformation
        """
        request_info = RequestInformation(Method.GET, self.url_template, self.path_parameters)
        request_info.configure(request_configuration)
        request_info.headers.try_add("Accept", "application/json")
        return request_info
    
    def with_url(self,raw_url: str) -> ReportRequestBuilder:
        """
        Returns a request builder with the provided arbitrary URL. Using this method means any other path or query parameters are ignored.
        param raw_url: The raw URL to use for the request builder.
        Returns: ReportRequestBuilder
        """
        if raw_url is None:
            raise TypeError("raw_url cannot be null.")
        return ReportRequestBuilder(self.request_adapter, raw_url)
    
    @dataclass
    class ReportRequestBuilderGetQueryParameters():
        """
        Requires sync:read. Returns 409 until the job succeeds or if it terminates without a completed report.
        """
        cursor: Optional[str] = None

        limit: Optional[int] = None

    
    @dataclass
    class ReportRequestBuilderGetRequestConfiguration(RequestConfiguration[ReportRequestBuilderGetQueryParameters]):
        """
        Configuration for the request such as headers, query parameters, and middleware options.
        """
        warn("This class is deprecated. Please use the generic RequestConfiguration class generated by the generator.", DeprecationWarning)
    

