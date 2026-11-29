from app.core.database import get_supabase
from typing import List, Dict

chat_sessions: Dict[str, List] = {}


def add_message(session_id: str, role: str, content: str):
    if session_id not in chat_sessions:
        chat_sessions[session_id] = []
    chat_sessions[session_id].append({"role": role, "content": content})
    
    # Persist to Supabase if available
    try:
        db = get_supabase()
        db.table("chat_messages").insert({
            "session_id": session_id,
            "role": role,
            "content": content
        }).execute()
    except Exception:
        pass  # Fallback to in-memory only


def get_chat_history(session_id: str) -> List[Dict]:
    if session_id in chat_sessions:
        return chat_sessions[session_id]
    # Try loading from Supabase
    try:
        db = get_supabase()
        result = db.table("chat_messages").select("*").eq("session_id", session_id).order("created_at").execute()
        messages = [{"role": r["role"], "content": r["content"]} for r in result.data]
        chat_sessions[session_id] = messages
        return messages
    except Exception:
        return []
