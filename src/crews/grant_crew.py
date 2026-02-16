"""Grant Scout Crew - Coordinates grant discovery operations."""
from crewai import Crew, Process
from typing import Optional
from ..agents.grant_scout import create_grant_scout_agent
from ..tasks.grant_tasks import create_grant_search_task


class GrantScoutCrew:
    """Crew for managing grant discovery operations."""

    def __init__(self):
        """Initialize the Grant Scout Crew."""
        self.grant_scout = create_grant_scout_agent()

    def search_grants(
        self,
        keywords: str = "law enforcement",
        focus_area: Optional[str] = None
    ) -> str:
        """Execute a grant search operation.

        Args:
            keywords: Search keywords for grant opportunities
            focus_area: Optional focus area for the search

        Returns:
            str: Grant search results
        """

        # Create the search task
        search_task = create_grant_search_task(
            agent=self.grant_scout,
            keywords=keywords,
            focus_area=focus_area
        )

        # Create and configure the crew
        crew = Crew(
            agents=[self.grant_scout],
            tasks=[search_task],
            process=Process.sequential,
            verbose=True
        )

        # Execute the crew
        print(f"\n🔍 Starting grant search for: {keywords}")
        if focus_area:
            print(f"📌 Focus area: {focus_area}")
        print("\n" + "="*80 + "\n")

        result = crew.kickoff()

        return str(result)

    def get_crew_info(self) -> str:
        """Return information about the crew."""
        return """
        Grant Scout Crew
        ================

        Active Agents:
        - Grant Scout: Specialized in finding law enforcement grant opportunities

        Capabilities:
        - Multi-source grant search (6 federal agencies)
        - Keyword-based opportunity discovery
        - Deadline tracking and prioritization
        - Eligibility analysis
        - Comprehensive grant reporting

        Supported Search Keywords:
        - "law enforcement" (general opportunities)
        - "equipment" (vehicles, firearms, protective gear)
        - "training" (officer development, specialized skills)
        - "technology" (body cameras, software, communications)
        - "community policing" (community programs, outreach)
        - "hiring" (personnel expansion, retention)
        - "mental health" (officer wellness, crisis intervention)
        - "traffic safety" (DUI enforcement, speed enforcement)
        - "homeland security" (terrorism prevention, emergency response)
        """
