from enum import Enum

class WorkOrdersGetResponse_data_status(str, Enum):
    Open = "open",
    In_progress = "in_progress",
    Complete = "complete",
    Cancelled = "cancelled",

