from youtube_transcript_api import YouTubeTranscriptApi
from langchain_core.documents import Document

from urllib.parse import urlparse, parse_qs

def extract_video_id(url: str):
    # Fix 1: Handle modern paths like /shorts/ or /live/
    if "/shorts/" in url:
        return url.split("/shorts/")[1].split("?")[0].split("&")[0][:11]
    if "/live/" in url:
        return url.split("/live/")[1].split("?")[0].split("&")[0][:11]
        
    # Fix 2: Check for short links BEFORE checking for general "v"
    if "youtu.be/" in url:
        # Remove any trailing query parameters like ?t=30s
        return url.split("youtu.be/")[1].split("?")[0].split("&")[0][:11]
    
    # Fix 3: Use standard query parsing for watch?v= links
    if "v=" in url:
        parsed_url = urlparse(url)
        captured_params = parse_qs(parsed_url.query)
        if "v" in captured_params:
            return captured_params["v"][0]
            
    return None


    
def load_youtube_transcript(url: str):
        id = extract_video_id(url)
        api = YouTubeTranscriptApi()
        transcript = api.fetch(video_id=id, languages=["en", "hi"])
        
        docs = []
        
        current_text = ""
        start_time = 0

        for i, chunk in enumerate(transcript):

            if i % 20 == 0:
                current_text = ""
                start_time = chunk.start

            current_text += " " + chunk.text

            # create larger chunk every 20 subtitles
            if i % 20 == 19:

                doc = Document(
                    page_content=current_text.strip(),
                    metadata={
                        "source": url,
                        "timestamp": start_time
                    }
                )
                docs.append(doc)
            
        return docs
