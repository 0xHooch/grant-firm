#!/usr/bin/env python3
"""
Grant Scout Runner - Test the Grant Scout agent
"""
import sys

# Patch pkg_resources before importing anything else
import src.patch_pkg_resources

from src.crews.grant_crew import GrantScoutCrew


def main():
    """Run the Grant Scout agent with test searches."""

    print("""
    ╔═══════════════════════════════════════════════════════════════════════╗
    ║                                                                       ║
    ║           AI GRANT SERVICES FIRM - GRANT SCOUT AGENT                 ║
    ║                                                                       ║
    ║                Law Enforcement Grant Opportunity Finder               ║
    ║                                                                       ║
    ╚═══════════════════════════════════════════════════════════════════════╝
    """)

    # Initialize the crew
    crew = GrantScoutCrew()

    # Display crew information
    print(crew.get_crew_info())
    print("\n" + "="*80 + "\n")

    # Get search parameters from user or use defaults
    if len(sys.argv) > 1:
        keywords = " ".join(sys.argv[1:])
        print(f"🔍 Searching for grants with keywords: {keywords}")
    else:
        print("📋 Available search options:")
        print("   1. General law enforcement grants")
        print("   2. Equipment grants")
        print("   3. Training grants")
        print("   4. Technology grants")
        print("   5. Hiring grants")
        print("   6. Custom search")
        print()

        choice = input("Select an option (1-6) or press Enter for option 1: ").strip()

        search_options = {
            "1": ("law enforcement", None),
            "2": ("equipment", "equipment"),
            "3": ("training", "training"),
            "4": ("technology", "technology"),
            "5": ("hiring", "hiring"),
            "": ("law enforcement", None)
        }

        if choice == "6":
            keywords = input("Enter search keywords: ").strip() or "law enforcement"
            focus_area = input("Enter focus area (optional): ").strip() or None
        else:
            keywords, focus_area = search_options.get(choice, ("law enforcement", None))

        print()

    # Execute the grant search
    try:
        results = crew.search_grants(keywords=keywords, focus_area=focus_area if 'focus_area' in locals() else None)

        print("\n" + "="*80)
        print("GRANT SEARCH RESULTS")
        print("="*80 + "\n")
        print(results)
        print("\n" + "="*80)
        print("✅ Grant search completed successfully!")
        print("="*80 + "\n")

    except Exception as e:
        print(f"\n❌ Error during grant search: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
