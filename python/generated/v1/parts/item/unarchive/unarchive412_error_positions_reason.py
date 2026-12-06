from enum import Enum

class Unarchive412Error_positions_reason(str, Enum):
    Missing_or_cross_org = "missing_or_cross_org",
    Archived = "archived",
    Self = "self",

