from enum import Enum

class CancelPostResponse_status(str, Enum):
    Cancelled = "cancelled",
    Failed = "failed",
    Queued = "queued",
    Running = "running",
    Succeeded = "succeeded",
    Validating = "validating",

