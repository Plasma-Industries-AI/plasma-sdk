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
from warnings import warn

if TYPE_CHECKING:
    from .get_sort_query_parameter_type import GetSortQueryParameterType
    from .get_state_query_parameter_type import GetStateQueryParameterType
    from .revisions429_error import Revisions429Error
    from .revisions4_x_x_error import Revisions4XXError
    from .revisions5_x_x_error import Revisions5XXError
    from .revisions_get_response import RevisionsGetResponse
    from .revisions_post_request_body import RevisionsPostRequestBody
    from .revisions_post_response import RevisionsPostResponse

class RevisionsRequestBuilder(BaseRequestBuilder):
    """
    Builds and executes requests for operations under /v1/parts/{id}/revisions
    """
    def __init__(self,request_adapter: RequestAdapter, path_parameters: Union[str, dict[str, Any]]) -> None:
        """
        Instantiates a new RevisionsRequestBuilder and sets the default values.
        param path_parameters: The raw url or the url-template parameters for the request.
        param request_adapter: The request adapter to use to execute the requests.
        Returns: None
        """
        super().__init__(request_adapter, "{+baseurl}/v1/parts/{id}/revisions{?cursor*,limit*,sort*,state*,updated_since*}", path_parameters)
    
    async def get(self,request_configuration: Optional[RequestConfiguration[RevisionsRequestBuilderGetQueryParameters]] = None) -> Optional[RevisionsGetResponse]:
        """
        Returns revisions for a part, including obsolete revisions, paged with keyset cursors. Requires `revisions:read`. `can_edit` also requires `revisions:write` (which enforces the org edit-work-instructions role), a draft revision on an active part, and compatible part ownership. Returns `404 not_found` for unknown, soft-deleted, or cross-org parts. `updated_since` and `sort=updated_at` read `part_revisions.updated_at` (stamped on revision and child BOM/plan/operation/work-instruction-link writes); derived parent-part ownership fields (`source_system_id`, `owner_source_name`, `external_release.source_system`, the ownership and archive components of `can_edit`), linked `external_ids`, and joined user names (`released_by_name`, `signature.signer_name`) sit outside this watermark—sync ownership changes via `GET /v1/parts?updated_since=`.
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: Optional[RevisionsGetResponse]
        """
        request_info = self.to_get_request_information(
            request_configuration
        )
        from .revisions429_error import Revisions429Error
        from .revisions4_x_x_error import Revisions4XXError
        from .revisions5_x_x_error import Revisions5XXError

        error_mapping: dict[str, type[ParsableFactory]] = {
            "429": Revisions429Error,
            "4XX": Revisions4XXError,
            "5XX": Revisions5XXError,
        }
        if not self.request_adapter:
            raise Exception("Http core is null") 
        from .revisions_get_response import RevisionsGetResponse

        return await self.request_adapter.send_async(request_info, RevisionsGetResponse, error_mapping)
    
    async def post(self,body: RevisionsPostRequestBody, request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> Optional[RevisionsPostResponse]:
        """
        Create a draft revision
        param body: The request body
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: Optional[RevisionsPostResponse]
        """
        if body is None:
            raise TypeError("body cannot be null.")
        request_info = self.to_post_request_information(
            body, request_configuration
        )
        from .revisions429_error import Revisions429Error
        from .revisions4_x_x_error import Revisions4XXError
        from .revisions5_x_x_error import Revisions5XXError

        error_mapping: dict[str, type[ParsableFactory]] = {
            "429": Revisions429Error,
            "4XX": Revisions4XXError,
            "5XX": Revisions5XXError,
        }
        if not self.request_adapter:
            raise Exception("Http core is null") 
        from .revisions_post_response import RevisionsPostResponse

        return await self.request_adapter.send_async(request_info, RevisionsPostResponse, error_mapping)
    
    def to_get_request_information(self,request_configuration: Optional[RequestConfiguration[RevisionsRequestBuilderGetQueryParameters]] = None) -> RequestInformation:
        """
        Returns revisions for a part, including obsolete revisions, paged with keyset cursors. Requires `revisions:read`. `can_edit` also requires `revisions:write` (which enforces the org edit-work-instructions role), a draft revision on an active part, and compatible part ownership. Returns `404 not_found` for unknown, soft-deleted, or cross-org parts. `updated_since` and `sort=updated_at` read `part_revisions.updated_at` (stamped on revision and child BOM/plan/operation/work-instruction-link writes); derived parent-part ownership fields (`source_system_id`, `owner_source_name`, `external_release.source_system`, the ownership and archive components of `can_edit`), linked `external_ids`, and joined user names (`released_by_name`, `signature.signer_name`) sit outside this watermark—sync ownership changes via `GET /v1/parts?updated_since=`.
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: RequestInformation
        """
        request_info = RequestInformation(Method.GET, self.url_template, self.path_parameters)
        request_info.configure(request_configuration)
        request_info.headers.try_add("Accept", "application/json")
        return request_info
    
    def to_post_request_information(self,body: RevisionsPostRequestBody, request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> RequestInformation:
        """
        Create a draft revision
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
    
    def with_url(self,raw_url: str) -> RevisionsRequestBuilder:
        """
        Returns a request builder with the provided arbitrary URL. Using this method means any other path or query parameters are ignored.
        param raw_url: The raw URL to use for the request builder.
        Returns: RevisionsRequestBuilder
        """
        if raw_url is None:
            raise TypeError("raw_url cannot be null.")
        return RevisionsRequestBuilder(self.request_adapter, raw_url)
    
    @dataclass
    class RevisionsRequestBuilderGetQueryParameters():
        """
        Returns revisions for a part, including obsolete revisions, paged with keyset cursors. Requires `revisions:read`. `can_edit` also requires `revisions:write` (which enforces the org edit-work-instructions role), a draft revision on an active part, and compatible part ownership. Returns `404 not_found` for unknown, soft-deleted, or cross-org parts. `updated_since` and `sort=updated_at` read `part_revisions.updated_at` (stamped on revision and child BOM/plan/operation/work-instruction-link writes); derived parent-part ownership fields (`source_system_id`, `owner_source_name`, `external_release.source_system`, the ownership and archive components of `can_edit`), linked `external_ids`, and joined user names (`released_by_name`, `signature.signer_name`) sit outside this watermark—sync ownership changes via `GET /v1/parts?updated_since=`.
        """
        cursor: Optional[str] = None

        limit: Optional[int] = None

        sort: Optional[GetSortQueryParameterType] = None

        # draft: editable, at most one per part; released: locked, what work orders build, at most one per part; obsolete: a former released revision, locked.
        state: Optional[GetStateQueryParameterType] = None

        # Return rows updated after this UTC timestamp and at or before the server settle cutoff. Catch-up can miss transactions that run longer than the settle window. Advance this watermark after finishing an ascending updated_at traversal. A row updated during traversal can reappear. Deduplicate by ID and keep the newest version.
        updated_since: Optional[datetime.datetime] = None

    
    @dataclass
    class RevisionsRequestBuilderGetRequestConfiguration(RequestConfiguration[RevisionsRequestBuilderGetQueryParameters]):
        """
        Configuration for the request such as headers, query parameters, and middleware options.
        """
        warn("This class is deprecated. Please use the generic RequestConfiguration class generated by the generator.", DeprecationWarning)
    
    @dataclass
    class RevisionsRequestBuilderPostRequestConfiguration(RequestConfiguration[QueryParameters]):
        """
        Configuration for the request such as headers, query parameters, and middleware options.
        """
        warn("This class is deprecated. Please use the generic RequestConfiguration class generated by the generator.", DeprecationWarning)
    

