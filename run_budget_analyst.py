#!/usr/bin/env python3
"""
Test the Budget Analyst agent.

Creates a budget for the Kevin and Avonte Program grant using the
fictional Riverside County Sheriff's Department client profile.
"""
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

# Apply pkg_resources patch for Python 3.12 compatibility
try:
    from src.patch_pkg_resources import setup_pkg_resources
    setup_pkg_resources()
except ImportError:
    pass

from src.crews.budget_crew import BudgetCrew


def main():
    """Test budget analyst with the Kevin and Avonte Program grant."""

    # Grant URL for Kevin and Avonte Program
    grant_url = "https://bja.ojp.gov/funding/opportunities/o-bja-2025-172473"

    # Client profile (fictional Riverside County Sheriff's Department)
    client_profile = {
        "agency_name": "Riverside County Sheriff's Department",
        "agency_type": "Sheriff's Office",
        "sworn_officers": "312",
        "state": "California",
        "county": "Riverside",
        "jurisdiction_type": "County",
        "population_served": "2.47 million",
        "contact_email": "grants@riversidesheriff.org",
        "description": """The Riverside County Sheriff's Department is one of California's
        largest law enforcement agencies, serving a diverse population across 7,300 square
        miles. The department operates specialized units including patrol, investigations,
        aviation, search and rescue, and community outreach programs."""
    }

    # Sample proposal narrative excerpt (would normally come from Proposal Writer)
    proposal_narrative = """
    PROJECT NARRATIVE - DRAFT

    The Riverside County Sheriff's Department seeks funding under the Kevin and Avonte
    Program to establish a comprehensive Missing and Endangered Persons Response Program
    serving our 2.47 million residents across Riverside County.

    PROBLEM STATEMENT:
    Riverside County faces significant challenges with missing persons cases, particularly
    involving children and adults with cognitive disabilities such as Alzheimer's disease
    and autism spectrum disorders. In 2024, our department handled over 800 missing persons
    cases, with approximately 40% involving individuals with cognitive impairments who are
    at high risk of injury or death.

    PROJECT DESIGN:
    This 24-month project will implement a multi-faceted approach:

    1. Training Program: We will train 50 sworn officers and 15 civilian staff in specialized
       missing persons investigation techniques, focusing on rapid response protocols for
       endangered populations.

    2. Technology Implementation: The project will deploy advanced search and rescue
       technology including UAV/drone systems with thermal imaging, tracking devices for
       at-risk populations, and an integrated case management system.

    3. Community Education: We will conduct 30 community education workshops across the
       county to train families, caregivers, and community organizations on prevention
       strategies and rapid reporting procedures.

    4. Regional Coordination: The program will establish formal partnerships with 15
       neighboring law enforcement agencies, creating a coordinated regional response network.

    PROJECT GOALS:
    - Reduce average response time for missing endangered persons by 40%
    - Increase successful location rate from 85% to 95%
    - Train 500+ community members in prevention strategies
    - Establish sustainable regional response protocols

    This project directly addresses the Kevin and Avonte Program's goals of protecting
    vulnerable populations through proactive prevention, rapid response, and community
    partnership.
    """

    print(f"\n{'='*80}")
    print("BUDGET ANALYST TEST")
    print(f"{'='*80}")
    print(f"Grant: Kevin and Avonte Program (BJA)")
    print(f"Client: {client_profile['agency_name']}")
    print(f"{'='*80}\n")

    # Create budget crew and generate budget
    crew = BudgetCrew()

    budget = crew.create_budget(
        grant_url=grant_url,
        client_profile=client_profile,
        proposal_narrative=proposal_narrative,
        save_to_db=True
    )

    print(f"\n{'='*80}")
    print("BUDGET OUTPUT")
    print(f"{'='*80}\n")
    print(budget)
    print(f"\n{'='*80}")
    print("TEST COMPLETE")
    print(f"{'='*80}\n")

    # Save to file for review
    output_file = Path(__file__).parent / "test_budget_output.txt"
    with open(output_file, 'w') as f:
        f.write(budget)

    print(f"📄 Budget saved to: {output_file}")


if __name__ == "__main__":
    main()
