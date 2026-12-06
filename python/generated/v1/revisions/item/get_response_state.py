from enum import Enum

class GetResponse_state(str, Enum):
    Draft = "draft",
    Released = "released",
    Obsolete = "obsolete",

