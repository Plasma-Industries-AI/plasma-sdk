from enum import Enum

class ArchivePostResponse_part_revision_state(str, Enum):
    Draft = "draft",
    Released = "released",
    Obsolete = "obsolete",

