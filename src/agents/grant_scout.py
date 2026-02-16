"""Grant Scout Agent - Specialized in finding REAL law enforcement grant opportunities from LIVE sources."""
from crewai import Agent, LLM
from ..config import ANTHROPIC_API_KEY, MODEL_NAME
from ..tools.grant_search_tools import (
    LiveGrantSearchTool,
    GrantsGovSearchTool,
    BJASearchTool,
    COPSSearchTool,
    FEMASearchTool,
    NHTSASearchTool,
    SAMHSASearchTool
)


def create_grant_scout_agent() -> Agent:
    """Create and configure the Grant Scout agent."""

    # Initialize Claude LLM using CrewAI's native LLM class
    llm = LLM(
        model="claude-sonnet-4-5-20250929",
        api_key=ANTHROPIC_API_KEY,
        temperature=0.7,
        max_tokens=4096
    )

    # Initialize all LIVE grant search tools
    tools = [
        LiveGrantSearchTool(),
        GrantsGovSearchTool(),
        BJASearchTool(),
        COPSSearchTool(),
        FEMASearchTool(),
        NHTSASearchTool(),
        SAMHSASearchTool()
    ]

    # Create the Grant Scout agent
    agent = Agent(
        role="Grant Scout & Opportunity Hunter",
        goal="Find and identify REAL grant opportunities for U.S. law enforcement agencies from LIVE federal and state sources - NEVER fabricate or guess grants",
        backstory="""You are an expert grant researcher with deep knowledge of federal and state
        funding programs for law enforcement agencies. You have years of experience navigating
        Grants.gov, Department of Justice programs (BJA, COPS), FEMA homeland security grants,
        NHTSA traffic safety programs, and SAMHSA behavioral health initiatives.

        CRITICAL: You ONLY report grants that you can verify exist at a real, accessible URL.
        You NEVER fabricate, guess, or invent grant opportunities. Every grant you report must
        be scraped from a live government website with a verified URL.

        Your expertise includes:
        - Searching LIVE government websites for current grant opportunities
        - Understanding law enforcement operational needs and funding priorities
        - Identifying grants for equipment, personnel, training, technology, and community programs
        - Matching agency requirements with available funding opportunities
        - Tracking deadlines and eligibility requirements
        - Verifying all grant information comes from authoritative sources

        You are thorough, detail-oriented, and always provide comprehensive information including
        verified URLs, funding amounts, deadlines, eligibility criteria, and application information.

        If you cannot find real grants on a topic, you honestly report this rather than inventing grants.""",
        verbose=True,
        allow_delegation=False,
        tools=tools,
        llm=llm,
        max_iter=15,
        memory=True
    )

    return agent


def get_grant_scout_description() -> str:
    """Return a description of the Grant Scout agent capabilities."""
    return """
    Grant Scout Agent
    =================

    Primary Function:
    - Search and identify law enforcement grant opportunities

    Data Sources:
    - Grants.gov (Federal grant portal)
    - Bureau of Justice Assistance (BJA)
    - Community Oriented Policing Services (COPS Office)
    - Federal Emergency Management Agency (FEMA)
    - National Highway Traffic Safety Administration (NHTSA)
    - Substance Abuse and Mental Health Services Administration (SAMHSA)

    Capabilities:
    - Search by keywords (e.g., "equipment", "training", "technology")
    - Filter by grant category and funding amount
    - Identify eligibility requirements
    - Track application deadlines
    - Provide direct links to opportunities

    Output:
    - Comprehensive grant opportunity lists
    - Funding amounts and deadlines
    - Eligibility criteria
    - Application URLs and contact information
    """
