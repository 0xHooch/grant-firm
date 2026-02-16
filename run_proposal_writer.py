#!/usr/bin/env python3
"""
Grant Proposal Writer - Test Runner

Creates a complete grant application narrative from a grant opportunity URL.
"""
import sys

# Patch pkg_resources before importing anything else
import src.patch_pkg_resources

from src.crews.proposal_crew import ProposalWriterCrew
from datetime import datetime


def main():
    print("""
    ╔═══════════════════════════════════════════════════════════════════════╗
    ║                                                                       ║
    ║           GRANT PROPOSAL WRITER - TEST                               ║
    ║                                                                       ║
    ║           AI-Powered Grant Application Drafting                      ║
    ║                                                                       ║
    ╚═══════════════════════════════════════════════════════════════════════╝
    """)

    # Test with the currently open BJA grant
    grant_url = "https://bja.ojp.gov/funding/opportunities/o-bja-2025-172473"

    # Fictional mid-size sheriff's department profile
    client_profile = {
        "agency_name": "Riverside County Sheriff's Department",
        "agency_type": "County Sheriff's Department",
        "city": "Riverside",
        "state": "California",
        "population_served": "330,000",
        "sworn_officers": "312",
        "annual_budget": "$120 million",
        "service_area": "85 square miles",
        "special_focus": "Community policing, missing persons, special needs populations"
    }

    print("GRANT OPPORTUNITY:")
    print(f"  URL: {grant_url}")
    print()
    print("CLIENT PROFILE:")
    print(f"  Agency: {client_profile['agency_name']}")
    print(f"  Location: {client_profile['city']}, {client_profile['state']}")
    print(f"  Type: {client_profile['agency_type']}")
    print(f"  Population: {client_profile['population_served']}")
    print(f"  Officers: {client_profile['sworn_officers']}")
    print()
    print("=" * 80)
    print("Starting proposal draft generation...")
    print("=" * 80)
    print()

    start_time = datetime.now()

    # Initialize and run the crew
    crew = ProposalWriterCrew()
    proposal = crew.write_proposal(grant_url, client_profile)

    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()

    print()
    print("=" * 80)
    print("PROPOSAL DRAFT COMPLETED")
    print("=" * 80)
    print()
    print(proposal)
    print()
    print("=" * 80)
    print(f"Draft generated in {duration:.2f} seconds")
    print("=" * 80)

    # Save to file
    output_file = f"proposal_draft_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    with open(output_file, 'w') as f:
        f.write(f"GRANT PROPOSAL DRAFT\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Grant URL: {grant_url}\n")
        f.write(f"Client: {client_profile['agency_name']}\n")
        f.write("=" * 80 + "\n\n")
        f.write(proposal)

    print()
    print(f"✅ Proposal saved to: {output_file}")
    print()


if __name__ == "__main__":
    main()
