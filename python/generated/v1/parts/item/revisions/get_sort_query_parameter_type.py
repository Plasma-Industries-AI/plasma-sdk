from enum import Enum

class GetSortQueryParameterType(str, Enum):
    Created_at = "created_at",
    Minus_created_at = "-created_at",
    Label = "label",
    Minus_label = "-label",
    Updated_at = "updated_at",

