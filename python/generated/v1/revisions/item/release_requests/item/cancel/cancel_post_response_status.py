from enum import Enum

class CancelPostResponse_status(str, Enum):
    Pending = "pending",
    Signed = "signed",
    Cancelled = "cancelled",
    Expired = "expired",

