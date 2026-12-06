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
    from .item.parts_item_request_builder import PartsItemRequestBuilder
    from .parts400_error import Parts400Error
    from .parts409_error import Parts409Error
    from .parts429_error import Parts429Error
    from .parts4_x_x_error import Parts4XXError
    from .parts5_x_x_error import Parts5XXError
    from .parts_get_response import PartsGetResponse
    from .parts_post_request_body import PartsPostRequestBody
    from .parts_post_response import PartsPostResponse

class PartsRequestBuilder(BaseRequestBuilder):
    """
    Builds and executes requests for operations under /v1/parts
    """
    def __init__(self,request_adapter: RequestAdapter, path_parameters: Union[str, dict[str, Any]]) -> None:
        """
        Instantiates a new PartsRequestBuilder and sets the default values.
        param path_parameters: The raw url or the url-template parameters for the request.
        param request_adapter: The request adapter to use to execute the requests.
        Returns: None
        """
        super().__init__(request_adapter, "{+baseurl}/v1/parts{?archived*,cursor*,limit*,part_number*,sort*,source_system*,updated_since*}", path_parameters)
    
    def by_id(self,id: UUID) -> PartsItemRequestBuilder:
        """
        Gets an item from the plasma_sdk.v1.parts.item collection
        param id: Unique identifier of the item
        Returns: PartsItemRequestBuilder
        """
        if id is None:
            raise TypeError("id cannot be null.")
        from .item.parts_item_request_builder import PartsItemRequestBuilder

        url_tpl_params = get_path_parameters(self.path_parameters)
        url_tpl_params["id"] = id
        return PartsItemRequestBuilder(self.request_adapter, url_tpl_params)
    
    async def get(self,request_configuration: Optional[RequestConfiguration[PartsRequestBuilderGetQueryParameters]] = None) -> Optional[PartsGetResponse]:
        """
        Requires parts:read. Returns active and archived parts unless archived is specified. part_number matches the whole part number and ignores case. updated_since tracks the part row only: changes to revision labels or external IDs do not move it.
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: Optional[PartsGetResponse]
        """
        request_info = self.to_get_request_information(
            request_configuration
        )
        from .parts400_error import Parts400Error
        from .parts409_error import Parts409Error
        from .parts429_error import Parts429Error
        from .parts4_x_x_error import Parts4XXError
        from .parts5_x_x_error import Parts5XXError

        error_mapping: dict[str, type[ParsableFactory]] = {
            "429": Parts429Error,
            "4XX": Parts4XXError,
            "5XX": Parts5XXError,
        }
        if not self.request_adapter:
            raise Exception("Http core is null") 
        from .parts_get_response import PartsGetResponse

        return await self.request_adapter.send_async(request_info, PartsGetResponse, error_mapping)
    
    async def post(self,body: PartsPostRequestBody, request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> Optional[PartsPostResponse]:
        """
        Requires parts:write. Creates a Plasma-owned part with its initial draft revision.
        param body: The request body
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: Optional[PartsPostResponse]
        """
        if body is None:
            raise TypeError("body cannot be null.")
        request_info = self.to_post_request_information(
            body, request_configuration
        )
        from .parts400_error import Parts400Error
        from .parts409_error import Parts409Error
        from .parts429_error import Parts429Error
        from .parts4_x_x_error import Parts4XXError
        from .parts5_x_x_error import Parts5XXError

        error_mapping: dict[str, type[ParsableFactory]] = {
            "400": Parts400Error,
            "409": Parts409Error,
            "429": Parts429Error,
            "4XX": Parts4XXError,
            "5XX": Parts5XXError,
        }
        if not self.request_adapter:
            raise Exception("Http core is null") 
        from .parts_post_response import PartsPostResponse

        return await self.request_adapter.send_async(request_info, PartsPostResponse, error_mapping)
    
    def to_get_request_information(self,request_configuration: Optional[RequestConfiguration[PartsRequestBuilderGetQueryParameters]] = None) -> RequestInformation:
        """
        Requires parts:read. Returns active and archived parts unless archived is specified. part_number matches the whole part number and ignores case. updated_since tracks the part row only: changes to revision labels or external IDs do not move it.
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: RequestInformation
        """
        request_info = RequestInformation(Method.GET, self.url_template, self.path_parameters)
        request_info.configure(request_configuration)
        request_info.headers.try_add("Accept", "application/json")
        return request_info
    
    def to_post_request_information(self,body: PartsPostRequestBody, request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> RequestInformation:
        """
        Requires parts:write. Creates a Plasma-owned part with its initial draft revision.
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
    
    def with_url(self,raw_url: str) -> PartsRequestBuilder:
        """
        Returns a request builder with the provided arbitrary URL. Using this method means any other path or query parameters are ignored.
        param raw_url: The raw URL to use for the request builder.
        Returns: PartsRequestBuilder
        """
        if raw_url is None:
            raise TypeError("raw_url cannot be null.")
        return PartsRequestBuilder(self.request_adapter, raw_url)
    
    @property
    def by_external_id(self) -> ByExternalIdRequestBuilder:
        """
        The byExternalId property
        """
        from .by_external_id.by_external_id_request_builder import ByExternalIdRequestBuilder

        return ByExternalIdRequestBuilder(self.request_adapter, self.path_parameters)
    
    @dataclass
    class PartsRequestBuilderGetQueryParameters():
        """
        Requires parts:read. Returns active and archived parts unless archived is specified. part_number matches the whole part number and ignores case. updated_since tracks the part row only: changes to revision labels or external IDs do not move it.
        """
        archived: Optional[GetArchivedQueryParameterType] = None

        cursor: Optional[str] = None

        limit: Optional[int] = None

        part_number: Optional[str] = None

        sort: Optional[GetSortQueryParameterType] = None

        source_system: Optional[UUID] = None

        # Return rows updated after this UTC timestamp and at or before the server settle cutoff. Catch-up can miss transactions that run longer than the settle window. Advance this watermark after finishing an ascending updated_at traversal. A row updated during traversal can reappear. Deduplicate by ID and keep the newest version.
        updated_since: Optional[datetime.datetime] = None

    
    @dataclass
    class PartsRequestBuilderGetRequestConfiguration(RequestConfiguration[PartsRequestBuilderGetQueryParameters]):
        """
        Configuration for the request such as headers, query parameters, and middleware options.
        """
        warn("This class is deprecated. Please use the generic RequestConfiguration class generated by the generator.", DeprecationWarning)
    
    @dataclass
    class PartsRequestBuilderPostRequestConfiguration(RequestConfiguration[QueryParameters]):
        """
        Configuration for the request such as headers, query parameters, and middleware options.
        """
        warn("This class is deprecated. Please use the generic RequestConfiguration class generated by the generator.", DeprecationWarning)
    

