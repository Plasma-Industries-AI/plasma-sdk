from enum import Enum

class RevisionsPostResponse_state(str, Enum):
    Draft = "draft",
    Released = "released",
    Obsolete = "obsolete",

