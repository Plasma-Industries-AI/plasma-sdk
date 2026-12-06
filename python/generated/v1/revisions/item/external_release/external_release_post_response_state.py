from enum import Enum

class ExternalReleasePostResponse_state(str, Enum):
    Draft = "draft",
    Released = "released",
    Obsolete = "obsolete",

