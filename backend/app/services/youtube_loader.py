import os
from urllib.parse import parse_qs, urlparse

from langchain_core.documents import Document
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import RequestBlocked
from youtube_transcript_api.proxies import WebshareProxyConfig


class TranscriptAccessBlocked(Exception):
    """Raised when YouTube blocks transcript requests from the deployment IP."""


def extract_video_id(url: str):
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()

    if host in {"youtu.be", "www.youtu.be"}:
        return parsed.path.strip("/").split("/")[0][:11] or None

    parts = [part for part in parsed.path.split("/") if part]
    if len(parts) >= 2 and parts[0] in {"shorts", "live", "embed"}:
        return parts[1][:11]

    video_id = parse_qs(parsed.query).get("v", [None])[0]
    return video_id[:11] if video_id else None


def load_youtube_transcript(url: str):
    video_id = extract_video_id(url)
    if not video_id:
        raise ValueError("Invalid YouTube URL. Please provide a valid video link.")

    proxy_username = os.getenv("WEBSHARE_PROXY_USERNAME")
    proxy_password = os.getenv("WEBSHARE_PROXY_PASSWORD")

    api_options = {}
    if proxy_username and proxy_password:
        api_options["proxy_config"] = WebshareProxyConfig(
            proxy_username=proxy_username,
            proxy_password=proxy_password,
        )

    api = YouTubeTranscriptApi(**api_options)

    try:
        transcript = api.fetch(video_id=video_id, languages=["en", "hi"])
    except RequestBlocked as exc:
        raise TranscriptAccessBlocked(
            "YouTube blocked transcript requests from this server. "
            "Configure WEBSHARE_PROXY_USERNAME and WEBSHARE_PROXY_PASSWORD "
            "with a rotating residential proxy, then redeploy."
        ) from exc

    docs = []
    current_text = []
    start_time = 0.0

    for index, chunk in enumerate(transcript):
        if index % 20 == 0:
            if current_text:
                docs.append(
                    Document(
                        page_content=" ".join(current_text).strip(),
                        metadata={"source": url, "timestamp": start_time},
                    )
                )
            current_text = []
            start_time = chunk.start

        current_text.append(chunk.text)

    if current_text:
        docs.append(
            Document(
                page_content=" ".join(current_text).strip(),
                metadata={"source": url, "timestamp": start_time},
            )
        )

    if not docs:
        raise ValueError(
            "No transcript captions were found for this video in English or Hindi."
        )

    return docs
