"""State filtering utilities for grant opportunities."""
from typing import List, Dict, Any, Optional
import re


class StateFilter:
    """Filter grants by state relevance."""

    # State codes and names
    STATES = {
        "AL": "Alabama", "AK": "Alaska", "AZ": "Arizona", "AR": "Arkansas",
        "CA": "California", "CO": "Colorado", "CT": "Connecticut", "DE": "Delaware",
        "FL": "Florida", "GA": "Georgia", "HI": "Hawaii", "ID": "Idaho",
        "IL": "Illinois", "IN": "Indiana", "IA": "Iowa", "KS": "Kansas",
        "KY": "Kentucky", "LA": "Louisiana", "ME": "Maine", "MD": "Maryland",
        "MA": "Massachusetts", "MI": "Michigan", "MN": "Minnesota", "MS": "Mississippi",
        "MO": "Missouri", "MT": "Montana", "NE": "Nebraska", "NV": "Nevada",
        "NH": "New Hampshire", "NJ": "New Jersey", "NM": "New Mexico", "NY": "New York",
        "NC": "North Carolina", "ND": "North Dakota", "OH": "Ohio", "OK": "Oklahoma",
        "OR": "Oregon", "PA": "Pennsylvania", "RI": "Rhode Island", "SC": "South Carolina",
        "SD": "South Dakota", "TN": "Tennessee", "TX": "Texas", "UT": "Utah",
        "VT": "Vermont", "VA": "Virginia", "WA": "Washington", "WV": "West Virginia",
        "WI": "Wisconsin", "WY": "Wyoming", "DC": "District of Columbia",
        "PR": "Puerto Rico", "VI": "Virgin Islands", "GU": "Guam",
        "AS": "American Samoa", "MP": "Northern Mariana Islands"
    }

    def __init__(self, state_code: Optional[str] = None):
        """
        Initialize state filter.

        Args:
            state_code: Two-letter state code (e.g., 'CA', 'NY') or None for all states
        """
        self.state_code = state_code.upper() if state_code else None
        self.state_name = self.STATES.get(self.state_code) if self.state_code else None

    def is_relevant_to_state(self, grant: Dict[str, Any]) -> bool:
        """
        Check if a grant is relevant to the specified state.

        Args:
            grant: Grant opportunity dictionary

        Returns:
            True if grant is relevant to state (or no state filter set)
        """
        if not self.state_code:
            # No state filter - all grants are relevant
            return True

        # Check title, description, and eligibility for state mentions
        text_fields = [
            grant.get('title', ''),
            grant.get('description', ''),
            grant.get('eligibility', ''),
        ]

        combined_text = ' '.join(text_fields).lower()

        # State-specific grant indicators
        state_indicators = [
            self.state_code.lower(),
            self.state_name.lower() if self.state_name else '',
            f"state of {self.state_name.lower()}" if self.state_name else '',
        ]

        # Check if state is mentioned
        for indicator in state_indicators:
            if indicator and indicator in combined_text:
                return True

        # If grant has broad eligibility (all states, local, tribal), include it
        broad_eligibility = [
            'all states',
            'state and local',
            'state, local',
            'local law enforcement',
            'tribal',
            'state agencies',
            'local agencies',
        ]

        for phrase in broad_eligibility:
            if phrase in combined_text:
                return True

        # Federal grants without specific state restrictions are generally available
        if grant.get('source', '').lower() in ['grants.gov', 'grants.gov (active']:
            return True

        return False

    def filter_grants(self, grants: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Filter grants by state relevance.

        Args:
            grants: List of grant opportunities

        Returns:
            Filtered list of grants relevant to the state
        """
        if not self.state_code:
            return grants

        return [g for g in grants if self.is_relevant_to_state(g)]

    def add_state_metadata(self, grants: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Add state relevance metadata to grants.

        Args:
            grants: List of grant opportunities

        Returns:
            Grants with added state metadata
        """
        result = []
        for grant in grants:
            grant_copy = grant.copy()
            grant_copy['_state_filter'] = {
                'filtered_for_state': self.state_code,
                'state_name': self.state_name,
                'is_state_specific': self._is_state_specific(grant),
                'is_nationwide': self._is_nationwide(grant)
            }
            result.append(grant_copy)
        return result

    def _is_state_specific(self, grant: Dict[str, Any]) -> bool:
        """Check if grant is specific to any single state."""
        text = ' '.join([
            grant.get('title', ''),
            grant.get('description', ''),
        ]).lower()

        # Look for state-specific indicators
        for code, name in self.STATES.items():
            if f" {name.lower()} " in text or f"{code.lower()}-" in text:
                return True

        return False

    def _is_nationwide(self, grant: Dict[str, Any]) -> bool:
        """Check if grant is available nationwide."""
        text = ' '.join([
            grant.get('eligibility', ''),
            grant.get('description', ''),
        ]).lower()

        nationwide_indicators = [
            'all states',
            'nationwide',
            'state and local',
            'state, local, and tribal',
            'any state',
        ]

        return any(indicator in text for indicator in nationwide_indicators)

    @classmethod
    def get_state_name(cls, state_code: str) -> Optional[str]:
        """Get full state name from code."""
        return cls.STATES.get(state_code.upper())

    @classmethod
    def get_all_states(cls) -> Dict[str, str]:
        """Get all state codes and names."""
        return cls.STATES.copy()
