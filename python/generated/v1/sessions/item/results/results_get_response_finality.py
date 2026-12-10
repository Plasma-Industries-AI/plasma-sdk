from enum import Enum

class ResultsGetResponse_finality(str, Enum):
    Provisional = "provisional",
    Complete = "complete",
    Final = "final",

