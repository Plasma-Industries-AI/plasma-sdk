from enum import Enum

class PatchResponse_part_revision_state(str, Enum):
    Draft = "draft",
    Released = "released",
    Obsolete = "obsolete",

