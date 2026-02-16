"""Tasks for the Grant Scout agent."""
from crewai import Task
from typing import Optional


def create_grant_search_task(
    agent,
    keywords: str = "law enforcement",
    focus_area: Optional[str] = None
) -> Task:
    """Create a grant search task for the Grant Scout agent.

    Args:
        agent: The Grant Scout agent
        keywords: Search keywords for grant opportunities
        focus_area: Optional focus area (e.g., "equipment", "training", "technology")

    Returns:
        Task: Configured grant search task
    """

    focus_description = f" with a focus on {focus_area}" if focus_area else ""

    task = Task(
        description=f"""
        Search for law enforcement grant opportunities{focus_description}.

        Your task is to:
        1. Search across ALL available grant sources (Grants.gov, BJA, COPS, FEMA, NHTSA, SAMHSA)
        2. Find opportunities matching keywords: "{keywords}"
        3. Compile a comprehensive list of available grants
        4. Include ALL relevant details for each opportunity:
           - Grant title and opportunity number
           - Funding agency and source
           - Total funding available
           - Application deadline
           - Eligibility requirements
           - Program description
           - URL for more information
        5. Prioritize grants with upcoming deadlines
        6. Highlight grants with the largest funding amounts

        Be thorough and search multiple sources to ensure no opportunities are missed.
        """,
        expected_output=f"""
        A comprehensive report of law enforcement grant opportunities including:
        - List of all available grants matching "{keywords}"
        - Complete details for each grant (title, agency, amount, deadline, eligibility)
        - Direct URLs to application pages
        - Recommendations on which grants to prioritize
        - Summary of total funding available across all opportunities
        """,
        agent=agent
    )

    return task
