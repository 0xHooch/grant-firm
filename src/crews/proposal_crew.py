"""
Proposal Writer Crew - Orchestrates grant proposal writing workflow.
"""
from crewai import Crew, Task, Process
from src.agents.proposal_writer import create_proposal_writer_agent
from src.database.supabase_client import get_db_client
import re


class ProposalWriterCrew:
    """Manages the grant proposal writing workflow."""

    def __init__(self):
        """Initialize the proposal writing crew."""
        self.agent = create_proposal_writer_agent()

    def write_proposal(self, grant_url: str, client_profile: dict, agency_id: str = None, save_to_db: bool = True) -> str:
        """
        Write a complete grant proposal draft.

        Args:
            grant_url: URL to the grant solicitation
            client_profile: Dictionary with client agency information
            agency_id: Optional agency ID for database storage
            save_to_db: Whether to save to database (default True)

        Returns:
            Complete proposal draft as formatted text
        """

        # Format client profile
        client_info = self._format_client_profile(client_profile)

        # Create the proposal writing task
        task = Task(
            description=f"""
            Write a complete grant application narrative for the following opportunity:

            GRANT SOLICITATION URL: {grant_url}

            CLIENT AGENCY PROFILE:
            {client_info}

            YOUR TASK:
            1. Use the Grant Solicitation Reader tool to fetch and analyze the solicitation
            2. Identify all required application sections, page limits, and review criteria
            3. Draft a complete narrative following the funder's exact structure
            4. For each section:
               - Address all requirements from the solicitation
               - Align content with review criteria
               - Use professional grant writing style
               - Insert [CLIENT INPUT NEEDED: description] for client-specific data
            5. Stay within page limits
            6. Label the output as "DRAFT - FOR REVIEW"

            CRITICAL REQUIREMENTS:
            - NEVER fabricate statistics, crime data, or program outcomes
            - NEVER invent budget numbers or staff counts
            - NEVER modify or change client profile information - use EXACTLY as provided
            - Use the EXACT agency name from the profile (do not change or substitute)
            - Use the EXACT officer count from the profile (do not change numbers)
            - ALWAYS use placeholders for client-specific information not in the profile
            - ALWAYS follow the funder's exact section structure
            - ALWAYS label as DRAFT

            Output the complete proposal with clear section headers.
            """,
            expected_output="""A complete grant proposal draft with:
            - All required sections clearly labeled
            - Professional narrative addressing all solicitation requirements
            - [CLIENT INPUT NEEDED] placeholders for client-specific data
            - Compliance with page limits and formatting requirements
            - "DRAFT - FOR REVIEW" label""",
            agent=self.agent
        )

        # Create and run the crew
        crew = Crew(
            agents=[self.agent],
            tasks=[task],
            process=Process.sequential,
            verbose=True
        )

        result = crew.kickoff()

        # Get the result as string
        proposal_text = result.raw if hasattr(result, 'raw') else str(result)

        # Save to database if requested
        if save_to_db:
            self._save_to_database(proposal_text, grant_url, client_profile, agency_id)

        return proposal_text

    def _format_client_profile(self, profile: dict) -> str:
        """Format client profile for the agent."""
        lines = []

        lines.append(f"Agency Name: {profile.get('agency_name', 'Not specified')}")
        lines.append(f"Agency Type: {profile.get('agency_type', 'Not specified')}")
        lines.append(f"Location: {profile.get('city', 'Not specified')}, {profile.get('state', 'Not specified')}")

        if profile.get('population_served'):
            lines.append(f"Population Served: {profile.get('population_served')}")

        if profile.get('sworn_officers'):
            lines.append(f"Sworn Officers: {profile.get('sworn_officers')}")

        if profile.get('annual_budget'):
            lines.append(f"Annual Budget: {profile.get('annual_budget')}")

        if profile.get('service_area'):
            lines.append(f"Service Area: {profile.get('service_area')}")

        if profile.get('special_focus'):
            lines.append(f"Special Focus Areas: {profile.get('special_focus')}")

        return '\n'.join(lines)

    def _save_to_database(self, proposal_text: str, grant_url: str, client_profile: dict, agency_id: str = None):
        """Save proposal to Supabase database."""
        try:
            db = get_db_client(use_service_role=True)

            # Extract grant title from proposal if present
            grant_title = "Unknown Grant"
            title_match = re.search(r'Grant Title:?\s*(.+?)(?:\n|$)', proposal_text, re.IGNORECASE)
            if not title_match:
                title_match = re.search(r'#\s*(.+?)(?:\n|##)', proposal_text)
            if title_match:
                grant_title = title_match.group(1).strip()

            # Try to find matching grant in database
            grant_id = None
            grants = db.get_grants(limit=100)
            for grant in grants:
                if grant.get('url') == grant_url:
                    grant_id = grant.get('id')
                    break

            # Prepare proposal data
            proposal_data = {
                "agency_id": agency_id,
                "grant_id": grant_id,
                "status": "draft",
                "content": proposal_text,
                "grant_url": grant_url,
                "grant_title": grant_title
            }

            # Save to database
            result = db.save_proposal(proposal_data)

            if result:
                print(f"\n💾 Proposal saved to database")
                print(f"   Proposal ID: {result.get('id')}")
                print(f"   Status: {result.get('status')}")
            else:
                print(f"\n⚠ Warning: Could not save proposal to database")

        except Exception as e:
            print(f"\n⚠ Error saving proposal to database: {e}")
