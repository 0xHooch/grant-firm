"""Deduplication utilities for grant opportunities."""
import hashlib
import re
from typing import List, Dict, Any
from difflib import SequenceMatcher


def normalize_title(title: str) -> str:
    """Normalize grant title for comparison."""
    # Remove common variations
    title = title.lower()
    title = re.sub(r'\s+', ' ', title)  # Normalize whitespace
    title = re.sub(r'[^\w\s]', '', title)  # Remove punctuation
    title = re.sub(r'\bfy\s*\d{2,4}\b', '', title)  # Remove fiscal year
    title = re.sub(r'\b20\d{2}\b', '', title)  # Remove year
    title = title.strip()
    return title


def normalize_opp_number(opp_number: str) -> str:
    """Normalize opportunity number for comparison."""
    if not opp_number or opp_number.lower() in ['see website', 'n/a', 'see listing', 'see bja website', 'see cops website']:
        return ""
    return opp_number.upper().strip()


def generate_grant_hash(grant: Dict[str, Any]) -> str:
    """Generate a unique hash for a grant based on key identifiers."""
    # Try opportunity number first (most reliable)
    opp_number = normalize_opp_number(grant.get('opportunity_number', ''))
    if opp_number:
        return hashlib.md5(opp_number.encode()).hexdigest()

    # Fall back to normalized title + agency
    title = normalize_title(grant.get('title', ''))
    agency = grant.get('agency', '').lower().strip()

    # Create hash from combination
    combined = f"{title}:{agency}"
    return hashlib.md5(combined.encode()).hexdigest()


def titles_are_similar(title1: str, title2: str, threshold: float = 0.85) -> bool:
    """Check if two titles are similar using sequence matching."""
    norm1 = normalize_title(title1)
    norm2 = normalize_title(title2)

    # Check for exact match after normalization
    if norm1 == norm2:
        return True

    # Check similarity ratio
    ratio = SequenceMatcher(None, norm1, norm2).ratio()
    return ratio >= threshold


def deduplicate_grants(grants: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Deduplicate grants based on opportunity number and title similarity.

    Returns a list of unique grants with duplicate information preserved in metadata.
    """
    if not grants:
        return []

    unique_grants = {}
    duplicate_info = {}

    for grant in grants:
        grant_hash = generate_grant_hash(grant)

        if grant_hash not in unique_grants:
            # First occurrence - add to unique list
            unique_grants[grant_hash] = grant
            duplicate_info[grant_hash] = {
                'sources': [grant.get('source', 'Unknown')],
                'urls': [grant.get('url', '')]
            }
        else:
            # Duplicate found - merge information
            existing = unique_grants[grant_hash]

            # Add source to list if different
            source = grant.get('source', 'Unknown')
            if source not in duplicate_info[grant_hash]['sources']:
                duplicate_info[grant_hash]['sources'].append(source)

            # Add URL if different
            url = grant.get('url', '')
            if url and url not in duplicate_info[grant_hash]['urls']:
                duplicate_info[grant_hash]['urls'].append(url)

            # Prefer grant with more complete information
            if len(grant.get('description', '')) > len(existing.get('description', '')):
                unique_grants[grant_hash] = grant

            # Keep the earliest deadline if multiple exist
            existing_deadline = existing.get('deadline', '')
            grant_deadline = grant.get('deadline', '')
            if grant_deadline and existing_deadline:
                try:
                    from datetime import datetime
                    # Try to parse and compare dates
                    # Keep existing for now, more complex logic can be added
                    pass
                except:
                    pass

    # Add duplicate metadata to grants
    result = []
    for grant_hash, grant in unique_grants.items():
        grant_copy = grant.copy()
        grant_copy['_metadata'] = {
            'grant_hash': grant_hash,
            'found_on_sources': duplicate_info[grant_hash]['sources'],
            'all_urls': duplicate_info[grant_hash]['urls'],
            'is_duplicate': len(duplicate_info[grant_hash]['sources']) > 1
        }
        result.append(grant_copy)

    return result


def merge_grant_lists(*grant_lists: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Merge multiple lists of grants and deduplicate.

    Args:
        *grant_lists: Variable number of grant lists to merge

    Returns:
        Deduplicated and merged grant list
    """
    all_grants = []
    for grant_list in grant_lists:
        if grant_list:
            all_grants.extend(grant_list)

    return deduplicate_grants(all_grants)
