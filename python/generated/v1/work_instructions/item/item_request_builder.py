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
    from .attachments.attachments_request_builder import AttachmentsRequestBuilder
    from .five_x_x_error import FiveXXError
    from .four_one_two_error import FourOneTwoError
    from .four_two_eight_error import FourTwoEightError
    from .four_two_nine_error import FourTwoNineError
    from .four_x_x_error import FourXXError
    from .four_zero_four_error import FourZeroFourError
    from .four_zero_nine_error import FourZeroNineError
    from .four_zero_zero_error import FourZeroZeroError
    from .get_response import GetResponse
    from .patch_request_body import PatchRequestBody
    from .patch_response import PatchResponse
    from .versions.versions_request_builder import VersionsRequestBuilder

class ItemRequestBuilder(BaseRequestBuilder):
    """
    Builds and executes requests for operations under /v1/work-instructions/{-id}
    """
    def __init__(self,request_adapter: RequestAdapter, path_parameters: Union[str, dict[str, Any]]) -> None:
        """
        Instantiates a new ItemRequestBuilder and sets the default values.
        param path_parameters: The raw url or the url-template parameters for the request.
        param request_adapter: The request adapter to use to execute the requests.
        Returns: None
        """
        super().__init__(request_adapter, "{+baseurl}/v1/work-instructions/{%2Did}", path_parameters)
    
    async def get(self,request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> Optional[GetResponse]:
        """
        Requires work-instructions:read. Instructions without a current published version return current_version: null. The ETag is the work instruction's updated_at. updated_since and the ETag track the work instruction row only: changes to its part link, owners, external IDs or draft versions do not move them.
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: Optional[GetResponse]
        """
        request_info = self.to_get_request_information(
            request_configuration
        )
        from .five_x_x_error import FiveXXError
        from .four_one_two_error import FourOneTwoError
        from .four_two_eight_error import FourTwoEightError
        from .four_two_nine_error import FourTwoNineError
        from .four_x_x_error import FourXXError
        from .four_zero_four_error import FourZeroFourError
        from .four_zero_nine_error import FourZeroNineError
        from .four_zero_zero_error import FourZeroZeroError

        error_mapping: dict[str, type[ParsableFactory]] = {
            "404": FourZeroFourError,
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
        Requires work-instructions:write and permission to edit the owning record. Send a full definition. A pending draft returns 409. If supplied, custom_attributes replaces the entire map.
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
        from .four_one_two_error import FourOneTwoError
        from .four_two_eight_error import FourTwoEightError
        from .four_two_nine_error import FourTwoNineError
        from .four_x_x_error import FourXXError
        from .four_zero_four_error import FourZeroFourError
        from .four_zero_nine_error import FourZeroNineError
        from .four_zero_zero_error import FourZeroZeroError

        error_mapping: dict[str, type[ParsableFactory]] = {
            "400": FourZeroZeroError,
            "404": FourZeroFourError,
            "409": FourZeroNineError,
            "412": FourOneTwoError,
            "428": FourTwoEightError,
            "429": FourTwoNineError,
            "4XX": FourXXError,
            "5XX": FiveXXError,
        }
        if not self.request_adapter:
            raise Exception("Http core is null") 
        from .patch_response import PatchResponse

        return await self.request_adapter.send_async(request_info, PatchResponse, error_mapping)
    
    def to_get_request_information(self,request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> RequestInformation:
        """
        Requires work-instructions:read. Instructions without a current published version return current_version: null. The ETag is the work instruction's updated_at. updated_since and the ETag track the work instruction row only: changes to its part link, owners, external IDs or draft versions do not move them.
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: RequestInformation
        """
        request_info = RequestInformation(Method.GET, self.url_template, self.path_parameters)
        request_info.configure(request_configuration)
        request_info.headers.try_add("Accept", "application/json")
        return request_info
    
    def to_patch_request_information(self,body: PatchRequestBody, request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> RequestInformation:
        """
        Requires work-instructions:write and permission to edit the owning record. Send a full definition. A pending draft returns 409. If supplied, custom_attributes replaces the entire map.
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
    def archive(self) -> ArchiveRequestBuilder:
        """
        The archive property
        """
        from .archive.archive_request_builder import ArchiveRequestBuilder

        return ArchiveRequestBuilder(self.request_adapter, self.path_parameters)
    
    @property
    def attachments(self) -> AttachmentsRequestBuilder:
        """
        The attachments property
        """
        from .attachments.attachments_request_builder import AttachmentsRequestBuilder

        return AttachmentsRequestBuilder(self.request_adapter, self.path_parameters)
    
    @property
    def versions(self) -> VersionsRequestBuilder:
        """
        The versions property
        """
        from .versions.versions_request_builder import VersionsRequestBuilder

        return VersionsRequestBuilder(self.request_adapter, self.path_parameters)
    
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
    

