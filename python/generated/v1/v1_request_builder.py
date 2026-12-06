from __future__ import annotations
from collections.abc import Callable
from kiota_abstractions.base_request_builder import BaseRequestBuilder
from kiota_abstractions.get_path_parameters import get_path_parameters
from kiota_abstractions.request_adapter import RequestAdapter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .changes.changes_request_builder import ChangesRequestBuilder
    from .import_jobs.import_jobs_request_builder import ImportJobsRequestBuilder
    from .operations.operations_request_builder import OperationsRequestBuilder
    from .operation_starts.operation_starts_request_builder import OperationStartsRequestBuilder
    from .parts.parts_request_builder import PartsRequestBuilder
    from .ping.ping_request_builder import PingRequestBuilder
    from .revisions.revisions_request_builder import RevisionsRequestBuilder
    from .sessions.sessions_request_builder import SessionsRequestBuilder
    from .work_instructions.work_instructions_request_builder import WorkInstructionsRequestBuilder
    from .work_orders.work_orders_request_builder import WorkOrdersRequestBuilder

class V1RequestBuilder(BaseRequestBuilder):
    """
    Builds and executes requests for operations under /v1
    """
    def __init__(self,request_adapter: RequestAdapter, path_parameters: Union[str, dict[str, Any]]) -> None:
        """
        Instantiates a new V1RequestBuilder and sets the default values.
        param path_parameters: The raw url or the url-template parameters for the request.
        param request_adapter: The request adapter to use to execute the requests.
        Returns: None
        """
        super().__init__(request_adapter, "{+baseurl}/v1", path_parameters)
    
    @property
    def changes(self) -> ChangesRequestBuilder:
        """
        The changes property
        """
        from .changes.changes_request_builder import ChangesRequestBuilder

        return ChangesRequestBuilder(self.request_adapter, self.path_parameters)
    
    @property
    def import_jobs(self) -> ImportJobsRequestBuilder:
        """
        The importJobs property
        """
        from .import_jobs.import_jobs_request_builder import ImportJobsRequestBuilder

        return ImportJobsRequestBuilder(self.request_adapter, self.path_parameters)
    
    @property
    def operation_starts(self) -> OperationStartsRequestBuilder:
        """
        The operationStarts property
        """
        from .operation_starts.operation_starts_request_builder import OperationStartsRequestBuilder

        return OperationStartsRequestBuilder(self.request_adapter, self.path_parameters)
    
    @property
    def operations(self) -> OperationsRequestBuilder:
        """
        The operations property
        """
        from .operations.operations_request_builder import OperationsRequestBuilder

        return OperationsRequestBuilder(self.request_adapter, self.path_parameters)
    
    @property
    def parts(self) -> PartsRequestBuilder:
        """
        The parts property
        """
        from .parts.parts_request_builder import PartsRequestBuilder

        return PartsRequestBuilder(self.request_adapter, self.path_parameters)
    
    @property
    def ping(self) -> PingRequestBuilder:
        """
        The ping property
        """
        from .ping.ping_request_builder import PingRequestBuilder

        return PingRequestBuilder(self.request_adapter, self.path_parameters)
    
    @property
    def revisions(self) -> RevisionsRequestBuilder:
        """
        The revisions property
        """
        from .revisions.revisions_request_builder import RevisionsRequestBuilder

        return RevisionsRequestBuilder(self.request_adapter, self.path_parameters)
    
    @property
    def sessions(self) -> SessionsRequestBuilder:
        """
        The sessions property
        """
        from .sessions.sessions_request_builder import SessionsRequestBuilder

        return SessionsRequestBuilder(self.request_adapter, self.path_parameters)
    
    @property
    def work_instructions(self) -> WorkInstructionsRequestBuilder:
        """
        The workInstructions property
        """
        from .work_instructions.work_instructions_request_builder import WorkInstructionsRequestBuilder

        return WorkInstructionsRequestBuilder(self.request_adapter, self.path_parameters)
    
    @property
    def work_orders(self) -> WorkOrdersRequestBuilder:
        """
        The workOrders property
        """
        from .work_orders.work_orders_request_builder import WorkOrdersRequestBuilder

        return WorkOrdersRequestBuilder(self.request_adapter, self.path_parameters)
    

