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
    from ...models.error_response import ErrorResponse
    from .import_jobs_post_request_body import ImportJobsPostRequestBody
    from .import_jobs_post_response import ImportJobsPostResponse
    from .item.import_jobs_item_request_builder import ImportJobsItemRequestBuilder

class ImportJobsRequestBuilder(BaseRequestBuilder):
    """
    Builds and executes requests for operations under /v1/import-jobs
    """
    def __init__(self,request_adapter: RequestAdapter, path_parameters: Union[str, dict[str, Any]]) -> None:
        """
        Instantiates a new ImportJobsRequestBuilder and sets the default values.
        param path_parameters: The raw url or the url-template parameters for the request.
        param request_adapter: The request adapter to use to execute the requests.
        Returns: None
        """
        super().__init__(request_adapter, "{+baseurl}/v1/import-jobs", path_parameters)
    
    def by_id(self,id: UUID) -> ImportJobsItemRequestBuilder:
        """
        Gets an item from the plasma_sdk.v1.importJobs.item collection
        param id: Unique identifier of the item
        Returns: ImportJobsItemRequestBuilder
        """
        if id is None:
            raise TypeError("id cannot be null.")
        from .item.import_jobs_item_request_builder import ImportJobsItemRequestBuilder

        url_tpl_params = get_path_parameters(self.path_parameters)
        url_tpl_params["id"] = id
        return ImportJobsItemRequestBuilder(self.request_adapter, url_tpl_params)
    
    async def post(self,body: ImportJobsPostRequestBody, request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> Optional[ImportJobsPostResponse]:
        """
        Requires sync:write and an active source system. Reuse Idempotency-Key to replay a create. Each organization may have up to 5 active import jobs and 100000 pending import rows, including dry runs. Load rows of type work_order require work-orders:write, and work_instruction rows require work-instructions:write. A load row that fails a resource permission check reports insufficient_scope or forbidden in the failed-rows endpoint. For reconciliation, set kind=reconcile. Set dry_run=true to report differences or dry_run=false to apply them. Use one record_type and send payload objects with external_id and fields. For an empty snapshot, send one typed row with payload=null.
        param body: The request body
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: Optional[ImportJobsPostResponse]
        """
        if body is None:
            raise TypeError("body cannot be null.")
        request_info = self.to_post_request_information(
            body, request_configuration
        )
        from ...models.error_response import ErrorResponse

        error_mapping: dict[str, type[ParsableFactory]] = {
            "400": ErrorResponse,
            "409": ErrorResponse,
            "413": ErrorResponse,
            "422": ErrorResponse,
            "429": ErrorResponse,
            "XXX": ErrorResponse,
        }
        if not self.request_adapter:
            raise Exception("Http core is null") 
        from .import_jobs_post_response import ImportJobsPostResponse

        return await self.request_adapter.send_async(request_info, ImportJobsPostResponse, error_mapping)
    
    def to_post_request_information(self,body: ImportJobsPostRequestBody, request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> RequestInformation:
        """
        Requires sync:write and an active source system. Reuse Idempotency-Key to replay a create. Each organization may have up to 5 active import jobs and 100000 pending import rows, including dry runs. Load rows of type work_order require work-orders:write, and work_instruction rows require work-instructions:write. A load row that fails a resource permission check reports insufficient_scope or forbidden in the failed-rows endpoint. For reconciliation, set kind=reconcile. Set dry_run=true to report differences or dry_run=false to apply them. Use one record_type and send payload objects with external_id and fields. For an empty snapshot, send one typed row with payload=null.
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
    
    def with_url(self,raw_url: str) -> ImportJobsRequestBuilder:
        """
        Returns a request builder with the provided arbitrary URL. Using this method means any other path or query parameters are ignored.
        param raw_url: The raw URL to use for the request builder.
        Returns: ImportJobsRequestBuilder
        """
        if raw_url is None:
            raise TypeError("raw_url cannot be null.")
        return ImportJobsRequestBuilder(self.request_adapter, raw_url)
    
    @dataclass
    class ImportJobsRequestBuilderPostRequestConfiguration(RequestConfiguration[QueryParameters]):
        """
        Configuration for the request such as headers, query parameters, and middleware options.
        """
        warn("This class is deprecated. Please use the generic RequestConfiguration class generated by the generator.", DeprecationWarning)
    

