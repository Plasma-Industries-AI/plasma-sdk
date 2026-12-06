from enum import Enum

class CancelPostResponse_kind(str, Enum):
    Load = "load",
    Reconcile = "reconcile",

