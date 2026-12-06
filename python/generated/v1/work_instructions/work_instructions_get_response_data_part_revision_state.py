from enum import Enum

class WorkInstructionsGetResponse_data_part_revision_state(str, Enum):
    Draft = "draft",
    Released = "released",
    Obsolete = "obsolete",

