from enum import Enum

class WithVersionGetResponse_state(str, Enum):
    Draft = "draft",
    Published = "published",
    Retired = "retired",

