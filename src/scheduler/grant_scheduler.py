"""Automated scheduling for daily grant scans."""
import schedule
import time
import json
import re
from datetime import datetime, date
from pathlib import Path
from typing import Optional, List, Dict, Any
import sys

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.crews.grant_crew import GrantScoutCrew
from src.utils.deduplication import deduplicate_grants
from src.utils.tracking import GrantTracker
from src.utils.state_filter import StateFilter
from src.config import SCHEDULER_CONFIG
from src.database.supabase_client import get_db_client


class GrantScheduler:
    """Manages automated daily grant scanning."""

    def __init__(self, log_directory: Optional[str] = None, state_filter: Optional[str] = None):
        """
        Initialize the grant scheduler.

        Args:
            log_directory: Directory to save scan logs (default from config)
            state_filter: Optional state code to filter results (e.g., 'CA', 'NY')
        """
        self.log_dir = Path(log_directory or SCHEDULER_CONFIG["log_directory"])
        self.log_dir.mkdir(exist_ok=True)

        self.crew = GrantScoutCrew()
        self.tracker = GrantTracker(storage_dir=str(self.log_dir))
        self.state_filter = StateFilter(state_filter) if state_filter else StateFilter(None)

        self.scan_time = SCHEDULER_CONFIG.get("daily_scan_time", "09:00")
        self.is_running = False

    def run_scan(self, keywords: str = "law enforcement", save_log: bool = True) -> Dict[str, Any]:
        """
        Run a complete grant scan.

        Args:
            keywords: Search keywords
            save_log: Whether to save results to log file

        Returns:
            Dictionary with scan results and metadata
        """
        print(f"\n{'='*80}")
        print(f"🔍 AUTOMATED GRANT SCAN - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*80}\n")

        scan_start = datetime.now()

        try:
            # Run the grant search
            results_text = self.crew.search_grants(keywords=keywords)

            # Parse results (simplified - in production would parse structured data)
            # For now, we'll execute the tools directly to get structured data
            from src.agents.grant_scout import create_grant_scout_agent
            agent = create_grant_scout_agent()

            # Get raw grant data from each tool
            all_grants = []

            for tool in agent.tools:
                try:
                    tool_result = tool._run(keywords=keywords)
                    # Parse tool results to extract grants
                    # (This is simplified - actual implementation would need proper parsing)
                    print(f"✓ Scanned: {tool.name}")
                except Exception as e:
                    print(f"⚠ Error with {tool.name}: {str(e)}")

            # Parse grants from results
            grants = self._parse_grants_from_results(results_text)

            # For now, create scan summary from text results
            scan_result = {
                "scan_date": date.today().isoformat(),
                "scan_time": datetime.now().isoformat(),
                "keywords": keywords,
                "results_text": results_text,
                "duration_seconds": (datetime.now() - scan_start).total_seconds(),
                "state_filter": self.state_filter.state_code,
                "state_name": self.state_filter.state_name,
                "grants_found": len(grants)
            }

            # Save to database
            self._save_to_database(scan_result, grants)

            # Save log if requested
            if save_log:
                self._save_scan_log(scan_result)

            print(f"\n✅ Scan completed in {scan_result['duration_seconds']:.2f} seconds")
            print(f"📁 Log saved to: {self.log_dir}")
            print(f"💾 Database updated with {len(grants)} grants")

            return scan_result

        except Exception as e:
            error_result = {
                "scan_date": date.today().isoformat(),
                "scan_time": datetime.now().isoformat(),
                "keywords": keywords,
                "error": str(e),
                "duration_seconds": (datetime.now() - scan_start).total_seconds()
            }

            if save_log:
                self._save_scan_log(error_result, success=False)

            print(f"\n❌ Scan failed: {str(e)}")
            return error_result

    def _save_scan_log(self, scan_result: Dict[str, Any], success: bool = True):
        """Save scan results to dated log file."""
        today = date.today()
        log_file = self.log_dir / f"grant_scan_{today.isoformat()}.json"

        try:
            with open(log_file, 'w') as f:
                json.dump(scan_result, f, indent=2, default=str)
            print(f"📝 Log saved: {log_file}")
        except Exception as e:
            print(f"⚠ Could not save log: {e}")

    def _parse_grants_from_results(self, results_text: str) -> List[Dict[str, Any]]:
        """Parse grant opportunities from scan results text."""
        grants = []

        print(f"\n📊 Parsing grants from {len(results_text)} characters of text...")

        # Split by "GRANT #" markers
        grant_sections = re.split(r'GRANT #\d+:', results_text, flags=re.IGNORECASE)
        print(f"   Found {len(grant_sections)-1} grant section(s)")

        for section in grant_sections[1:]:  # Skip first empty split
            try:
                # Initialize grant data
                title = ""
                agency_source = ""
                deadline = None
                url = ""
                status = "active"
                opp_number = ""
                description = ""

                # Extract title - first line before any **field:**
                title_line = section.strip().split('\n')[0].strip()
                if title_line and len(title_line) > 10 and '**' not in title_line:
                    title = title_line

                # Extract agency - format: **Funding Agency:** with list items
                agency_match = re.search(r'\*\*Funding Agency:\*\*\s*\n-\s*(.+?)(?:\n\n|\n\*\*)', section, re.MULTILINE | re.DOTALL)
                if agency_match:
                    agency_source = agency_match.group(1).strip()

                # Extract deadline - format: **Application Deadline:**
                deadline_match = re.search(r'\*\*Application Deadline:\*\*\s*\n-\s*\*\*(.+?)\*\*', section, re.MULTILINE)
                if deadline_match:
                    deadline_text = deadline_match.group(1).strip()
                    # Extract date
                    date_match = re.search(r'(\w+ \d{1,2}, \d{4})', deadline_text)
                    if date_match:
                        try:
                            deadline_date = datetime.strptime(date_match.group(1), '%B %d, %Y').date()
                            deadline = deadline_date.isoformat()
                        except:
                            pass

                # Extract URL - format: **Direct Application URL:** or **Application URL:**
                url_match = re.search(r'\*\*(?:Direct )?Application URL:\*\*\s*(https?://[^\s\n]+)', section, re.MULTILINE)
                if url_match:
                    url = url_match.group(1).strip()

                # Extract funding amounts - look for various formats
                funding_min = None
                funding_max = None

                # Try to find funding amounts in various formats
                funding_patterns = [
                    r'\$\s*([0-9,]+(?:\.[0-9]{2})?)\s*(?:to|[-–])\s*\$\s*([0-9,]+(?:\.[0-9]{2})?)',  # $100,000 to $500,000
                    r'Up to \$\s*([0-9,]+(?:\.[0-9]{2})?)',  # Up to $500,000
                    r'Award Amount.*?\$\s*([0-9,]+(?:\.[0-9]{2})?)',  # Award Amount: $500,000
                    r'Total.*?[Aa]vailable.*?\$\s*([0-9,]+(?:\.[0-9]{2})?)',  # Total available: $2,000,000
                ]

                for pattern in funding_patterns:
                    funding_match = re.search(pattern, section, re.IGNORECASE)
                    if funding_match:
                        try:
                            if len(funding_match.groups()) == 2:
                                # Range format
                                funding_min = float(funding_match.group(1).replace(',', ''))
                                funding_max = float(funding_match.group(2).replace(',', ''))
                            else:
                                # Single amount (max)
                                funding_max = float(funding_match.group(1).replace(',', ''))
                            break
                        except:
                            pass

                # Extract description - markdown format: **PROGRAM DESCRIPTION:**
                desc_match = re.search(r'\*\*PROGRAM DESCRIPTION:\*\*\s*\n(.+?)(?:\n\n|\*\*[A-Z])', section, re.MULTILINE | re.DOTALL)
                if desc_match:
                    description = desc_match.group(1).strip()[:500]
                else:
                    description = title

                # Only save if we have minimum required fields
                if title and url:
                    grant = {
                        "title": title,
                        "agency_source": agency_source or "Federal",
                        "deadline": deadline,
                        "funding_min": funding_min,
                        "funding_max": funding_max,
                        "url": url,
                        "status": status,
                        "opportunity_number": opp_number if opp_number else None,
                        "description": description
                    }
                    grants.append(grant)
                    print(f"   ✓ Parsed grant: {title[:60]}...")

            except Exception as e:
                print(f"   ⚠ Error parsing grant section: {e}")
                continue

        return grants

    def _save_to_database(self, scan_result: Dict[str, Any], grants: List[Dict[str, Any]]):
        """Save scan results and grants to Supabase."""
        try:
            db = get_db_client(use_service_role=True)

            # Save grants to database
            saved_count = 0
            for grant in grants:
                result = db.save_grant(grant)
                if result:
                    saved_count += 1

            print(f"💾 Saved {saved_count}/{len(grants)} grants to database")

            # Save scan log to database
            scan_log = {
                "scan_date": scan_result.get("scan_date"),
                "sources_checked": 8,  # We check 8 sources
                "grants_found": len(grants),
                "new_this_week": 0,  # TODO: Calculate from tracking
                "duration_seconds": scan_result.get("duration_seconds"),
                "keywords": scan_result.get("keywords"),
                "state_filter": scan_result.get("state_filter")
            }

            log_result = db.save_scan_log(scan_log)
            if log_result:
                print(f"💾 Saved scan log to database (ID: {log_result.get('id')})")

        except Exception as e:
            print(f"⚠ Error saving to database: {e}")

    def schedule_daily_scan(self, time_str: Optional[str] = None):
        """
        Schedule daily automated scans.

        Args:
            time_str: Time to run scan in "HH:MM" format (default from config)
        """
        scan_time = time_str or self.scan_time

        # Schedule the daily scan
        schedule.every().day.at(scan_time).do(self.run_scan)

        print(f"\n{'='*80}")
        print(f"⏰ SCHEDULER ACTIVATED")
        print(f"{'='*80}")
        print(f"Daily scan scheduled for: {scan_time}")
        print(f"Log directory: {self.log_dir}")
        if self.state_filter.state_code:
            print(f"State filter: {self.state_filter.state_code} ({self.state_filter.state_name})")
        print(f"Press Ctrl+C to stop\n")

        self.is_running = True

        try:
            while self.is_running:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
        except KeyboardInterrupt:
            print("\n\n⏹ Scheduler stopped by user")
            self.is_running = False

    def run_once(self):
        """Run a single scan immediately."""
        return self.run_scan()

    def stop(self):
        """Stop the scheduler."""
        self.is_running = False
        print("Scheduler stopped")

    def get_scan_history(self, days: int = 7) -> List[Dict[str, Any]]:
        """
        Get scan history for the last N days.

        Args:
            days: Number of days to look back

        Returns:
            List of scan results from log files
        """
        history = []
        today = date.today()

        for i in range(days):
            scan_date = today - timedelta(days=i)
            log_file = self.log_dir / f"grant_scan_{scan_date.isoformat()}.json"

            if log_file.exists():
                try:
                    with open(log_file, 'r') as f:
                        history.append(json.load(f))
                except Exception as e:
                    print(f"Warning: Could not read {log_file}: {e}")

        return history


def run_daily_scan(keywords: str = "law enforcement", state: Optional[str] = None):
    """
    Convenience function to run a single daily scan.

    Args:
        keywords: Search keywords
        state: Optional state code filter
    """
    scheduler = GrantScheduler(state_filter=state)
    return scheduler.run_once()


if __name__ == "__main__":
    # Run scheduler when executed directly
    import argparse

    parser = argparse.ArgumentParser(description="Grant Scout Automated Scheduler")
    parser.add_argument("--once", action="store_true", help="Run once and exit")
    parser.add_argument("--time", type=str, help="Daily scan time (HH:MM)")
    parser.add_argument("--state", type=str, help="State code filter (e.g., CA, NY)")
    parser.add_argument("--keywords", type=str, default="law enforcement", help="Search keywords")

    args = parser.parse_args()

    scheduler = GrantScheduler(state_filter=args.state)

    if args.once:
        print("Running single scan...")
        scheduler.run_scan(keywords=args.keywords)
    else:
        print("Starting scheduled daily scans...")
        scheduler.schedule_daily_scan(time_str=args.time)
