"""Database module for Grant Services AI Firm."""
from .supabase_client import SupabaseClient, get_db_client

__all__ = ["SupabaseClient", "get_db_client"]
