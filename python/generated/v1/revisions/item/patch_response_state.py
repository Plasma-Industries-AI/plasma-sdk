from enum import Enum

class PatchResponse_state(str, Enum):
    Draft = "draft",
    Released = "released",
    Obsolete = "obsolete",

