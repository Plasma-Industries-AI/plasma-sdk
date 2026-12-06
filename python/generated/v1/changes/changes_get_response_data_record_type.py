from enum import Enum

class ChangesGetResponse_data_record_type(str, Enum):
    Part = "part",
    Revision = "revision",
    Operation = "operation",
    Work_instruction = "work_instruction",
    Work_order = "work_order",
    Session = "session",

