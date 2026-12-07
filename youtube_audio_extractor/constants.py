FRAME_FILENAME = "frame_%04d.jpg"
FRAME_GLOB = "frame_*.jpg"
FRAME_JPEG_QUALITY = 2
DOWNLOADS_DIR = "downloads"
MAX_DIR_NAME_LENGTH = 50
TRUNCATION_SUFFIX = "..."
VIDEO_FORMAT = "bestvideo[height<=720][vcodec!^=av01]/bestvideo[vcodec!^=av01]"  # prefers <=720p; larger only when no smaller non-AV1 stream exists (snap ffmpeg cannot decode AV1)
MAX_FRAMES_PER_SECOND = 30
JS_RUNTIMES = ("deno", "node")  # programs yt-dlp may use to read YouTube pages, first found wins
FRAMES_FAILED_MESSAGE = "❌ The audio was saved, but the photos could not be saved: {error}"
FRAMES_DIR_SUFFIX = "_frames"
VIDEO_BASENAME = "video"
