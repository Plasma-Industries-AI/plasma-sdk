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
    from .cancel.cancel_request_builder import CancelRequestBuilder
    from .failed_rows.failed_rows_request_builder import FailedRowsRequestBuilder
    from .import_jobs404_error import ImportJobs404Error
    from .import_jobs429_error import ImportJobs429Error
    from .import_jobs4_x_x_error import ImportJobs4XXError
    from .import_jobs5_x_x_error import ImportJobs5XXError
    from .import_jobs_get_response import ImportJobsGetResponse
    from .report.report_request_builder import ReportRequestBuilder

class ImportJobsItemRequestBuilder(BaseRequestBuilder):
    """
    Builds and executes requests for operations under /v1/import-jobs/{id}
    """
    def __init__(self,request_adapter: RequestAdapter, path_parameters: Union[str, dict[str, Any]]) -> None:
        """
        Instantiates a new ImportJobsItemRequestBuilder and sets the default values.
        param path_parameters: The raw url or the url-template parameters for the request.
        param request_adapter: The request adapter to use to execute the requests.
        Returns: None
        """
        super().__init__(request_adapter, "{+baseurl}/v1/import-jobs/{id}", path_parameters)
    
    async def get(self,request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> Optional[ImportJobsGetResponse]:
        """
        Requires sync:read.
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: Optional[ImportJobsGetResponse]
        """
        request_info = self.to_get_request_information(
            request_configuration
        )
        from .import_jobs404_error import ImportJobs404Error
        from .import_jobs429_error import ImportJobs429Error
        from .import_jobs4_x_x_error import ImportJobs4XXError
        from .import_jobs5_x_x_error import ImportJobs5XXError

        error_mapping: dict[str, type[ParsableFactory]] = {
            "404": ImportJobs404Error,
            "429": ImportJobs429Error,
            "4XX": ImportJobs4XXError,
            "5XX": ImportJobs5XXError,
        }
        if not self.request_adapter:
            raise Exception("Http core is null") 
        from .import_jobs_get_response import ImportJobsGetResponse

        return await self.request_adapter.send_async(request_info, ImportJobsGetResponse, error_mapping)
    
    def to_get_request_information(self,request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> RequestInformation:
        """
        Requires sync:read.
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: RequestInformation
        """
        request_info = RequestInformation(Method.GET, self.url_template, self.path_parameters)
        request_info.configure(request_configuration)
        request_info.headers.try_add("Accept", "application/json")
        return request_info
    
    def with_url(self,raw_url: str) -> ImportJobsItemRequestBuilder:
        """
        Returns a request builder with the provided arbitrary URL. Using this method means any other path or query parameters are ignored.
        param raw_url: The raw URL to use for the request builder.
        Returns: ImportJobsItemRequestBuilder
        """
        if raw_url is None:
            raise TypeError("raw_url cannot be null.")
        return ImportJobsItemRequestBuilder(self.request_adapter, raw_url)
    
    @property
    def cancel(self) -> CancelRequestBuilder:
        """
        The cancel property
        """
        from .cancel.cancel_request_builder import CancelRequestBuilder

        return CancelRequestBuilder(self.request_adapter, self.path_parameters)
    
    @property
    def failed_rows(self) -> FailedRowsRequestBuilder:
        """
        The failedRows property
        """
        from .failed_rows.failed_rows_request_builder import FailedRowsRequestBuilder

        return FailedRowsRequestBuilder(self.request_adapter, self.path_parameters)
    
    @property
    def report(self) -> ReportRequestBuilder:
        """
        The report property
        """
        from .report.report_request_builder import ReportRequestBuilder

        return ReportRequestBuilder(self.request_adapter, self.path_parameters)
    
    @dataclass
    class ImportJobsItemRequestBuilderGetRequestConfiguration(RequestConfiguration[QueryParameters]):
        """
        Configuration for the request such as headers, query parameters, and middleware options.
        """
        warn("This class is deprecated. Please use the generic RequestConfiguration class generated by the generator.", DeprecationWarning)
    

