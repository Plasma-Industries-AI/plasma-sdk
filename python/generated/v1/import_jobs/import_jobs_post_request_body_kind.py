from enum import Enum

class ImportJobsPostRequestBody_kind(str, Enum):
    Load = "load",
    Reconcile = "reconcile",

