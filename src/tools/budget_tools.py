"""
Budget analysis tools for the Budget Analyst agent.
Reads grant solicitations and builds compliant budgets.
"""
import re
import requests
from bs4 import BeautifulSoup
from typing import Dict, Any, List, Optional
from crewai.tools import tool


@tool("Read Grant Solicitation")
def read_grant_solicitation(grant_url: str) -> str:
    """
    Fetches and parses a grant solicitation page to extract budget requirements.

    Args:
        grant_url: The URL of the grant solicitation

    Returns:
        Text content of the grant solicitation with focus on budget sections
    """
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        }

        response = requests.get(grant_url, headers=headers, timeout=30, verify=False)
        response.raise_for_status()

        soup = BeautifulSoup(response.content, 'html.parser')

        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()

        # Get text
        text = soup.get_text()

        # Clean up whitespace
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = '\n'.join(chunk for chunk in chunks if chunk)

        # Try to extract budget-specific sections
        budget_keywords = [
            'budget', 'cost', 'allowable', 'unallowable', 'match', 'indirect',
            'personnel', 'equipment', 'travel', 'supplies', 'fringe', 'salary',
            'financial', 'expenditure', 'expense', 'funding'
        ]

        # Find paragraphs containing budget keywords
        budget_sections = []
        paragraphs = text.split('\n\n')

        for para in paragraphs:
            if any(keyword in para.lower() for keyword in budget_keywords):
                budget_sections.append(para)

        if budget_sections:
            result = "=== BUDGET-RELATED SECTIONS ===\n\n"
            result += "\n\n".join(budget_sections[:50])  # Limit to first 50 relevant sections
            result += "\n\n=== FULL DOCUMENT ===\n\n"
            result += text[:20000]  # Add full doc (limited to 20k chars)
        else:
            result = text[:25000]  # Just return full doc if no budget sections found

        return result

    except Exception as e:
        return f"Error reading grant solicitation: {str(e)}"


@tool("Calculate Budget Totals")
def calculate_budget_totals(budget_data: Dict[str, Any]) -> Dict[str, float]:
    """
    Calculates total direct costs, indirect costs, and overall budget.

    Args:
        budget_data: Dictionary containing budget line items

    Returns:
        Dictionary with calculated totals
    """
    try:
        total_direct = 0.0

        # Sum all direct cost categories
        categories = ['personnel', 'consultants', 'equipment', 'supplies', 'travel', 'other_costs']

        for category in categories:
            if category in budget_data and isinstance(budget_data[category], dict):
                items = budget_data[category].get('items', [])
                for item in items:
                    if 'amount' in item:
                        total_direct += float(item['amount'])

        # Calculate indirect costs if rate is provided
        indirect_rate = budget_data.get('indirect_rate', 0.0)
        total_indirect = total_direct * (float(indirect_rate) / 100.0)

        total_budget = total_direct + total_indirect

        return {
            'total_direct_costs': round(total_direct, 2),
            'total_indirect_costs': round(total_indirect, 2),
            'total_budget': round(total_budget, 2)
        }

    except Exception as e:
        return {
            'error': str(e),
            'total_direct_costs': 0.0,
            'total_indirect_costs': 0.0,
            'total_budget': 0.0
        }


@tool("Validate Cost Compliance")
def validate_cost_compliance(cost_description: str, category: str) -> Dict[str, Any]:
    """
    Validates whether a cost is allowable under 2 CFR Part 200 and common grant rules.

    Args:
        cost_description: Description of the cost item
        category: Budget category (personnel, equipment, travel, etc.)

    Returns:
        Dictionary with compliance status and flags
    """
    # Common unallowable costs under 2 CFR Part 200
    unallowable_keywords = {
        'alcohol': 'Alcoholic beverages are unallowable under 2 CFR 200.423',
        'entertainment': 'Entertainment costs are unallowable under 2 CFR 200.438',
        'lobbying': 'Lobbying costs are unallowable under 2 CFR 200.450',
        'fundraising': 'Fundraising costs are unallowable under 2 CFR 200.442',
        'bad debt': 'Bad debts are unallowable under 2 CFR 200.426',
        'contingency': 'Contingency provisions are unallowable under 2 CFR 200.433',
        'fines': 'Fines and penalties are unallowable under 2 CFR 200.441',
        'goodwill': 'Goodwill is unallowable under 2 CFR 200.445',
        'interest': 'Interest costs may be unallowable - see 2 CFR 200.449',
    }

    # Questionable costs that need justification
    questionable_keywords = {
        'bonus': 'Bonuses require strong justification and advance approval',
        'first class': 'First-class travel requires justification',
        'food': 'Meal costs may require specific justification',
        'gift': 'Gift costs require justification',
        'promotional': 'Promotional items may be questioned',
    }

    cost_lower = cost_description.lower()
    flags = []

    # Check for unallowable costs
    for keyword, reason in unallowable_keywords.items():
        if keyword in cost_lower:
            flags.append({
                'severity': 'critical',
                'issue': f'Potentially unallowable: {keyword}',
                'reason': reason,
                'category': category
            })

    # Check for questionable costs
    for keyword, reason in questionable_keywords.items():
        if keyword in cost_lower:
            flags.append({
                'severity': 'warning',
                'issue': f'Requires justification: {keyword}',
                'reason': reason,
                'category': category
            })

    return {
        'compliant': len([f for f in flags if f['severity'] == 'critical']) == 0,
        'flags': flags,
        'reviewed': True
    }


@tool("Reference 2 CFR Part 200")
def reference_cfr_part_200(cost_type: str) -> str:
    """
    Returns relevant sections of 2 CFR Part 200 for common cost types.

    Args:
        cost_type: Type of cost (personnel, travel, equipment, etc.)

    Returns:
        Relevant CFR references and guidance
    """
    references = {
        'personnel': """
2 CFR 200.430 - Compensation - Personal Services
- Charges must be reasonable and conform to established policies
- Must reflect actual work performed
- Time and effort reporting required
- Fringe benefits must be reasonable and allowable
        """,
        'travel': """
2 CFR 200.474 - Travel Costs
- Costs must be reasonable and necessary
- Follow federal travel regulations or written institutional policy
- Airfare limited to coach/economy class unless specific justification
- Lodging and per diem must follow GSA rates or institutional policy
        """,
        'equipment': """
2 CFR 200.439 - Equipment and Other Capital Expenditures
- Equipment = tangible personal property with useful life >1 year and acquisition cost ≥$5,000
- Must be necessary for the project
- Approval may be required for certain equipment purchases
        """,
        'supplies': """
2 CFR 200.94 - Supplies
- All tangible personal property other than equipment
- Computing devices under $5,000 are supplies
- Must be necessary and reasonable for the project
        """,
        'consultants': """
2 CFR 200.459 - Professional Service Costs
- Consultant services must be reasonable and necessary
- Must document competitive selection process
- Rates must be consistent with market rates
- No consultant may duplicate work of regular employees
        """,
        'indirect': """
2 CFR 200.414 - Indirect (F&A) Costs
- Costs incurred for common/joint objectives
- Must have negotiated indirect cost rate agreement (NICRA) or use de minimis rate of 10%
- Some programs may limit or disallow indirect costs
        """,
        'general': """
2 CFR Part 200 Subpart E - Cost Principles (200.402-200.475)
- Costs must be allowable, allocable, reasonable, and consistently treated
- Must be necessary and reasonable for project performance
- Must be adequately documented
- Must conform to any limitations in the grant agreement
        """
    }

    cost_type_lower = cost_type.lower()

    for key, reference in references.items():
        if key in cost_type_lower:
            return reference

    return references['general']
