#!/usr/bin/env python3
"""
Grant Scout Automated Scheduler

Run automated daily grant scans with full feature set:
- Complete federal source coverage (8 agencies)
- CFDA-targeted searches
- Deduplication
- New grant tracking
- State filtering
- Automated logging
"""
import sys

# Patch pkg_resources before importing anything else
import src.patch_pkg_resources

from src.scheduler.grant_scheduler import GrantScheduler

def main():
    print("""
    ╔═══════════════════════════════════════════════════════════════════════╗
    ║                                                                       ║
    ║           GRANT SCOUT AUTOMATED SCHEDULER                            ║
    ║                                                                       ║
    ║           Daily Automated Grant Monitoring System                    ║
    ║                                                                       ║
    ╚═══════════════════════════════════════════════════════════════════════╝
    """)

    print("Features:")
    print("✓ Monitors 8 federal grant sources")
    print("✓ Uses CFDA category codes for targeted searches")
    print("✓ Automatic deduplication")
    print("✓ 'New this week' tracking")
    print("✓ State filtering support")
    print("✓ Automated daily logging\n")

    # Parse command line arguments
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()

        if command == "--help" or command == "-h":
            print("""
Usage:
  python run_scheduled_scan.py [command] [options]

Commands:
  --once              Run a single scan and exit
  --schedule [TIME]   Start scheduled daily scans (default: 09:00)
  --state STATE       Filter results by state code (e.g., CA, NY, TX)
  --keywords WORDS    Custom search keywords (default: "law enforcement")
  --help              Show this help message

Examples:
  python run_scheduled_scan.py --once
  python run_scheduled_scan.py --schedule 09:00
  python run_scheduled_scan.py --once --state CA
  python run_scheduled_scan.py --once --keywords "equipment training"
            """)
            return

        elif command == "--once":
            # Run single scan
            state = None
            keywords = "law enforcement"

            # Check for additional options
            if "--state" in sys.argv:
                idx = sys.argv.index("--state")
                if idx + 1 < len(sys.argv):
                    state = sys.argv[idx + 1].upper()

            if "--keywords" in sys.argv:
                idx = sys.argv.index("--keywords")
                if idx + 1 < len(sys.argv):
                    keywords = sys.argv[idx + 1]

            print(f"\n🔍 Running single scan...")
            if state:
                print(f"📍 State filter: {state}")
            print(f"🔑 Keywords: {keywords}\n")

            scheduler = GrantScheduler(state_filter=state)
            result = scheduler.run_scan(keywords=keywords)

            print(f"\n✅ Scan complete!")
            print(f"Duration: {result.get('duration_seconds', 0):.2f} seconds")
            print(f"Log directory: {scheduler.log_dir}\n")

        elif command == "--schedule":
            # Start scheduled scans
            time_str = "09:00"
            state = None
            keywords = "law enforcement"

            # Check for time argument
            if len(sys.argv) > 2 and not sys.argv[2].startswith("--"):
                time_str = sys.argv[2]

            # Check for additional options
            if "--state" in sys.argv:
                idx = sys.argv.index("--state")
                if idx + 1 < len(sys.argv):
                    state = sys.argv[idx + 1].upper()

            if "--keywords" in sys.argv:
                idx = sys.argv.index("--keywords")
                if idx + 1 < len(sys.argv):
                    keywords = sys.argv[idx + 1]

            print(f"\n⏰ Starting scheduled daily scans")
            print(f"⏱  Scan time: {time_str}")
            if state:
                print(f"📍 State filter: {state}")
            print(f"🔑 Keywords: {keywords}")
            print(f"📂 Logs will be saved to: grant_logs/")
            print(f"\nPress Ctrl+C to stop...\n")

            scheduler = GrantScheduler(state_filter=state)
            scheduler.schedule_daily_scan(time_str=time_str)

        else:
            print(f"Unknown command: {command}")
            print("Use --help for usage information")

    else:
        # Interactive mode
        print("Choose an option:")
        print("1. Run single scan now")
        print("2. Start scheduled daily scans")
        print("3. Exit")
        print()

        choice = input("Enter choice (1-3): ").strip()

        if choice == "1":
            state = input("State filter (leave empty for all states): ").strip().upper() or None
            keywords = input("Keywords (default: law enforcement): ").strip() or "law enforcement"

            scheduler = GrantScheduler(state_filter=state)
            result = scheduler.run_scan(keywords=keywords)

            print(f"\n✅ Scan complete!")
            print(f"Duration: {result.get('duration_seconds', 0):.2f} seconds\n")

        elif choice == "2":
            time_str = input("Daily scan time (HH:MM, default 09:00): ").strip() or "09:00"
            state = input("State filter (leave empty for all states): ").strip().upper() or None

            scheduler = GrantScheduler(state_filter=state)
            scheduler.schedule_daily_scan(time_str=time_str)

        elif choice == "3":
            print("Exiting...")
            return

        else:
            print("Invalid choice")


if __name__ == "__main__":
    main()
