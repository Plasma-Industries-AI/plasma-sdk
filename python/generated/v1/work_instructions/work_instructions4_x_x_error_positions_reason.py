from enum import Enum

class WorkInstructions4XXError_positions_reason(str, Enum):
    Missing_or_cross_org = "missing_or_cross_org",
    Archived = "archived",
    Self = "self",

