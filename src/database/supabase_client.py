"""
Supabase Database Client for Grant Services AI Firm

Provides database connection and operations for all agents.
Uses service role for system operations (Grant Scout, Proposal Writer)
to bypass RLS when needed.
"""
import os
from typing import Optional, Dict, List, Any
from datetime import datetime, date
from supabase import create_client, Client
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
env_path = Path(__file__).parent.parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

# Supabase configuration
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY")
SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_KEY")

# Validate configuration
if not SUPABASE_URL:
    raise ValueError("SUPABASE_URL not found in environment variables")
if not SUPABASE_SERVICE_KEY:
    raise ValueError("SUPABASE_SERVICE_KEY not found in environment variables")


class SupabaseClient:
    """Supabase database client with service role access."""

    def __init__(self, use_service_role: bool = True):
        """
        Initialize Supabase client.

        Args:
            use_service_role: If True, uses service role key (bypasses RLS).
                             If False, uses anon key (subject to RLS).
        """
        key = SUPABASE_SERVICE_KEY if use_service_role else SUPABASE_ANON_KEY
        self.client: Client = create_client(SUPABASE_URL, key)
        self.use_service_role = use_service_role

    # =========================================================================
    # AGENCIES
    # =========================================================================

    def create_agency(self, agency_data: Dict[str, Any]) -> Optional[Dict]:
        """Create a new agency profile."""
        try:
            result = self.client.table("agencies").insert(agency_data).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            print(f"Error creating agency: {e}")
            return None

    def get_agency(self, agency_id: str) -> Optional[Dict]:
        """Get agency by ID."""
        try:
            result = self.client.table("agencies").select("*").eq("id", agency_id).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            print(f"Error fetching agency: {e}")
            return None

    def get_agencies(self) -> List[Dict]:
        """Get all agencies."""
        try:
            result = self.client.table("agencies").select("*").execute()
            return result.data if result.data else []
        except Exception as e:
            print(f"Error fetching agencies: {e}")
            return []

    # =========================================================================
    # GRANTS
    # =========================================================================

    def save_grant(self, grant_data: Dict[str, Any]) -> Optional[Dict]:
        """
        Save a grant opportunity.
        Checks for duplicates based on URL before inserting.
        """
        try:
            # Check if grant already exists by URL
            existing = self.client.table("grants")\
                .select("id, last_verified_date")\
                .eq("url", grant_data.get("url"))\
                .execute()

            if existing.data:
                # Update existing grant's last_verified_date
                grant_id = existing.data[0]["id"]
                update_data = {
                    "last_verified_date": date.today().isoformat(),
                    "status": grant_data.get("status", "active")
                }
                result = self.client.table("grants")\
                    .update(update_data)\
                    .eq("id", grant_id)\
                    .execute()
                return result.data[0] if result.data else None
            else:
                # Insert new grant
                result = self.client.table("grants").insert(grant_data).execute()
                return result.data[0] if result.data else None

        except Exception as e:
            print(f"Error saving grant: {e}")
            return None

    def get_active_grants(self) -> List[Dict]:
        """Get all active grants with future deadlines."""
        try:
            today = date.today().isoformat()
            result = self.client.table("grants")\
                .select("*")\
                .eq("status", "active")\
                .gte("deadline", today)\
                .order("deadline")\
                .execute()
            return result.data if result.data else []
        except Exception as e:
            print(f"Error fetching active grants: {e}")
            return []

    def get_grants(self, limit: int = 100) -> List[Dict]:
        """Get recent grants."""
        try:
            result = self.client.table("grants")\
                .select("*")\
                .order("created_at", desc=True)\
                .limit(limit)\
                .execute()
            return result.data if result.data else []
        except Exception as e:
            print(f"Error fetching grants: {e}")
            return []

    # =========================================================================
    # PROPOSALS
    # =========================================================================

    def save_proposal(self, proposal_data: Dict[str, Any]) -> Optional[Dict]:
        """Save a proposal draft."""
        try:
            result = self.client.table("proposals").insert(proposal_data).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            print(f"Error saving proposal: {e}")
            return None

    def get_proposal(self, proposal_id: str) -> Optional[Dict]:
        """Get proposal by ID."""
        try:
            result = self.client.table("proposals").select("*").eq("id", proposal_id).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            print(f"Error fetching proposal: {e}")
            return None

    def get_proposals(self, agency_id: Optional[str] = None) -> List[Dict]:
        """Get proposals, optionally filtered by agency."""
        try:
            query = self.client.table("proposals").select("*")
            if agency_id:
                query = query.eq("agency_id", agency_id)
            result = query.order("created_at", desc=True).execute()
            return result.data if result.data else []
        except Exception as e:
            print(f"Error fetching proposals: {e}")
            return []

    def update_proposal(self, proposal_id: str, updates: Dict[str, Any]) -> Optional[Dict]:
        """Update a proposal."""
        try:
            result = self.client.table("proposals")\
                .update(updates)\
                .eq("id", proposal_id)\
                .execute()
            return result.data[0] if result.data else None
        except Exception as e:
            print(f"Error updating proposal: {e}")
            return None

    # =========================================================================
    # SCAN LOGS
    # =========================================================================

    def save_scan_log(self, log_data: Dict[str, Any]) -> Optional[Dict]:
        """Save a Grant Scout scan log."""
        try:
            result = self.client.table("scan_logs").insert(log_data).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            print(f"Error saving scan log: {e}")
            return None

    def get_scan_logs(self, limit: int = 50) -> List[Dict]:
        """Get recent scan logs."""
        try:
            result = self.client.table("scan_logs")\
                .select("*")\
                .order("created_at", desc=True)\
                .limit(limit)\
                .execute()
            return result.data if result.data else []
        except Exception as e:
            print(f"Error fetching scan logs: {e}")
            return []

    def get_scan_statistics(self, days: int = 30) -> Dict[str, Any]:
        """Get scan statistics for the last N days."""
        try:
            # This is a simplified version - in production you'd use PostgREST functions
            logs = self.get_scan_logs(limit=days)

            total_scans = len(logs)
            total_grants_found = sum(log.get("grants_found", 0) for log in logs)
            total_new_this_week = sum(log.get("new_this_week", 0) for log in logs)
            avg_duration = sum(log.get("duration_seconds", 0) for log in logs) / total_scans if total_scans > 0 else 0

            return {
                "total_scans": total_scans,
                "total_grants_found": total_grants_found,
                "total_new_this_week": total_new_this_week,
                "average_duration_seconds": round(avg_duration, 2)
            }
        except Exception as e:
            print(f"Error calculating scan statistics: {e}")
            return {}

    # =========================================================================
    # BUDGETS
    # =========================================================================

    def save_budget(self, budget_data: Dict[str, Any]) -> Optional[Dict]:
        """Save a budget."""
        try:
            result = self.client.table("budgets").insert(budget_data).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            print(f"Error saving budget: {e}")
            return None

    def get_budget(self, budget_id: str) -> Optional[Dict]:
        """Get budget by ID."""
        try:
            result = self.client.table("budgets").select("*").eq("id", budget_id).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            print(f"Error fetching budget: {e}")
            return None

    def get_budgets(self, agency_id: Optional[str] = None) -> List[Dict]:
        """Get budgets, optionally filtered by agency."""
        try:
            query = self.client.table("budgets").select("*")
            if agency_id:
                query = query.eq("agency_id", agency_id)
            result = query.order("created_at", desc=True).execute()
            return result.data if result.data else []
        except Exception as e:
            print(f"Error fetching budgets: {e}")
            return []

    # =========================================================================
    # APPROVAL QUEUE
    # =========================================================================

    def add_to_approval_queue(self, queue_data: Dict[str, Any]) -> Optional[Dict]:
        """Add an item to the approval queue."""
        try:
            result = self.client.table("approval_queue").insert(queue_data).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            print(f"Error adding to approval queue: {e}")
            return None

    def get_pending_approvals(self, agency_id: Optional[str] = None) -> List[Dict]:
        """Get pending approval items."""
        try:
            query = self.client.table("approval_queue")\
                .select("*")\
                .eq("status", "pending")

            if agency_id:
                query = query.eq("agency_id", agency_id)

            result = query.order("created_at").execute()
            return result.data if result.data else []
        except Exception as e:
            print(f"Error fetching pending approvals: {e}")
            return []

    # =========================================================================
    # UTILITY
    # =========================================================================

    def health_check(self) -> bool:
        """Test database connection."""
        try:
            # Simple query to test connection
            result = self.client.table("agencies").select("count").execute()
            return True
        except Exception as e:
            print(f"Database health check failed: {e}")
            return False


# Singleton instance for convenience
_db_client = None


def get_db_client(use_service_role: bool = True) -> SupabaseClient:
    """Get or create the database client singleton."""
    global _db_client
    if _db_client is None:
        _db_client = SupabaseClient(use_service_role=use_service_role)
    return _db_client
