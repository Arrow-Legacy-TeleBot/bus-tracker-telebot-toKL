import os
from datetime import datetime, timezone

from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_SECRET_KEY = os.environ["SUPABASE_SECRET_KEY"]

supabase: Client = create_client(
    SUPABASE_URL,
    SUPABASE_SECRET_KEY,
)


def get_session(chat_id: int) -> dict | None:
    """Return a user's saved conversation state, or None."""
    response = (
        supabase.table("bot_sessions")
        .select("*")
        .eq("chat_id", chat_id)
        .limit(1)
        .execute()
    )

    return response.data[0] if response.data else None


def create_session(
    chat_id: int,
    telegram_user_id: int,
    username: str | None,
) -> dict:
    """
    Create a session.

    This assumes no session exists yet. Starting a new journey when one
    already exists should be handled as a separate, explicit action.
    """
    response = (
        supabase.table("bot_sessions")
        .insert(
            {
                "chat_id": chat_id,
                "telegram_user_id": telegram_user_id,
                "username": username,
                "state": "awaiting_bus_number",
            }
        )
        .execute()
    )

    return response.data[0]


def update_session(chat_id: int, changes: dict) -> dict:
    """
    Save selected fields and return the updated session.

    This simple helper is useful for illustrating the migration. For
    concurrent production updates, use the transaction strategy described
    below rather than relying on this helper alone.
    """
    payload = {
        **changes,
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }

    response = (
        supabase.table("bot_sessions")
        .update(payload)
        .eq("chat_id", chat_id)
        .execute()
    )

    if not response.data:
        raise RuntimeError(f"No bot session found for chat_id={chat_id}")

    return response.data[0]