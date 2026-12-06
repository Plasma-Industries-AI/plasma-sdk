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
    from .bom.bom_request_builder import BomRequestBuilder
    from .external_release.external_release_request_builder import ExternalReleaseRequestBuilder
    from .five_x_x_error import FiveXXError
    from .four_two_nine_error import FourTwoNineError
    from .four_x_x_error import FourXXError
    from .get_response import GetResponse
    from .obsolete.obsolete_request_builder import ObsoleteRequestBuilder
    from .operations.operations_request_builder import OperationsRequestBuilder
    from .patch_request_body import PatchRequestBody
    from .patch_response import PatchResponse
    from .plan.plan_request_builder import PlanRequestBuilder
    from .release_requests.release_requests_request_builder import ReleaseRequestsRequestBuilder

class ItemRequestBuilder(BaseRequestBuilder):
    """
    Builds and executes requests for operations under /v1/revisions/{-id}
    """
    def __init__(self,request_adapter: RequestAdapter, path_parameters: Union[str, dict[str, Any]]) -> None:
        """
        Instantiates a new ItemRequestBuilder and sets the default values.
        param path_parameters: The raw url or the url-template parameters for the request.
        param request_adapter: The request adapter to use to execute the requests.
        Returns: None
        """
        super().__init__(request_adapter, "{+baseurl}/v1/revisions/{%2Did}", path_parameters)
    
    async def delete(self,request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> None:
        """
        Soft-deletes a draft revision on an active part that was never released and is not referenced by a live work order or a live revision based on it. Requires `revisions:write` (which enforces the org edit-work-instructions role), compatible part ownership, and an `If-Match` ETag from `GET /v1/revisions/{id}`. Returns `409 revision_not_draft` for released or obsolete revisions, `409 conflict` for referenced drafts or archived parts, `409 record_externally_owned` when another source system owns the part or a service principal tries to update a Plasma-owned part, `404 not_found` for unknown, soft-deleted, or cross-org revisions, `412 precondition_failed` for a stale ETag, and `428 precondition_required` without `If-Match`.
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: None
        """
        request_info = self.to_delete_request_information(
            request_configuration
        )
        from .five_x_x_error import FiveXXError
        from .four_two_nine_error import FourTwoNineError
        from .four_x_x_error import FourXXError

        error_mapping: dict[str, type[ParsableFactory]] = {
            "429": FourTwoNineError,
            "4XX": FourXXError,
            "5XX": FiveXXError,
        }
        if not self.request_adapter:
            raise Exception("Http core is null") 
        return await self.request_adapter.send_no_response_content_async(request_info, error_mapping)
    
    async def get(self,request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> Optional[GetResponse]:
        """
        Returns one part revision, including obsolete revisions, with a strong `ETag` derived from `part_revisions.updated_at`. Requires `revisions:read`. `can_edit` also requires `revisions:write` (which enforces the org edit-work-instructions role), a draft revision on an active part, and compatible part ownership. Returns `404 not_found` for unknown, soft-deleted, deleted-parent, or cross-org revisions. `ETag` reflects `part_revisions.updated_at` (revision and child BOM/plan/operation/work-instruction-link writes); derived parent-part ownership fields (`source_system_id`, `owner_source_name`, `external_release.source_system`, the ownership and archive components of `can_edit`), linked `external_ids`, and joined user names (`released_by_name`, `signature.signer_name`) sit outside this version token—sync ownership changes via `GET /v1/parts?updated_since=`.
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: Optional[GetResponse]
        """
        request_info = self.to_get_request_information(
            request_configuration
        )
        from .five_x_x_error import FiveXXError
        from .four_two_nine_error import FourTwoNineError
        from .four_x_x_error import FourXXError

        error_mapping: dict[str, type[ParsableFactory]] = {
            "429": FourTwoNineError,
            "4XX": FourXXError,
            "5XX": FiveXXError,
        }
        if not self.request_adapter:
            raise Exception("Http core is null") 
        from .get_response import GetResponse

        return await self.request_adapter.send_async(request_info, GetResponse, error_mapping)
    
    async def patch(self,body: PatchRequestBody, request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> Optional[PatchResponse]:
        """
        Update a draft revision
        param body: The request body
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: Optional[PatchResponse]
        """
        if body is None:
            raise TypeError("body cannot be null.")
        request_info = self.to_patch_request_information(
            body, request_configuration
        )
        from .five_x_x_error import FiveXXError
        from .four_two_nine_error import FourTwoNineError
        from .four_x_x_error import FourXXError

        error_mapping: dict[str, type[ParsableFactory]] = {
            "429": FourTwoNineError,
            "4XX": FourXXError,
            "5XX": FiveXXError,
        }
        if not self.request_adapter:
            raise Exception("Http core is null") 
        from .patch_response import PatchResponse

        return await self.request_adapter.send_async(request_info, PatchResponse, error_mapping)
    
    def to_delete_request_information(self,request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> RequestInformation:
        """
        Soft-deletes a draft revision on an active part that was never released and is not referenced by a live work order or a live revision based on it. Requires `revisions:write` (which enforces the org edit-work-instructions role), compatible part ownership, and an `If-Match` ETag from `GET /v1/revisions/{id}`. Returns `409 revision_not_draft` for released or obsolete revisions, `409 conflict` for referenced drafts or archived parts, `409 record_externally_owned` when another source system owns the part or a service principal tries to update a Plasma-owned part, `404 not_found` for unknown, soft-deleted, or cross-org revisions, `412 precondition_failed` for a stale ETag, and `428 precondition_required` without `If-Match`.
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: RequestInformation
        """
        request_info = RequestInformation(Method.DELETE, self.url_template, self.path_parameters)
        request_info.configure(request_configuration)
        request_info.headers.try_add("Accept", "application/json")
        return request_info
    
    def to_get_request_information(self,request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> RequestInformation:
        """
        Returns one part revision, including obsolete revisions, with a strong `ETag` derived from `part_revisions.updated_at`. Requires `revisions:read`. `can_edit` also requires `revisions:write` (which enforces the org edit-work-instructions role), a draft revision on an active part, and compatible part ownership. Returns `404 not_found` for unknown, soft-deleted, deleted-parent, or cross-org revisions. `ETag` reflects `part_revisions.updated_at` (revision and child BOM/plan/operation/work-instruction-link writes); derived parent-part ownership fields (`source_system_id`, `owner_source_name`, `external_release.source_system`, the ownership and archive components of `can_edit`), linked `external_ids`, and joined user names (`released_by_name`, `signature.signer_name`) sit outside this version token—sync ownership changes via `GET /v1/parts?updated_since=`.
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: RequestInformation
        """
        request_info = RequestInformation(Method.GET, self.url_template, self.path_parameters)
        request_info.configure(request_configuration)
        request_info.headers.try_add("Accept", "application/json")
        return request_info
    
    def to_patch_request_information(self,body: PatchRequestBody, request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> RequestInformation:
        """
        Update a draft revision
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
    
    def with_url(self,raw_url: str) -> ItemRequestBuilder:
        """
        Returns a request builder with the provided arbitrary URL. Using this method means any other path or query parameters are ignored.
        param raw_url: The raw URL to use for the request builder.
        Returns: ItemRequestBuilder
        """
        if raw_url is None:
            raise TypeError("raw_url cannot be null.")
        return ItemRequestBuilder(self.request_adapter, raw_url)
    
    @property
    def bom(self) -> BomRequestBuilder:
        """
        The bom property
        """
        from .bom.bom_request_builder import BomRequestBuilder

        return BomRequestBuilder(self.request_adapter, self.path_parameters)
    
    @property
    def external_release(self) -> ExternalReleaseRequestBuilder:
        """
        The externalRelease property
        """
        from .external_release.external_release_request_builder import ExternalReleaseRequestBuilder

        return ExternalReleaseRequestBuilder(self.request_adapter, self.path_parameters)
    
    @property
    def obsolete(self) -> ObsoleteRequestBuilder:
        """
        The obsolete property
        """
        from .obsolete.obsolete_request_builder import ObsoleteRequestBuilder

        return ObsoleteRequestBuilder(self.request_adapter, self.path_parameters)
    
    @property
    def operations(self) -> OperationsRequestBuilder:
        """
        The operations property
        """
        from .operations.operations_request_builder import OperationsRequestBuilder

        return OperationsRequestBuilder(self.request_adapter, self.path_parameters)
    
    @property
    def plan(self) -> PlanRequestBuilder:
        """
        The plan property
        """
        from .plan.plan_request_builder import PlanRequestBuilder

        return PlanRequestBuilder(self.request_adapter, self.path_parameters)
    
    @property
    def release_requests(self) -> ReleaseRequestsRequestBuilder:
        """
        The releaseRequests property
        """
        from .release_requests.release_requests_request_builder import ReleaseRequestsRequestBuilder

        return ReleaseRequestsRequestBuilder(self.request_adapter, self.path_parameters)
    
    @dataclass
    class ItemRequestBuilderDeleteRequestConfiguration(RequestConfiguration[QueryParameters]):
        """
        Configuration for the request such as headers, query parameters, and middleware options.
        """
        warn("This class is deprecated. Please use the generic RequestConfiguration class generated by the generator.", DeprecationWarning)
    
    @dataclass
    class ItemRequestBuilderGetRequestConfiguration(RequestConfiguration[QueryParameters]):
        """
        Configuration for the request such as headers, query parameters, and middleware options.
        """
        warn("This class is deprecated. Please use the generic RequestConfiguration class generated by the generator.", DeprecationWarning)
    
    @dataclass
    class ItemRequestBuilderPatchRequestConfiguration(RequestConfiguration[QueryParameters]):
        """
        Configuration for the request such as headers, query parameters, and middleware options.
        """
        warn("This class is deprecated. Please use the generic RequestConfiguration class generated by the generator.", DeprecationWarning)
    

