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
    from .archive.archive_request_builder import ArchiveRequestBuilder
    from .parts400_error import Parts400Error
    from .parts404_error import Parts404Error
    from .parts409_error import Parts409Error
    from .parts412_error import Parts412Error
    from .parts428_error import Parts428Error
    from .parts429_error import Parts429Error
    from .parts4_x_x_error import Parts4XXError
    from .parts5_x_x_error import Parts5XXError
    from .parts_get_response import PartsGetResponse
    from .parts_patch_request_body import PartsPatchRequestBody
    from .parts_patch_response import PartsPatchResponse
    from .revisions.revisions_request_builder import RevisionsRequestBuilder
    from .unarchive.unarchive_request_builder import UnarchiveRequestBuilder

class PartsItemRequestBuilder(BaseRequestBuilder):
    """
    Builds and executes requests for operations under /v1/parts/{id}
    """
    def __init__(self,request_adapter: RequestAdapter, path_parameters: Union[str, dict[str, Any]]) -> None:
        """
        Instantiates a new PartsItemRequestBuilder and sets the default values.
        param path_parameters: The raw url or the url-template parameters for the request.
        param request_adapter: The request adapter to use to execute the requests.
        Returns: None
        """
        super().__init__(request_adapter, "{+baseurl}/v1/parts/{id}", path_parameters)
    
    async def get(self,request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> Optional[PartsGetResponse]:
        """
        Requires parts:read. The ETag is the part's updated_at and versions the part row for write preconditions. Changes to revision labels or external IDs do not change it.
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: Optional[PartsGetResponse]
        """
        request_info = self.to_get_request_information(
            request_configuration
        )
        from .parts400_error import Parts400Error
        from .parts404_error import Parts404Error
        from .parts409_error import Parts409Error
        from .parts412_error import Parts412Error
        from .parts428_error import Parts428Error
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
    
    async def patch(self,body: PartsPatchRequestBody, request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> Optional[PartsPatchResponse]:
        """
        Requires parts:write and permission to edit the owning record. Supplying custom_attributes replaces the whole map.
        param body: The request body
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: Optional[PartsPatchResponse]
        """
        if body is None:
            raise TypeError("body cannot be null.")
        request_info = self.to_patch_request_information(
            body, request_configuration
        )
        from .parts400_error import Parts400Error
        from .parts404_error import Parts404Error
        from .parts409_error import Parts409Error
        from .parts412_error import Parts412Error
        from .parts428_error import Parts428Error
        from .parts429_error import Parts429Error
        from .parts4_x_x_error import Parts4XXError
        from .parts5_x_x_error import Parts5XXError

        error_mapping: dict[str, type[ParsableFactory]] = {
            "400": Parts400Error,
            "404": Parts404Error,
            "409": Parts409Error,
            "412": Parts412Error,
            "428": Parts428Error,
            "429": Parts429Error,
            "4XX": Parts4XXError,
            "5XX": Parts5XXError,
        }
        if not self.request_adapter:
            raise Exception("Http core is null") 
        from .parts_patch_response import PartsPatchResponse

        return await self.request_adapter.send_async(request_info, PartsPatchResponse, error_mapping)
    
    def to_get_request_information(self,request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> RequestInformation:
        """
        Requires parts:read. The ETag is the part's updated_at and versions the part row for write preconditions. Changes to revision labels or external IDs do not change it.
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: RequestInformation
        """
        request_info = RequestInformation(Method.GET, self.url_template, self.path_parameters)
        request_info.configure(request_configuration)
        request_info.headers.try_add("Accept", "application/json")
        return request_info
    
    def to_patch_request_information(self,body: PartsPatchRequestBody, request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> RequestInformation:
        """
        Requires parts:write and permission to edit the owning record. Supplying custom_attributes replaces the whole map.
        param body: The request body
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: RequestInformation
        """
        if body is None:
            raise TypeError("body cannot be null.")
        request_info = RequestInformation(Method.PATCH, self.url_template, self.path_parameters)
        request_info.configure(request_configuration)
        request_info.headers.try_add("Accept", "application/json")
        request_info.set_content_from_parsable(self.request_adapter, "application/json", body)
        return request_info
    
    def with_url(self,raw_url: str) -> PartsItemRequestBuilder:
        """
        Returns a request builder with the provided arbitrary URL. Using this method means any other path or query parameters are ignored.
        param raw_url: The raw URL to use for the request builder.
        Returns: PartsItemRequestBuilder
        """
        if raw_url is None:
            raise TypeError("raw_url cannot be null.")
        return PartsItemRequestBuilder(self.request_adapter, raw_url)
    
    @property
    def archive(self) -> ArchiveRequestBuilder:
        """
        The archive property
        """
        from .archive.archive_request_builder import ArchiveRequestBuilder

        return ArchiveRequestBuilder(self.request_adapter, self.path_parameters)
    
    @property
    def revisions(self) -> RevisionsRequestBuilder:
        """
        The revisions property
        """
        from .revisions.revisions_request_builder import RevisionsRequestBuilder

        return RevisionsRequestBuilder(self.request_adapter, self.path_parameters)
    
    @property
    def unarchive(self) -> UnarchiveRequestBuilder:
        """
        The unarchive property
        """
        from .unarchive.unarchive_request_builder import UnarchiveRequestBuilder

        return UnarchiveRequestBuilder(self.request_adapter, self.path_parameters)
    
    @dataclass
    class PartsItemRequestBuilderGetRequestConfiguration(RequestConfiguration[QueryParameters]):
        """
        Configuration for the request such as headers, query parameters, and middleware options.
        """
        warn("This class is deprecated. Please use the generic RequestConfiguration class generated by the generator.", DeprecationWarning)
    
    @dataclass
    class PartsItemRequestBuilderPatchRequestConfiguration(RequestConfiguration[QueryParameters]):
        """
        Configuration for the request such as headers, query parameters, and middleware options.
        """
        warn("This class is deprecated. Please use the generic RequestConfiguration class generated by the generator.", DeprecationWarning)
    

