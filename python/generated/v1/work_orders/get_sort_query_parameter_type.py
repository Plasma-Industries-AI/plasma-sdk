from enum import Enum

class GetSortQueryParameterType(str, Enum):
    Created_at = "created_at",
    Minus_created_at = "-created_at",
    Updated_at = "updated_at",

