"""
Tools for the Proposal Writer agent to fetch and analyze grant solicitations.
"""
import requests
from bs4 import BeautifulSoup
import re
from typing import Dict, Any, Optional
from crewai.tools import BaseTool


class GrantSolicitationReader(BaseTool):
    name: str = "Grant Solicitation Reader"
    description: str = """
    Fetches and analyzes a grant solicitation from a URL to extract:
    - Grant title and program description
    - Eligibility requirements
    - Application sections and page limits
    - Review criteria and scoring
    - Deadline information
    - Required attachments
    Use this to understand what the funder requires before writing a proposal.
    """

    def _run(self, url: str) -> str:
        """
        Fetch and parse grant solicitation from URL.

        Args:
            url: Direct URL to the grant opportunity page

        Returns:
            Structured analysis of the solicitation requirements
        """
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }

            response = requests.get(url, headers=headers, timeout=30, verify=True)

            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')

                # Extract all text content
                text_content = soup.get_text(separator='\n', strip=True)

                # Try to identify key sections
                analysis = self._analyze_solicitation(text_content, soup)

                return analysis
            else:
                return f"Error: Could not fetch solicitation (HTTP {response.status_code})"

        except Exception as e:
            return f"Error fetching solicitation: {str(e)}"

    def _analyze_solicitation(self, text: str, soup: BeautifulSoup) -> str:
        """Analyze solicitation text to extract requirements."""

        lines = text.split('\n')

        # Build structured output
        output = []
        output.append("=" * 80)
        output.append("GRANT SOLICITATION ANALYSIS")
        output.append("=" * 80)
        output.append("")

        # Extract title
        title_elem = soup.find(['h1', 'h2'], class_=re.compile('title|heading'))
        if title_elem:
            output.append(f"GRANT TITLE: {title_elem.get_text(strip=True)}")
            output.append("")

        # Look for key sections in the text
        sections_found = {
            'Program Description': False,
            'Eligibility': False,
            'Application Components': False,
            'Review Criteria': False,
            'Deadline': False,
            'Funding Amount': False
        }

        current_section = None
        section_content = {}

        for i, line in enumerate(lines):
            line_lower = line.lower()

            # Detect section headers
            if 'program description' in line_lower or 'program overview' in line_lower:
                current_section = 'Program Description'
                sections_found['Program Description'] = True
                section_content[current_section] = []
            elif 'eligib' in line_lower and len(line) < 100:
                current_section = 'Eligibility'
                sections_found['Eligibility'] = True
                section_content[current_section] = []
            elif 'application' in line_lower and ('component' in line_lower or 'section' in line_lower or 'requirement' in line_lower):
                current_section = 'Application Components'
                sections_found['Application Components'] = True
                section_content[current_section] = []
            elif 'review criteria' in line_lower or 'selection criteria' in line_lower:
                current_section = 'Review Criteria'
                sections_found['Review Criteria'] = True
                section_content[current_section] = []
            elif 'deadline' in line_lower or 'due date' in line_lower:
                sections_found['Deadline'] = True
                if 'Deadline' not in section_content:
                    section_content['Deadline'] = []
                section_content['Deadline'].append(line)
            elif 'award amount' in line_lower or 'funding' in line_lower:
                if 'Funding Amount' not in section_content:
                    section_content['Funding Amount'] = []
                section_content['Funding Amount'].append(line)
                sections_found['Funding Amount'] = True

            # Collect content for current section
            if current_section and line.strip() and len(line) > 20:
                section_content[current_section].append(line)

                # Limit section content to reasonable size
                if len(section_content[current_section]) > 50:
                    current_section = None

        # Output found sections
        output.append("SECTIONS IDENTIFIED:")
        for section, found in sections_found.items():
            status = "✓" if found else "✗"
            output.append(f"  {status} {section}")
        output.append("")

        # Output section content (limited)
        for section, content in section_content.items():
            output.append("-" * 80)
            output.append(f"{section.upper()}:")
            output.append("-" * 80)

            # Limit to first 20 lines per section
            for line in content[:20]:
                if line.strip():
                    output.append(line)

            if len(content) > 20:
                output.append(f"... ({len(content) - 20} more lines)")

            output.append("")

        # Look for page limits
        output.append("-" * 80)
        output.append("PAGE LIMITS & FORMATTING:")
        output.append("-" * 80)

        page_limit_patterns = [
            r'(\d+)\s*page\s*(limit|maximum)',
            r'not\s*(?:to\s*)?exceed\s*(\d+)\s*page',
            r'maximum\s*of\s*(\d+)\s*page'
        ]

        for line in lines:
            for pattern in page_limit_patterns:
                if re.search(pattern, line.lower()):
                    output.append(line)
                    break

        output.append("")

        # Full text dump for agent to analyze (limited to reasonable size)
        output.append("-" * 80)
        output.append("FULL SOLICITATION TEXT (for detailed analysis):")
        output.append("-" * 80)

        # Limit total text to avoid overwhelming context
        full_text_lines = [line for line in lines if line.strip() and len(line) > 10]
        output.extend(full_text_lines[:200])  # First 200 meaningful lines

        if len(full_text_lines) > 200:
            output.append("")
            output.append(f"... ({len(full_text_lines) - 200} more lines - available on source page)")

        output.append("")
        output.append("=" * 80)
        output.append("END OF SOLICITATION ANALYSIS")
        output.append("=" * 80)

        return '\n'.join(output)
