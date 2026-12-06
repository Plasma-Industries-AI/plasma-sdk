from enum import Enum

class RevisionsGetResponse_data_state(str, Enum):
    Draft = "draft",
    Released = "released",
    Obsolete = "obsolete",

