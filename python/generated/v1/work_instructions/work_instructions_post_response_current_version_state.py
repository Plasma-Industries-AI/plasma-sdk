from enum import Enum

class WorkInstructionsPostResponse_current_version_state(str, Enum):
    Draft = "draft",
    Published = "published",
    Retired = "retired",

