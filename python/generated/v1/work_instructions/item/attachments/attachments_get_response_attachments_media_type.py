from enum import Enum

class AttachmentsGetResponse_attachments_media_type(str, Enum):
    ApplicationPdf = "application/pdf",
    ImagePng = "image/png",
    ImageJpeg = "image/jpeg",
    ImageWebp = "image/webp",
    VideoMp4 = "video/mp4",
    TextPlain = "text/plain",
    TextHtml = "text/html",

