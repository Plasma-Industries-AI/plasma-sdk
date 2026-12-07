from __future__ import annotations
import datetime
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
    from .by_external_id.by_external_id_request_builder import ByExternalIdRequestBuilder
    from .get_sort_query_parameter_type import GetSortQueryParameterType
    from .get_status_query_parameter_type import GetStatusQueryParameterType
    from .item.work_orders_item_request_builder import WorkOrdersItemRequestBuilder
    from .work_orders_get_response import WorkOrdersGetResponse
    from .work_orders_post_request_body import WorkOrdersPostRequestBody
    from .work_orders_post_response import WorkOrdersPostResponse

class WorkOrdersRequestBuilder(BaseRequestBuilder):
    """
    Builds and executes requests for operations under /v1/work-orders
    """
    def __init__(self,request_adapter: RequestAdapter, path_parameters: Union[str, dict[str, Any]]) -> None:
        """
        Instantiates a new WorkOrdersRequestBuilder and sets the default values.
        param path_parameters: The raw url or the url-template parameters for the request.
        param request_adapter: The request adapter to use to execute the requests.
        Returns: None
        """
        super().__init__(request_adapter, "{+baseurl}/v1/work-orders{?cursor*,limit*,part*,sort*,source_system*,status*,updated_since*}", path_parameters)
    
    def by_id(self,id: UUID) -> WorkOrdersItemRequestBuilder:
        """
        Gets an item from the plasma_sdk.v1.workOrders.item collection
        param id: Unique identifier of the item
        Returns: WorkOrdersItemRequestBuilder
        """
        if id is None:
            raise TypeError("id cannot be null.")
        from .item.work_orders_item_request_builder import WorkOrdersItemRequestBuilder

        url_tpl_params = get_path_parameters(self.path_parameters)
        url_tpl_params["id"] = id
        return WorkOrdersItemRequestBuilder(self.request_adapter, url_tpl_params)
    
    async def get(self,request_configuration: Optional[RequestConfiguration[WorkOrdersRequestBuilderGetQueryParameters]] = None) -> Optional[WorkOrdersGetResponse]:
        """
        Requires work-orders:read. The part and source_system filters accept Plasma IDs. updated_since tracks the work order row only: changes to part and revision labels, the plan name, the owner source name or external IDs do not move it.
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: Optional[WorkOrdersGetResponse]
        """
        request_info = self.to_get_request_information(
            request_configuration
        )
        from ...models.error_response import ErrorResponse

        error_mapping: dict[str, type[ParsableFactory]] = {
            "429": ErrorResponse,
            "XXX": ErrorResponse,
        }
        if not self.request_adapter:
            raise Exception("Http core is null") 
        from .work_orders_get_response import WorkOrdersGetResponse

        return await self.request_adapter.send_async(request_info, WorkOrdersGetResponse, error_mapping)
    
    async def post(self,body: WorkOrdersPostRequestBody, request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> Optional[WorkOrdersPostResponse]:
        """
        Requires work-orders:write. External references use the calling service principal's source system.
        param body: The request body
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: Optional[WorkOrdersPostResponse]
        """
        if body is None:
            raise TypeError("body cannot be null.")
        request_info = self.to_post_request_information(
            body, request_configuration
        )
        from ...models.error_response import ErrorResponse

        error_mapping: dict[str, type[ParsableFactory]] = {
            "400": ErrorResponse,
            "404": ErrorResponse,
            "409": ErrorResponse,
            "429": ErrorResponse,
            "XXX": ErrorResponse,
        }
        if not self.request_adapter:
            raise Exception("Http core is null") 
        from .work_orders_post_response import WorkOrdersPostResponse

        return await self.request_adapter.send_async(request_info, WorkOrdersPostResponse, error_mapping)
    
    def to_get_request_information(self,request_configuration: Optional[RequestConfiguration[WorkOrdersRequestBuilderGetQueryParameters]] = None) -> RequestInformation:
        """
        Requires work-orders:read. The part and source_system filters accept Plasma IDs. updated_since tracks the work order row only: changes to part and revision labels, the plan name, the owner source name or external IDs do not move it.
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: RequestInformation
        """
        request_info = RequestInformation(Method.GET, self.url_template, self.path_parameters)
        request_info.configure(request_configuration)
        request_info.headers.try_add("Accept", "application/json")
        return request_info
    
    def to_post_request_information(self,body: WorkOrdersPostRequestBody, request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> RequestInformation:
        """
        Requires work-orders:write. External references use the calling service principal's source system.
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
    
    def with_url(self,raw_url: str) -> WorkOrdersRequestBuilder:
        """
        Returns a request builder with the provided arbitrary URL. Using this method means any other path or query parameters are ignored.
        param raw_url: The raw URL to use for the request builder.
        Returns: WorkOrdersRequestBuilder
        """
        if raw_url is None:
            raise TypeError("raw_url cannot be null.")
        return WorkOrdersRequestBuilder(self.request_adapter, raw_url)
    
    @property
    def by_external_id(self) -> ByExternalIdRequestBuilder:
        """
        The byExternalId property
        """
        from .by_external_id.by_external_id_request_builder import ByExternalIdRequestBuilder

        return ByExternalIdRequestBuilder(self.request_adapter, self.path_parameters)
    
    @dataclass
    class WorkOrdersRequestBuilderGetQueryParameters():
        """
        Requires work-orders:read. The part and source_system filters accept Plasma IDs. updated_since tracks the work order row only: changes to part and revision labels, the plan name, the owner source name or external IDs do not move it.
        """
        cursor: Optional[str] = None

        limit: Optional[int] = None

        part: Optional[UUID] = None

        sort: Optional[GetSortQueryParameterType] = None

        source_system: Optional[UUID] = None

        status: Optional[GetStatusQueryParameterType] = None

        # Return rows updated after this UTC timestamp and at or before the server settle cutoff. Catch-up can miss transactions that run longer than the settle window. Advance this watermark after finishing an ascending updated_at traversal. A row updated during traversal can reappear. Deduplicate by ID and keep the newest version.
        updated_since: Optional[datetime.datetime] = None

    
    @dataclass
    class WorkOrdersRequestBuilderGetRequestConfiguration(RequestConfiguration[WorkOrdersRequestBuilderGetQueryParameters]):
        """
        Configuration for the request such as headers, query parameters, and middleware options.
        """
        warn("This class is deprecated. Please use the generic RequestConfiguration class generated by the generator.", DeprecationWarning)
    
    @dataclass
    class WorkOrdersRequestBuilderPostRequestConfiguration(RequestConfiguration[QueryParameters]):
        """
        Configuration for the request such as headers, query parameters, and middleware options.
        """
        warn("This class is deprecated. Please use the generic RequestConfiguration class generated by the generator.", DeprecationWarning)
    

