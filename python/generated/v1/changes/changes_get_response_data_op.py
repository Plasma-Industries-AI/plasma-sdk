from enum import Enum

class ChangesGetResponse_data_op(str, Enum):
    Upsert = "upsert",
    Delete = "delete",

