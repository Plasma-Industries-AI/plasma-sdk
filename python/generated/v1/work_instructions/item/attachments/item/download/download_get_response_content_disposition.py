from enum import Enum

class DownloadGetResponse_content_disposition(str, Enum):
    Inline = "inline",
    Attachment = "attachment",

