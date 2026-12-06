from __future__ import annotations
from collections.abc import Callable
from kiota_abstractions.base_request_builder import BaseRequestBuilder
from kiota_abstractions.get_path_parameters import get_path_parameters
from kiota_abstractions.request_adapter import RequestAdapter
from typing import Any, Optional, TYPE_CHECKING, Union
from uuid import UUID

if TYPE_CHECKING:
    from .item.with_media_item_request_builder import WithMediaItemRequestBuilder

class EvidenceRequestBuilder(BaseRequestBuilder):
    """
    Builds and executes requests for operations under /v1/sessions/{id}/results/evidence
    """
    def __init__(self,request_adapter: RequestAdapter, path_parameters: Union[str, dict[str, Any]]) -> None:
        """
        Instantiates a new EvidenceRequestBuilder and sets the default values.
        param path_parameters: The raw url or the url-template parameters for the request.
        param request_adapter: The request adapter to use to execute the requests.
        Returns: None
        """
        super().__init__(request_adapter, "{+baseurl}/v1/sessions/{id}/results/evidence", path_parameters)
    
    def by_media_id(self,media_id: UUID) -> WithMediaItemRequestBuilder:
        """
        Gets an item from the plasma_sdk.v1.sessions.item.results.evidence.item collection
        param media_id: Unique identifier of the item
        Returns: WithMediaItemRequestBuilder
        """
        if media_id is None:
            raise TypeError("media_id cannot be null.")
        from .item.with_media_item_request_builder import WithMediaItemRequestBuilder

        url_tpl_params = get_path_parameters(self.path_parameters)
        url_tpl_params["mediaId"] = media_id
        return WithMediaItemRequestBuilder(self.request_adapter, url_tpl_params)
    

