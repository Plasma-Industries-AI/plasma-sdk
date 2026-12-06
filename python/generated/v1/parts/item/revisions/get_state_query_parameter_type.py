from enum import Enum

class GetStateQueryParameterType(str, Enum):
    Draft = "draft",
    Released = "released",
    Obsolete = "obsolete",

