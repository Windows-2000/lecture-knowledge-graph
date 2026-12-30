"""Day 4, part 1: turn a YouTube URL into clean, timestamped text."""
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

from youtube_transcript_api import YouTubeTranscriptApi, YouTubeTranscriptApiException

CACHE = Path("data/transcripts")
VIDEO_ID = re.compile(r"^[A-Za-z0-9_-]{11}$")


def parse_video_id(url):
    """Accept only real YouTube links and return the 11-character ID."""
    parts = urllib.parse.urlparse(url.strip())
    host = (parts.hostname or "").removeprefix("www.").removeprefix("m.")
    video = ""
    if parts.scheme == "https" and host == "youtu.be":
        video = parts.path.strip("/")
    elif parts.scheme == "https" and host == "youtube.com":
        if parts.path == "/watch":
            video = urllib.parse.parse_qs(parts.query).get("v", [""])[0]
        elif parts.path.startswith(("/live/", "/shorts/", "/embed/")):
            video = parts.path.split("/")[2]
    if not VIDEO_ID.match(video):
        raise ValueError(f"Not a valid YouTube video URL: {url}")
    return video


def fetch_metadata(video_id):
    """Title and channel from YouTube's public oEmbed endpoint."""
    watch = f"https://www.youtube.com/watch?v={video_id}"
    query = urllib.parse.urlencode({"url": watch, "format": "json"})
    try:
        with urllib.request.urlopen(f"https://www.youtube.com/oembed?{query}", timeout=20) as r:
            data = json.load(r)
        return {"title": data["title"], "channel": data["author_name"]}
    except Exception as error:  # metadata is nice to have, not essential
        print(f"  Could not read metadata: {error}")
        return {"title": f"Lecture {video_id}", "channel": "Unknown"}


def clean(text):
    """Remove [Music]-style tags and extra spaces."""
    return re.sub(r"\s+", " ", re.sub(r"\[[^\]]*\]", " ", text)).strip()


def fetch_segments(video_id):
    try:
        fetched = YouTubeTranscriptApi().fetch(video_id, languages=["en", "en-US", "en-GB"])
    except YouTubeTranscriptApiException as error:
        name = type(error).__name__
        hints = {"TranscriptsDisabled": "Captions are off. Pick another video.",
                 "NoTranscriptFound": "No English captions. Pick another video.",
                 "IpBlocked": "YouTube blocked this network. Wait, or use --transcript.",
                 "RequestBlocked": "YouTube blocked this request. Wait, or use --transcript.",
                 "VideoUnavailable": "The video is private or removed."}
        raise RuntimeError(f"{name}: {hints.get(name, 'See the guide.')}") from error
    return [(int(s.start), s.text) for s in fetched]


def read_manual_transcript(path):
    """Fallback: text copied from YouTube's 'Show transcript' panel."""
    segments, start = [], None
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        stamp = re.match(r"^\s*(?:(\d+):)?(\d{1,2}):(\d{2})\s*(.*)$", line)
        if stamp:
            hours, minutes, seconds, rest = stamp.groups()
            start = int(hours or 0) * 3600 + int(minutes) * 60 + int(seconds)
            if rest:
                segments.append((start, rest))
        elif start is not None and line.strip():
            segments.append((start, line))
    if not segments:
        raise RuntimeError("No timestamps found in the transcript file.")
    return segments


def to_blocks(segments, window=60):
    """Join captions into one line per minute: [seconds] text."""
    blocks, start, words = [], None, []
    for seconds, text in segments:
        if start is None:
            start = seconds
        if seconds - start >= window:
            blocks.append(f"[{start}] {clean(' '.join(words))}")
            start, words = seconds, []
        words.append(text)
    if words:
        blocks.append(f"[{start}] {clean(' '.join(words))}")
    return blocks


def extract(url, transcript_file=None):
    video_id = parse_video_id(url)
    segments = (read_manual_transcript(transcript_file) if transcript_file
                else fetch_segments(video_id))
    lecture = {"video_id": video_id, **fetch_metadata(video_id),
               "duration": segments[-1][0], "blocks": to_blocks(segments)}
    CACHE.mkdir(parents=True, exist_ok=True)
    (CACHE / f"{video_id}.json").write_text(json.dumps(lecture), encoding="utf-8")
    return lecture


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit('Usage: python extractor.py "YOUTUBE_URL"')
    result = extract(sys.argv[1])
    print(f"{result['title']} | {len(result['blocks'])} one-minute blocks")
    print("\n".join(result["blocks"][:3]))
