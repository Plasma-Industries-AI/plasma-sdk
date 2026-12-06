from enum import Enum

class ImportJobsGetResponse_status(str, Enum):
    Cancelled = "cancelled",
    Failed = "failed",
    Queued = "queued",
    Running = "running",
    Succeeded = "succeeded",
    Validating = "validating",

