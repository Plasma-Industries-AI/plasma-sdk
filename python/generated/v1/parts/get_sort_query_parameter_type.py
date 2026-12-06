from enum import Enum

class GetSortQueryParameterType(str, Enum):
    Part_number = "part_number",
    Minus_part_number = "-part_number",
    Updated_at = "updated_at",

