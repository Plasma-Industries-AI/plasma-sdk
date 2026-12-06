from enum import Enum

class ImportJobsGetResponse_kind(str, Enum):
    Load = "load",
    Reconcile = "reconcile",

