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
    from .evidence.evidence_request_builder import EvidenceRequestBuilder
    from .findings.findings_request_builder import FindingsRequestBuilder
    from .results429_error import Results429Error
    from .results4_x_x_error import Results4XXError
    from .results5_x_x_error import Results5XXError
    from .results_get_response import ResultsGetResponse

class ResultsRequestBuilder(BaseRequestBuilder):
    """
    Builds and executes requests for operations under /v1/sessions/{id}/results
    """
    def __init__(self,request_adapter: RequestAdapter, path_parameters: Union[str, dict[str, Any]]) -> None:
        """
        Instantiates a new ResultsRequestBuilder and sets the default values.
        param path_parameters: The raw url or the url-template parameters for the request.
        param request_adapter: The request adapter to use to execute the requests.
        Returns: None
        """
        super().__init__(request_adapter, "{+baseurl}/v1/sessions/{id}/results", path_parameters)
    
    async def get(self,request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> Optional[ResultsGetResponse]:
        """
        Returns checklist step results, finality, and the claiming dispatch ID (when applicable) for a session. The path parameter `id` accepts either a live `session_id` or a live claimed `dispatch_id`. Requires `results:read`. Returns `404 not_found` for unknown, cross-org, soft-deleted, or unclaimed dispatches/sessions.
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: Optional[ResultsGetResponse]
        """
        request_info = self.to_get_request_information(
            request_configuration
        )
        from .results429_error import Results429Error
        from .results4_x_x_error import Results4XXError
        from .results5_x_x_error import Results5XXError

        error_mapping: dict[str, type[ParsableFactory]] = {
            "429": Results429Error,
            "4XX": Results4XXError,
            "5XX": Results5XXError,
        }
        if not self.request_adapter:
            raise Exception("Http core is null") 
        from .results_get_response import ResultsGetResponse

        return await self.request_adapter.send_async(request_info, ResultsGetResponse, error_mapping)
    
    def to_get_request_information(self,request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> RequestInformation:
        """
        Returns checklist step results, finality, and the claiming dispatch ID (when applicable) for a session. The path parameter `id` accepts either a live `session_id` or a live claimed `dispatch_id`. Requires `results:read`. Returns `404 not_found` for unknown, cross-org, soft-deleted, or unclaimed dispatches/sessions.
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: RequestInformation
        """
        request_info = RequestInformation(Method.GET, self.url_template, self.path_parameters)
        request_info.configure(request_configuration)
        request_info.headers.try_add("Accept", "application/json")
        return request_info
    
    def with_url(self,raw_url: str) -> ResultsRequestBuilder:
        """
        Returns a request builder with the provided arbitrary URL. Using this method means any other path or query parameters are ignored.
        param raw_url: The raw URL to use for the request builder.
        Returns: ResultsRequestBuilder
        """
        if raw_url is None:
            raise TypeError("raw_url cannot be null.")
        return ResultsRequestBuilder(self.request_adapter, raw_url)
    
    @property
    def evidence(self) -> EvidenceRequestBuilder:
        """
        The evidence property
        """
        from .evidence.evidence_request_builder import EvidenceRequestBuilder

        return EvidenceRequestBuilder(self.request_adapter, self.path_parameters)
    
    @property
    def findings(self) -> FindingsRequestBuilder:
        """
        The findings property
        """
        from .findings.findings_request_builder import FindingsRequestBuilder

        return FindingsRequestBuilder(self.request_adapter, self.path_parameters)
    
    @dataclass
    class ResultsRequestBuilderGetRequestConfiguration(RequestConfiguration[QueryParameters]):
        """
        Configuration for the request such as headers, query parameters, and middleware options.
        """
        warn("This class is deprecated. Please use the generic RequestConfiguration class generated by the generator.", DeprecationWarning)
    

