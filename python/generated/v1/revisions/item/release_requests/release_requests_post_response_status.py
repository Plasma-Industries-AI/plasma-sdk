from enum import Enum

class ReleaseRequestsPostResponse_status(str, Enum):
    Pending = "pending",
    Signed = "signed",
    Cancelled = "cancelled",
    Expired = "expired",

