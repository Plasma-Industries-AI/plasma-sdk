from enum import Enum

class ObsoletePostResponse_state(str, Enum):
    Draft = "draft",
    Released = "released",
    Obsolete = "obsolete",

