from enum import Enum

class GetResponse_current_version_state(str, Enum):
    Draft = "draft",
    Published = "published",
    Retired = "retired",

