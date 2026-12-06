from enum import Enum

class ExternalReleasePostResponse_signature_meaning(str, Enum):
    Approved = "approved",
    Reviewed = "reviewed",
    Responsible = "responsible",

