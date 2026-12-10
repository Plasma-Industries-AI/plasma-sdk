from enum import Enum

class FindingsGetResponse_findings_finality(str, Enum):
    Provisional = "provisional",
    Complete = "complete",
    Final = "final",

