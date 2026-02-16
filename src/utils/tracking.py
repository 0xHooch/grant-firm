"""Grant tracking utilities for identifying new grants."""
import json
import os
from datetime import datetime, timedelta, date
from pathlib import Path
from typing import List, Dict, Any, Optional
from .deduplication import generate_grant_hash


class GrantTracker:
    """Tracks grants over time to identify new opportunities."""

    def __init__(self, storage_dir: str = "grant_logs"):
        """Initialize the grant tracker."""
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(exist_ok=True)
        self.history_file = self.storage_dir / "grant_history.json"
        self.history = self._load_history()

    def _load_history(self) -> Dict[str, Any]:
        """Load grant history from storage."""
        if self.history_file.exists():
            try:
                with open(self.history_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Warning: Could not load history: {e}")
                return {"grants": {}, "last_updated": None}
        return {"grants": {}, "last_updated": None}

    def _save_history(self):
        """Save grant history to storage."""
        try:
            with open(self.history_file, 'w') as f:
                json.dump(self.history, f, indent=2, default=str)
        except Exception as e:
            print(f"Error saving history: {e}")

    def mark_grants_as_new(self, grants: List[Dict[str, Any]], days: int = 7) -> List[Dict[str, Any]]:
        """
        Mark grants as 'new' if they appeared in the last N days.

        Args:
            grants: List of grant opportunities
            days: Number of days to consider as 'new' (default: 7)

        Returns:
            Grant list with 'is_new' and 'new_this_week' flags added
        """
        today = datetime.now().date()
        cutoff_date = today - timedelta(days=days)

        marked_grants = []

        for grant in grants:
            grant_copy = grant.copy()
            grant_hash = generate_grant_hash(grant)

            # Check if grant exists in history
            if grant_hash in self.history["grants"]:
                # Grant seen before
                first_seen = datetime.fromisoformat(self.history["grants"][grant_hash]["first_seen"]).date()
                grant_copy['is_new'] = False
                grant_copy['new_this_week'] = False
                grant_copy['first_seen'] = first_seen.isoformat()
                grant_copy['days_since_first_seen'] = (today - first_seen).days
            else:
                # New grant
                grant_copy['is_new'] = True
                grant_copy['new_this_week'] = True
                grant_copy['first_seen'] = today.isoformat()
                grant_copy['days_since_first_seen'] = 0

                # Add to history
                self.history["grants"][grant_hash] = {
                    "first_seen": today.isoformat(),
                    "title": grant.get('title', ''),
                    "opportunity_number": grant.get('opportunity_number', ''),
                    "source": grant.get('source', ''),
                }

            marked_grants.append(grant_copy)

        # Update last_updated timestamp
        self.history["last_updated"] = datetime.now().isoformat()
        self._save_history()

        return marked_grants

    def get_new_grants(self, grants: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Filter to return only grants that are new this week.

        Args:
            grants: List of grant opportunities with 'new_this_week' flag

        Returns:
            List of grants marked as new this week
        """
        return [g for g in grants if g.get('new_this_week', False)]

    def cleanup_old_grants(self, days: int = 90):
        """
        Remove grants from history that haven't been seen in N days.

        Args:
            days: Number of days of inactivity before removal
        """
        today = datetime.now().date()
        cutoff_date = today - timedelta(days=days)

        grants_to_remove = []

        for grant_hash, grant_info in self.history["grants"].items():
            first_seen = datetime.fromisoformat(grant_info["first_seen"]).date()
            if first_seen < cutoff_date:
                grants_to_remove.append(grant_hash)

        for grant_hash in grants_to_remove:
            del self.history["grants"][grant_hash]

        if grants_to_remove:
            print(f"Cleaned up {len(grants_to_remove)} old grants from history")
            self._save_history()

    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics about tracked grants."""
        total_grants = len(self.history["grants"])
        last_updated = self.history.get("last_updated")

        return {
            "total_grants_tracked": total_grants,
            "last_updated": last_updated,
            "storage_location": str(self.history_file)
        }
