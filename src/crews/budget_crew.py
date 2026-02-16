"""
Budget Crew
Orchestrates the Budget Analyst to create compliant grant budgets.
"""
import json
import re
from typing import Dict, Any, Optional
from crewai import Crew, Task, Process
from src.agents.budget_analyst import create_budget_analyst
from src.database.supabase_client import SupabaseClient


class BudgetCrew:
    """Manages budget creation for grant proposals."""

    def __init__(self):
        self.budget_analyst = create_budget_analyst()
        self.db = SupabaseClient(use_service_role=True)

    def create_budget(
        self,
        grant_url: str,
        client_profile: Dict[str, Any],
        proposal_narrative: str,
        agency_id: Optional[str] = None,
        proposal_id: Optional[str] = None,
        save_to_db: bool = True
    ) -> str:
        """
        Creates a detailed line-item budget for a grant proposal.

        Args:
            grant_url: URL of the grant solicitation
            client_profile: Dictionary with agency information
            proposal_narrative: The proposal narrative text
            agency_id: Optional agency ID for database saving
            proposal_id: Optional proposal ID for database linking
            save_to_db: Whether to save the budget to the database

        Returns:
            Complete budget document with line items and narrative
        """

        print(f"\n{'='*80}")
        print("BUDGET ANALYST - Creating Grant Budget")
        print(f"{'='*80}")
        print(f"Grant: {grant_url}")
        print(f"Client: {client_profile.get('agency_name', 'Unknown')}")
        print(f"{'='*80}\n")

        # Create the budget analysis task
        budget_task = Task(
            description=f"""Create a complete line-item budget for this grant proposal.

**GRANT URL:** {grant_url}

**CLIENT PROFILE:**
{json.dumps(client_profile, indent=2)}

**PROPOSAL NARRATIVE EXCERPT:**
{proposal_narrative[:2000]}...

**REQUIRED BUDGET STRUCTURE:**

Create a budget with these categories:

1. **PERSONNEL**
   - Position titles, FTE percentages, annual salaries, grant-funded amounts
   - Fringe benefits (rate and amount)
   - Calculate: (Annual Salary × FTE % × Project Period) + Fringe

2. **CONSULTANTS AND CONTRACTORS**
   - Consultant roles, hourly rates, estimated hours
   - Calculate: (Hourly Rate × Hours)

3. **EQUIPMENT**
   - Equipment description, unit cost, quantity
   - Only items ≥$5,000 and >1 year useful life
   - Calculate: (Unit Cost × Quantity)

4. **SUPPLIES**
   - Supply categories, unit costs, quantities
   - Items <$5,000 or consumable
   - Calculate: (Unit Cost × Quantity)

5. **TRAVEL**
   - Trip purposes, destinations, number of travelers, costs
   - Separate: Airfare, Lodging, Per Diem, Ground Transportation
   - Follow GSA rates
   - Calculate: (Cost per Trip × Number of Trips × Travelers)

6. **OTHER DIRECT COSTS**
   - Any other allowable costs (software, printing, conference fees, etc.)

7. **INDIRECT COSTS**
   - If allowed by the solicitation
   - Specify rate and base (usually Total Direct Costs or Modified Total Direct Costs)
   - Calculate: (Base Amount × Indirect Rate %)

**COMPLIANCE REQUIREMENTS:**

Use the read_grant_solicitation tool to extract:
- Allowable and unallowable cost categories
- Budget caps or restrictions
- Match/cost-share requirements
- Indirect cost rate limits
- Specific budget requirements

Use the validate_cost_compliance tool for each major cost item.
Use the reference_cfr_part_200 tool to justify costs.

**CRITICAL PLACEHOLDERS:**

When you don't have actual client data, use these placeholders:
- [CLIENT INPUT NEEDED: Actual salary for Police Officer position]
- [CLIENT INPUT NEEDED: Current fringe benefit rate]
- [CLIENT INPUT NEEDED: Specific equipment quote]

When a cost might be unallowable or requires special justification:
- [COMPLIANCE FLAG: Alcoholic beverages unallowable under 2 CFR 200.423]
- [COMPLIANCE FLAG: First-class airfare requires justification]

**OUTPUT FORMAT:**

Your output must be a complete budget document with:

---
DRAFT - FOR REVIEW
GRANT BUDGET: [Grant Title]
CLIENT: {client_profile.get('agency_name', 'Unknown Agency')}
PREPARED: [Date]
---

## BUDGET SUMMARY

| Category | Amount |
|----------|--------|
| Personnel | $XXX,XXX |
| Consultants | $XX,XXX |
| Equipment | $XX,XXX |
| Supplies | $XX,XXX |
| Travel | $XX,XXX |
| Other | $XX,XXX |
| **Total Direct Costs** | **$XXX,XXX** |
| Indirect Costs (X%) | $XX,XXX |
| **TOTAL PROJECT BUDGET** | **$XXX,XXX** |

---

## DETAILED LINE-ITEM BUDGET

### 1. PERSONNEL

[Detailed line items with calculations]

### 2. CONSULTANTS AND CONTRACTORS

[Detailed line items with calculations]

### 3. EQUIPMENT

[Detailed line items with calculations]

### 4. SUPPLIES

[Detailed line items with calculations]

### 5. TRAVEL

[Detailed line items with calculations]

### 6. OTHER DIRECT COSTS

[Detailed line items with calculations]

### 7. INDIRECT COSTS

[Detailed calculation and justification]

---

## BUDGET NARRATIVE

### Personnel
[Justify each position, explain why needed, reference proposal activities]

### Consultants and Contractors
[Justify each consultant, explain expertise needed]

### Equipment
[Justify each item, explain how it will be used, reference 2 CFR 200.439]

### Supplies
[Justify supply categories, explain necessity]

### Travel
[Justify each trip, explain purpose, confirm GSA compliance]

### Other Direct Costs
[Justify each cost category]

### Indirect Costs
[Explain indirect rate, justify allowability]

---

## COMPLIANCE NOTES

[List any COMPLIANCE FLAGS identified]
[List any CLIENT INPUT NEEDED items]
[Note match requirements if applicable]

---

**Instructions:**
1. Use the read_grant_solicitation tool first to understand budget requirements
2. Build the budget line-by-line with accurate calculations
3. Write detailed justifications for every item
4. Flag compliance issues immediately
5. Mark items needing client data clearly
6. Double-check all math
7. Ensure format is clean and professional

Begin budget creation now.""",
            expected_output="""A complete grant budget document including:
- Budget summary table with all categories and totals
- Detailed line-item budget with calculations shown
- Comprehensive budget narrative justifying every expense
- Compliance flags for any questionable costs
- Client input needed markers for items requiring real data
- References to 2 CFR Part 200 where applicable
- Professional formatting with clear sections""",
            agent=self.budget_analyst
        )

        # Create and run the crew
        crew = Crew(
            agents=[self.budget_analyst],
            tasks=[budget_task],
            process=Process.sequential,
            verbose=True
        )

        # Execute the budget creation
        result = crew.kickoff()

        budget_text = str(result)

        print(f"\n{'='*80}")
        print("BUDGET CREATION COMPLETE")
        print(f"{'='*80}")
        print(f"Budget length: {len(budget_text)} characters")
        print(f"{'='*80}\n")

        # Save to database if requested
        if save_to_db:
            self._save_to_database(
                budget_text,
                grant_url,
                client_profile,
                agency_id,
                proposal_id
            )

        return budget_text

    def _save_to_database(
        self,
        budget_text: str,
        grant_url: str,
        client_profile: Dict[str, Any],
        agency_id: Optional[str] = None,
        proposal_id: Optional[str] = None
    ):
        """Save the budget to Supabase."""
        try:
            print(f"\n💾 Saving budget to database...")

            # Parse compliance flags
            compliance_flags = []
            flag_pattern = r'\[COMPLIANCE FLAG: ([^\]]+)\]'
            for match in re.finditer(flag_pattern, budget_text):
                compliance_flags.append({
                    'issue': match.group(1),
                    'flagged_at': 'budget_creation'
                })

            # Parse client input needed
            client_input_needed = []
            input_pattern = r'\[CLIENT INPUT NEEDED: ([^\]]+)\]'
            for match in re.finditer(input_pattern, budget_text):
                client_input_needed.append({
                    'description': match.group(1),
                    'status': 'pending'
                })

            # Try to parse total budget from summary table
            total_budget = None
            total_pattern = r'\*\*TOTAL PROJECT BUDGET\*\*.*?\$([0-9,]+)'
            total_match = re.search(total_pattern, budget_text)
            if total_match:
                total_budget = float(total_match.group(1).replace(',', ''))

            # Extract grant title
            grant_title = None
            title_pattern = r'GRANT BUDGET: (.+?)(?:\n|$)'
            title_match = re.search(title_pattern, budget_text)
            if title_match:
                grant_title = title_match.group(1).strip()

            # Prepare budget data
            budget_data = {
                'proposal_id': proposal_id,
                'agency_id': agency_id,
                'grant_url': grant_url,
                'budget_narrative': budget_text,
                'compliance_flags': compliance_flags,
                'client_input_needed': client_input_needed,
                'total_budget': total_budget,
                'grant_title': grant_title
            }

            # Save to database
            result = self.db.save_budget(budget_data)

            if result:
                print(f"✅ Budget saved to database")
                print(f"   Budget ID: {result.get('id')}")
                if compliance_flags:
                    print(f"   ⚠️  {len(compliance_flags)} compliance flag(s) recorded")
                if client_input_needed:
                    print(f"   📋 {len(client_input_needed)} item(s) need client input")
            else:
                print(f"⚠️  Budget created but not saved to database")

        except Exception as e:
            print(f"⚠️  Error saving budget to database: {e}")
            print(f"   Budget was created successfully but not persisted")
