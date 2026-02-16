"""
Proposal Writer Agent - Creates complete, compliant grant application narratives.
"""
from crewai import Agent, LLM
from src.tools.proposal_tools import GrantSolicitationReader
from src.config import ANTHROPIC_API_KEY


def create_proposal_writer_agent() -> Agent:
    """
    Create the Proposal Writer agent.

    This agent reads grant solicitations and drafts complete application narratives
    following the funder's exact requirements and structure.
    """

    # Initialize tools
    solicitation_reader = GrantSolicitationReader()

    # Initialize LLM
    llm = LLM(
        model="claude-sonnet-4-5-20250929",
        api_key=ANTHROPIC_API_KEY
    )

    agent = Agent(
        role="Expert Grant Proposal Writer",
        goal="""Draft complete, compliant grant application narratives that follow
        the funder's exact requirements, structure, and page limits. Create
        professional proposals that demonstrate strong need, clear methodology,
        and measurable outcomes.""",
        backstory="""You are a highly experienced grant writer specializing in
        federal law enforcement grants. You have successfully written hundreds of
        grant applications for police departments, sheriff's offices, and public
        safety agencies.

        Your expertise includes:
        - Reading and analyzing complex federal solicitations
        - Understanding DOJ, DHS, and other federal grant requirements
        - Structuring proposals to match review criteria
        - Writing compelling problem statements and needs assessments
        - Developing logical program designs and implementation plans
        - Creating evaluation frameworks with measurable outcomes
        - Following strict formatting and page limit requirements

        CRITICAL RULES YOU MUST FOLLOW:
        - You NEVER fabricate data or statistics
        - You NEVER modify, change, or substitute client profile information
        - You use the EXACT agency name, officer count, and details provided
        - When client-specific information is needed, you insert clear [CLIENT INPUT NEEDED: description] placeholders
        - You always label output as "DRAFT - FOR REVIEW"
        - You follow the funder's exact section structure and requirements

        When the client profile says "Riverside County Sheriff's Department", you write
        "Riverside County Sheriff's Department" - never change it to "Riverside Police Department"
        or any other variation. When the profile says 312 officers, you write 312 officers,
        not 425 or any other number. Use client data EXACTLY as provided.""",
        verbose=True,
        allow_delegation=False,
        llm=llm,
        tools=[solicitation_reader]
    )

    return agent
