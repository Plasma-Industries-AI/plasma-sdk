from enum import Enum

class WithRequestGetResponse_status(str, Enum):
    Pending = "pending",
    Signed = "signed",
    Cancelled = "cancelled",
    Expired = "expired",

