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
    from .by_external_id.by_external_id_request_builder import ByExternalIdRequestBuilder
    from .get_archived_query_parameter_type import GetArchivedQueryParameterType
    from .get_sort_query_parameter_type import GetSortQueryParameterType
    from .item.item_request_builder import ItemRequestBuilder
    from .work_instructions400_error import WorkInstructions400Error
    from .work_instructions409_error import WorkInstructions409Error
    from .work_instructions429_error import WorkInstructions429Error
    from .work_instructions4_x_x_error import WorkInstructions4XXError
    from .work_instructions5_x_x_error import WorkInstructions5XXError
    from .work_instructions_get_response import WorkInstructionsGetResponse
    from .work_instructions_post_request_body import WorkInstructionsPostRequestBody
    from .work_instructions_post_response import WorkInstructionsPostResponse

class WorkInstructionsRequestBuilder(BaseRequestBuilder):
    """
    Builds and executes requests for operations under /v1/work-instructions
    """
    def __init__(self,request_adapter: RequestAdapter, path_parameters: Union[str, dict[str, Any]]) -> None:
        """
        Instantiates a new WorkInstructionsRequestBuilder and sets the default values.
        param path_parameters: The raw url or the url-template parameters for the request.
        param request_adapter: The request adapter to use to execute the requests.
        Returns: None
        """
        super().__init__(request_adapter, "{+baseurl}/v1/work-instructions{?archived*,cursor*,limit*,sort*,source_system*,updated_since*}", path_parameters)
    
    def by_id(self,id: UUID) -> ItemRequestBuilder:
        """
        Gets an item from the plasma_sdk.v1.workInstructions.item collection
        param id: Unique identifier of the item
        Returns: ItemRequestBuilder
        """
        if id is None:
            raise TypeError("id cannot be null.")
        from .item.item_request_builder import ItemRequestBuilder

        url_tpl_params = get_path_parameters(self.path_parameters)
        url_tpl_params["%2Did"] = id
        return ItemRequestBuilder(self.request_adapter, url_tpl_params)
    
    async def get(self,request_configuration: Optional[RequestConfiguration[WorkInstructionsRequestBuilderGetQueryParameters]] = None) -> Optional[WorkInstructionsGetResponse]:
        """
        Requires work-instructions:read. Set archived to true or false to filter by archive status. updated_since and the ETag track the work instruction row only: changes to its part link, owners, external IDs or draft versions do not move them.
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: Optional[WorkInstructionsGetResponse]
        """
        request_info = self.to_get_request_information(
            request_configuration
        )
        from .work_instructions400_error import WorkInstructions400Error
        from .work_instructions409_error import WorkInstructions409Error
        from .work_instructions429_error import WorkInstructions429Error
        from .work_instructions4_x_x_error import WorkInstructions4XXError
        from .work_instructions5_x_x_error import WorkInstructions5XXError

        error_mapping: dict[str, type[ParsableFactory]] = {
            "429": WorkInstructions429Error,
            "4XX": WorkInstructions4XXError,
            "5XX": WorkInstructions5XXError,
        }
        if not self.request_adapter:
            raise Exception("Http core is null") 
        from .work_instructions_get_response import WorkInstructionsGetResponse

        return await self.request_adapter.send_async(request_info, WorkInstructionsGetResponse, error_mapping)
    
    async def post(self,body: WorkInstructionsPostRequestBody, request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> Optional[WorkInstructionsPostResponse]:
        """
        Requires work-instructions:write and the work-instruction editor role. Creates a Plasma-owned instruction.
        param body: The request body
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: Optional[WorkInstructionsPostResponse]
        """
        if body is None:
            raise TypeError("body cannot be null.")
        request_info = self.to_post_request_information(
            body, request_configuration
        )
        from .work_instructions400_error import WorkInstructions400Error
        from .work_instructions409_error import WorkInstructions409Error
        from .work_instructions429_error import WorkInstructions429Error
        from .work_instructions4_x_x_error import WorkInstructions4XXError
        from .work_instructions5_x_x_error import WorkInstructions5XXError

        error_mapping: dict[str, type[ParsableFactory]] = {
            "400": WorkInstructions400Error,
            "409": WorkInstructions409Error,
            "429": WorkInstructions429Error,
            "4XX": WorkInstructions4XXError,
            "5XX": WorkInstructions5XXError,
        }
        if not self.request_adapter:
            raise Exception("Http core is null") 
        from .work_instructions_post_response import WorkInstructionsPostResponse

        return await self.request_adapter.send_async(request_info, WorkInstructionsPostResponse, error_mapping)
    
    def to_get_request_information(self,request_configuration: Optional[RequestConfiguration[WorkInstructionsRequestBuilderGetQueryParameters]] = None) -> RequestInformation:
        """
        Requires work-instructions:read. Set archived to true or false to filter by archive status. updated_since and the ETag track the work instruction row only: changes to its part link, owners, external IDs or draft versions do not move them.
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: RequestInformation
        """
        request_info = RequestInformation(Method.GET, self.url_template, self.path_parameters)
        request_info.configure(request_configuration)
        request_info.headers.try_add("Accept", "application/json")
        return request_info
    
    def to_post_request_information(self,body: WorkInstructionsPostRequestBody, request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> RequestInformation:
        """
        Requires work-instructions:write and the work-instruction editor role. Creates a Plasma-owned instruction.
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
    
    def with_url(self,raw_url: str) -> WorkInstructionsRequestBuilder:
        """
        Returns a request builder with the provided arbitrary URL. Using this method means any other path or query parameters are ignored.
        param raw_url: The raw URL to use for the request builder.
        Returns: WorkInstructionsRequestBuilder
        """
        if raw_url is None:
            raise TypeError("raw_url cannot be null.")
        return WorkInstructionsRequestBuilder(self.request_adapter, raw_url)
    
    @property
    def by_external_id(self) -> ByExternalIdRequestBuilder:
        """
        The byExternalId property
        """
        from .by_external_id.by_external_id_request_builder import ByExternalIdRequestBuilder

        return ByExternalIdRequestBuilder(self.request_adapter, self.path_parameters)
    
    @dataclass
    class WorkInstructionsRequestBuilderGetQueryParameters():
        """
        Requires work-instructions:read. Set archived to true or false to filter by archive status. updated_since and the ETag track the work instruction row only: changes to its part link, owners, external IDs or draft versions do not move them.
        """
        archived: Optional[GetArchivedQueryParameterType] = None

        cursor: Optional[str] = None

        limit: Optional[int] = None

        sort: Optional[GetSortQueryParameterType] = None

        source_system: Optional[UUID] = None

        # Return rows updated after this UTC timestamp and at or before the server settle cutoff. Catch-up can miss transactions that run longer than the settle window. Advance this watermark after finishing an ascending updated_at traversal. A row updated during traversal can reappear. Deduplicate by ID and keep the newest version.
        updated_since: Optional[datetime.datetime] = None

    
    @dataclass
    class WorkInstructionsRequestBuilderGetRequestConfiguration(RequestConfiguration[WorkInstructionsRequestBuilderGetQueryParameters]):
        """
        Configuration for the request such as headers, query parameters, and middleware options.
        """
        warn("This class is deprecated. Please use the generic RequestConfiguration class generated by the generator.", DeprecationWarning)
    
    @dataclass
    class WorkInstructionsRequestBuilderPostRequestConfiguration(RequestConfiguration[QueryParameters]):
        """
        Configuration for the request such as headers, query parameters, and middleware options.
        """
        warn("This class is deprecated. Please use the generic RequestConfiguration class generated by the generator.", DeprecationWarning)
    

