from enum import Enum

class GetSortQueryParameterType(str, Enum):
    Key = "key",
    Minus_key = "-key",
    Updated_at = "updated_at",

