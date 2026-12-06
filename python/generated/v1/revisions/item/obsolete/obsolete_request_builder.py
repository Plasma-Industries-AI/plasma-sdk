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
    from .obsolete429_error import Obsolete429Error
    from .obsolete4_x_x_error import Obsolete4XXError
    from .obsolete5_x_x_error import Obsolete5XXError
    from .obsolete_post_response import ObsoletePostResponse

class ObsoleteRequestBuilder(BaseRequestBuilder):
    """
    Builds and executes requests for operations under /v1/revisions/{-id}/obsolete
    """
    def __init__(self,request_adapter: RequestAdapter, path_parameters: Union[str, dict[str, Any]]) -> None:
        """
        Instantiates a new ObsoleteRequestBuilder and sets the default values.
        param path_parameters: The raw url or the url-template parameters for the request.
        param request_adapter: The request adapter to use to execute the requests.
        Returns: None
        """
        super().__init__(request_adapter, "{+baseurl}/v1/revisions/{%2Did}/obsolete", path_parameters)
    
    async def post(self,request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> Optional[ObsoletePostResponse]:
        """
        Moves a released revision to obsolete; obsolete revisions stay readable through `GET /v1/revisions/{id}` and the part's revision list. Requires `revisions:write` (which enforces the org edit-work-instructions role), compatible part ownership, and an `If-Match` ETag from `GET /v1/revisions/{id}`. Returns the updated revision with its new `ETag`. Returns `409 revision_not_released` for draft or already-obsolete revisions, `409 record_externally_owned` when another source system owns the part or a service principal tries to update a Plasma-owned part, `404 not_found` for unknown, soft-deleted, or cross-org revisions, `412 precondition_failed` for a stale ETag, and `428 precondition_required` without `If-Match`.
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: Optional[ObsoletePostResponse]
        """
        request_info = self.to_post_request_information(
            request_configuration
        )
        from .obsolete429_error import Obsolete429Error
        from .obsolete4_x_x_error import Obsolete4XXError
        from .obsolete5_x_x_error import Obsolete5XXError

        error_mapping: dict[str, type[ParsableFactory]] = {
            "429": Obsolete429Error,
            "4XX": Obsolete4XXError,
            "5XX": Obsolete5XXError,
        }
        if not self.request_adapter:
            raise Exception("Http core is null") 
        from .obsolete_post_response import ObsoletePostResponse

        return await self.request_adapter.send_async(request_info, ObsoletePostResponse, error_mapping)
    
    def to_post_request_information(self,request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> RequestInformation:
        """
        Moves a released revision to obsolete; obsolete revisions stay readable through `GET /v1/revisions/{id}` and the part's revision list. Requires `revisions:write` (which enforces the org edit-work-instructions role), compatible part ownership, and an `If-Match` ETag from `GET /v1/revisions/{id}`. Returns the updated revision with its new `ETag`. Returns `409 revision_not_released` for draft or already-obsolete revisions, `409 record_externally_owned` when another source system owns the part or a service principal tries to update a Plasma-owned part, `404 not_found` for unknown, soft-deleted, or cross-org revisions, `412 precondition_failed` for a stale ETag, and `428 precondition_required` without `If-Match`.
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: RequestInformation
        """
        request_info = RequestInformation(Method.POST, self.url_template, self.path_parameters)
        request_info.configure(request_configuration)
        request_info.headers.try_add("Accept", "application/json")
        return request_info
    
    def with_url(self,raw_url: str) -> ObsoleteRequestBuilder:
        """
        Returns a request builder with the provided arbitrary URL. Using this method means any other path or query parameters are ignored.
        param raw_url: The raw URL to use for the request builder.
        Returns: ObsoleteRequestBuilder
        """
        if raw_url is None:
            raise TypeError("raw_url cannot be null.")
        return ObsoleteRequestBuilder(self.request_adapter, raw_url)
    
    @dataclass
    class ObsoleteRequestBuilderPostRequestConfiguration(RequestConfiguration[QueryParameters]):
        """
        Configuration for the request such as headers, query parameters, and middleware options.
        """
        warn("This class is deprecated. Please use the generic RequestConfiguration class generated by the generator.", DeprecationWarning)
    

