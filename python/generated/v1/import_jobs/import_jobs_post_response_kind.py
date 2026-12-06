from enum import Enum

class ImportJobsPostResponse_kind(str, Enum):
    Load = "load",
    Reconcile = "reconcile",

