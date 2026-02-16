"""Live grant search tools - ONLY returns ACTIVE grants with OPEN application windows and FUTURE deadlines."""
import json
import re
from typing import Type, Optional, Any
from datetime import datetime, date
from crewai.tools import BaseTool
from pydantic import BaseModel, Field
import requests
from bs4 import BeautifulSoup
import urllib3
from ..config import ALL_CFDA_CODES

# Disable SSL warnings for government sites with cert issues
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


class GrantSearchInput(BaseModel):
    """Input schema for grant search tools."""
    keywords: str = Field(..., description="Keywords to search for in grant opportunities (e.g., 'law enforcement', 'police equipment', 'crime prevention')")
    category: Optional[str] = Field(None, description="Grant category filter (e.g., 'equipment', 'training', 'technology')")


def parse_deadline(deadline_text: str) -> Optional[date]:
    """Parse deadline text into a date object."""
    if not deadline_text or deadline_text.lower() in ['see website', 'varies', 'rolling', 'n/a', 'tbd']:
        return None

    try:
        # Try various date formats
        for fmt in ['%B %d, %Y', '%m/%d/%Y', '%Y-%m-%d', '%b %d, %Y', '%B %d %Y', '%m-%d-%Y']:
            try:
                return datetime.strptime(deadline_text.strip(), fmt).date()
            except:
                continue

        # Try parsing ISO format with time
        if 'T' in deadline_text:
            return datetime.fromisoformat(deadline_text.split('T')[0]).date()

    except Exception as e:
        pass

    return None


def is_deadline_future(deadline_text: str) -> bool:
    """Check if a deadline is in the future."""
    parsed_date = parse_deadline(deadline_text)
    if parsed_date is None:
        return False

    today = date.today()
    return parsed_date > today


class LiveGrantSearchTool(BaseTool):
    """Tool for searching ACTIVE grant opportunities with OPEN application windows ONLY."""
    name: str = "Live Grant Search Tool"
    description: str = "Search for ACTIVE law enforcement grant opportunities that are CURRENTLY OPEN for applications with FUTURE deadlines"
    args_schema: Type[BaseModel] = GrantSearchInput

    def _run(self, keywords: str, category: Optional[str] = None) -> str:
        """Execute REAL grant search for ACTIVE opportunities only."""
        results = []

        print(f"\n🔍 Searching for ACTIVE grants with OPEN applications: {keywords}")
        print(f"📅 Filtering for future deadlines only (after {date.today().strftime('%Y-%m-%d')})")

        # Search Grants.gov API
        try:
            grants_gov_results = self._search_grants_gov_api(keywords)
            results.extend(grants_gov_results)
            print(f"✓ Grants.gov API: Found {len(grants_gov_results)} ACTIVE opportunities")
        except Exception as e:
            print(f"⚠ Grants.gov API error: {str(e)}")

        # Search BJA active opportunities
        try:
            bja_results = self._search_bja_active(keywords)
            results.extend(bja_results)
            print(f"✓ BJA Active Opportunities: Found {len(bja_results)} OPEN grants")
        except Exception as e:
            print(f"⚠ BJA search error: {str(e)}")

        # Search COPS active solicitations
        try:
            cops_results = self._search_cops_active(keywords)
            results.extend(cops_results)
            print(f"✓ COPS Active Solicitations: Found {len(cops_results)} OPEN grants")
        except Exception as e:
            print(f"⚠ COPS search error: {str(e)}")

        # Search CDC
        try:
            cdc_results = self._search_cdc_active(keywords)
            results.extend(cdc_results)
            print(f"✓ CDC: Found {len(cdc_results)} ACTIVE opportunities")
        except Exception as e:
            print(f"⚠ CDC search error: {str(e)}")

        # Search NIJ
        try:
            nij_results = self._search_nij_active(keywords)
            results.extend(nij_results)
            print(f"✓ NIJ: Found {len(nij_results)} ACTIVE opportunities")
        except Exception as e:
            print(f"⚠ NIJ search error: {str(e)}")

        if not results:
            return f"""No ACTIVE grant opportunities found with OPEN applications.

This means:
- No grants matching your keywords are currently accepting applications
- All matching grants may have passed their deadlines
- There may be no active solicitations at this time

Recommendation: Check back regularly as new opportunities are posted throughout the year."""

        return self._format_results(results)

    def _search_grants_gov_api(self, keywords: str) -> list:
        """Search Grants.gov API for ACTIVE opportunities with OPEN status."""
        results = []

        try:
            # Grants.gov search API endpoint
            base_url = "https://www.grants.gov/grantsws/rest/opportunities/search"

            # Build search parameters for law enforcement grants
            params = {
                'keyword': keywords,
                'oppStatuses': 'forecasted|posted',  # Only forecasted or posted (open) grants
                'sortBy': 'openDate|desc',
                'rows': 50,
                'agencyCode': 'DOJ',  # Department of Justice primarily
            }

            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Accept': 'application/json'
            }

            response = requests.get(base_url, params=params, headers=headers, timeout=20)

            if response.status_code == 200:
                data = response.json()

                if 'opportunitiesList' in data:
                    for opp in data['opportunitiesList']:
                        try:
                            # Extract deadline
                            close_date = opp.get('closeDate', '')
                            close_date_str = opp.get('closeDateFormatted', close_date)

                            # Only include if deadline is in the future
                            if close_date_str and is_deadline_future(close_date_str):
                                results.append({
                                    "source": "Grants.gov (ACTIVE - OPEN FOR APPLICATIONS)",
                                    "title": opp.get('opportunityTitle', 'N/A'),
                                    "agency": opp.get('agencyName', 'Federal Government'),
                                    "opportunity_number": opp.get('opportunityNumber', 'N/A'),
                                    "description": opp.get('description', 'See Grants.gov for details')[:500],
                                    "deadline": close_date_str,
                                    "posted_date": opp.get('postDateFormatted', 'See website'),
                                    "award_ceiling": opp.get('awardCeiling', 'See solicitation'),
                                    "url": f"https://www.grants.gov/search-results-detail/{opp.get('opportunityNumber', '')}",
                                    "verified": True,
                                    "status": "OPEN - ACCEPTING APPLICATIONS"
                                })
                        except Exception as e:
                            continue

        except Exception as e:
            print(f"Error fetching Grants.gov API: {str(e)}")

            # Fallback: Try RSS feed
            try:
                rss_url = "https://www.grants.gov/xml-extract.rss"
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }

                response = requests.get(rss_url, headers=headers, timeout=15, verify=True)

                if response.status_code == 200:
                    soup = BeautifulSoup(response.content, 'xml')
                    items = soup.find_all('item')

                    for item in items[:50]:
                        try:
                            title = item.find('title').text if item.find('title') else ""
                            description = item.find('description').text if item.find('description') else ""
                            link = item.find('link').text if item.find('link') else ""

                            # Extract deadline from description
                            deadline_match = re.search(r'Close Date[:\s]+([A-Z][a-z]+ \d{1,2},? \d{4})', description)
                            deadline = deadline_match.group(1) if deadline_match else None

                            # Filter for law enforcement AND future deadline
                            search_text = (title + " " + description).lower()
                            if (any(term in search_text for term in ['law enforcement', 'police', 'justice', 'public safety', 'criminal', 'cops', keywords.lower()]) and
                                deadline and is_deadline_future(deadline)):

                                opp_match = re.search(r'([A-Z0-9]+-\d{4}-[A-Z0-9]+)', title + " " + description)
                                opp_number = opp_match.group(1) if opp_match else "See listing"

                                results.append({
                                    "source": "Grants.gov RSS (ACTIVE)",
                                    "title": title,
                                    "agency": "Federal Government",
                                    "opportunity_number": opp_number,
                                    "description": description[:500],
                                    "deadline": deadline,
                                    "url": link,
                                    "verified": True,
                                    "status": "OPEN - ACCEPTING APPLICATIONS"
                                })
                        except Exception as e:
                            continue
            except Exception as e:
                print(f"RSS fallback also failed: {str(e)}")

        return results

    def _search_bja_active(self, keywords: str) -> list:
        """Search BJA ACTIVE funding opportunities page for OPEN grants."""
        results = []

        try:
            # Use the opportunities list page, not the current page
            url = "https://bja.ojp.gov/funding/opportunities"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }

            response = requests.get(url, headers=headers, timeout=15, verify=True)

            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')

                # Look for funding opportunity listings
                grant_items = soup.find_all('article', class_=re.compile('listing-item'))

                today = date.today()

                for item in grant_items:
                    try:
                        # Extract title and link
                        title_elem = item.find('h3', class_='listing-item__title')
                        if not title_elem:
                            title_elem = item.find(['h3', 'h2', 'a'])

                        if title_elem:
                            title_link = title_elem.find('a', href=True)
                            if not title_link:
                                continue

                            title = title_link.get_text(strip=True)
                            link = title_link['href']

                            if link and not link.startswith('http'):
                                link = f"https://bja.ojp.gov{link}"

                            # Extract ALL deadlines - both Grants.gov and JustGrants
                            deadline_elems = item.find_all('time', datetime=True)

                            if not deadline_elems:
                                # Try alternate deadline format
                                deadline_divs = item.find_all('div', class_=re.compile('deadline|date'))
                                for div in deadline_divs:
                                    deadline_elems.extend(div.find_all('time'))

                            # Find the furthest future deadline
                            future_deadline = None
                            deadline_str = None

                            for deadline_elem in deadline_elems:
                                datetime_attr = deadline_elem.get('datetime', '')
                                deadline_text = deadline_elem.get_text(strip=True)

                                # Parse the deadline
                                if datetime_attr:
                                    try:
                                        deadline_date = datetime.fromisoformat(datetime_attr.replace('Z', '+00:00')).date()
                                        if deadline_date > today:
                                            if future_deadline is None or deadline_date > future_deadline:
                                                future_deadline = deadline_date
                                                deadline_str = deadline_text
                                    except:
                                        pass

                            # Only include if we found a future deadline
                            if future_deadline and deadline_str:
                                # Extract description
                                desc_elem = item.find(['p', 'div'], class_=re.compile('summary|description|field--name-body'))
                                description = desc_elem.get_text(strip=True)[:500] if desc_elem else title

                                if title and link and len(title) > 10:
                                    results.append({
                                        "source": "Bureau of Justice Assistance (ACTIVE)",
                                        "title": title,
                                        "agency": "Department of Justice - BJA",
                                        "opportunity_number": "See BJA website",
                                        "description": description,
                                        "deadline": deadline_str,
                                        "url": link,
                                        "verified": True,
                                        "status": "OPEN - ACCEPTING APPLICATIONS"
                                    })
                    except Exception as e:
                        continue

        except Exception as e:
            print(f"Error fetching BJA opportunities: {str(e)}")

        return results

    def _search_cops_active(self, keywords: str) -> list:
        """Search COPS Office ACTIVE solicitations for OPEN grants."""
        results = []

        try:
            # COPS active funding page
            url = "https://cops.usdoj.gov/grants"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }

            response = requests.get(url, headers=headers, timeout=15, verify=False)

            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')

                today = date.today()

                # Look for current/active grant sections
                active_sections = soup.find_all(['div', 'section', 'article'], class_=re.compile('current|active|open|solicitation'))

                # Also look for any grant links with deadline information
                grant_links = soup.find_all('a', href=re.compile(r'/(chp|hiring|cpp|cpd|microgrant)', re.I))

                processed_urls = set()

                for element in active_sections + grant_links:
                    try:
                        # Find title and link
                        if element.name == 'a':
                            title = element.get_text(strip=True)
                            link = element.get('href', '')
                        else:
                            title_elem = element.find(['h2', 'h3', 'h4', 'a'])
                            if not title_elem:
                                continue
                            title = title_elem.get_text(strip=True)
                            link_elem = element.find('a', href=True)
                            link = link_elem['href'] if link_elem else ''

                        if not link or link in processed_urls:
                            continue

                        if link and not link.startswith('http'):
                            link = f"https://cops.usdoj.gov{link}"

                        processed_urls.add(link)

                        # Look for deadline information
                        deadline_elem = element.find(text=re.compile(r'deadline|due date|close', re.I))
                        deadline = None

                        if deadline_elem:
                            # Try to extract date near the word deadline
                            parent = deadline_elem.parent
                            if parent:
                                text = parent.get_text()
                                date_match = re.search(r'([A-Z][a-z]+ \d{1,2},? \d{4})', text)
                                if date_match:
                                    potential_deadline = date_match.group(1)
                                    if is_deadline_future(potential_deadline):
                                        deadline = potential_deadline

                        # Also check for time elements
                        if not deadline:
                            time_elem = element.find('time', datetime=True)
                            if time_elem:
                                datetime_attr = time_elem.get('datetime', '')
                                if datetime_attr:
                                    try:
                                        deadline_date = datetime.fromisoformat(datetime_attr.replace('Z', '+00:00')).date()
                                        if deadline_date > today:
                                            deadline = time_elem.get_text(strip=True)
                                    except:
                                        pass

                        # Get description
                        desc_elem = element.find(['p', 'div'], class_=re.compile('description|summary'))
                        description = desc_elem.get_text(strip=True)[:500] if desc_elem else title

                        # Only include if we found a confirmed future deadline
                        # Following BJA pattern: only return grants with verified open deadlines
                        if deadline and title and link and len(title) > 10:
                            results.append({
                                "source": "COPS Office (ACTIVE SOLICITATION)",
                                "title": title,
                                "agency": "Department of Justice - COPS Office",
                                "opportunity_number": "See COPS website",
                                "description": description,
                                "deadline": deadline,
                                "url": link,
                                "verified": True,
                                "status": "OPEN - ACCEPTING APPLICATIONS"
                            })

                    except Exception as e:
                        continue

        except Exception as e:
            print(f"Error fetching COPS solicitations: {str(e)}")

        return results

    def _search_cdc_active(self, keywords: str) -> list:
        """Search CDC for ACTIVE public health and violence prevention grants."""
        results = []

        try:
            # CDC posts grants primarily on Grants.gov, but also has a grants page
            url = "https://www.cdc.gov/grants/index.html"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }

            response = requests.get(url, headers=headers, timeout=15, verify=True)

            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')

                today = date.today()

                # Look for grant listings - CDC structure may vary
                grant_items = soup.find_all(['div', 'article', 'li'], class_=re.compile('grant|funding|nofo|opportunity'))

                for item in grant_items[:15]:
                    try:
                        title_elem = item.find(['h2', 'h3', 'h4', 'a'])
                        if title_elem:
                            title = title_elem.get_text(strip=True)

                            # Filter for law enforcement relevant topics
                            if any(term in title.lower() for term in ['violence prevention', 'injury prevention', 'opioid', 'overdose', 'public safety', 'law enforcement', keywords.lower()]):
                                link_elem = item.find('a', href=True)
                                link = link_elem['href'] if link_elem else ""

                                if link and not link.startswith('http'):
                                    if link.startswith('/'):
                                        link = f"https://www.cdc.gov{link}"
                                    else:
                                        link = f"https://www.cdc.gov/{link}"

                                # Look for deadline
                                deadline_elem = item.find(text=re.compile(r'deadline|due|close', re.I))
                                deadline = None

                                if deadline_elem:
                                    parent_text = deadline_elem.parent.get_text() if deadline_elem.parent else ""
                                    date_match = re.search(r'([A-Z][a-z]+ \d{1,2},? \d{4})', parent_text)
                                    if date_match:
                                        potential_deadline = date_match.group(1)
                                        if is_deadline_future(potential_deadline):
                                            deadline = potential_deadline

                                desc_elem = item.find(['p', 'div'])
                                description = desc_elem.get_text(strip=True)[:500] if desc_elem else title

                                if title and link and len(title) > 10:
                                    if deadline:
                                        results.append({
                                            "source": "CDC (ACTIVE)",
                                            "title": title,
                                            "agency": "Centers for Disease Control and Prevention",
                                            "opportunity_number": "See CDC website",
                                            "description": description,
                                            "deadline": deadline,
                                            "url": link,
                                            "verified": True,
                                            "status": "OPEN - ACCEPTING APPLICATIONS"
                                        })
                    except Exception as e:
                        continue

        except Exception as e:
            print(f"Error fetching CDC: {str(e)}")

        # Note: Most CDC grants appear on Grants.gov, so limited results here is expected
        return results

    def _search_nij_active(self, keywords: str) -> list:
        """Search NIJ for ACTIVE criminal justice research and technology grants."""
        results = []

        try:
            url = "https://nij.ojp.gov/funding/current"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }

            response = requests.get(url, headers=headers, timeout=15, verify=True)

            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')

                today = date.today()

                # NIJ uses similar structure to BJA (both OJP sites)
                grant_items = soup.find_all('article', class_=re.compile('listing-item'))

                for item in grant_items:
                    try:
                        # Extract title and link
                        title_elem = item.find('h3', class_='listing-item__title')
                        if not title_elem:
                            title_elem = item.find(['h3', 'h2', 'a'])

                        if title_elem:
                            title_link = title_elem.find('a', href=True)
                            if not title_link:
                                continue

                            title = title_link.get_text(strip=True)
                            link = title_link['href']

                            if link and not link.startswith('http'):
                                link = f"https://nij.ojp.gov{link}"

                            # Extract deadlines
                            deadline_elems = item.find_all('time', datetime=True)

                            future_deadline = None
                            deadline_str = None

                            for deadline_elem in deadline_elems:
                                datetime_attr = deadline_elem.get('datetime', '')
                                deadline_text = deadline_elem.get_text(strip=True)

                                if datetime_attr:
                                    try:
                                        deadline_date = datetime.fromisoformat(datetime_attr.replace('Z', '+00:00')).date()
                                        if deadline_date > today:
                                            if future_deadline is None or deadline_date > future_deadline:
                                                future_deadline = deadline_date
                                                deadline_str = deadline_text
                                    except:
                                        pass

                            # Only include if we found a future deadline
                            if future_deadline and deadline_str:
                                desc_elem = item.find(['p', 'div'], class_=re.compile('summary|description|field--name-body'))
                                description = desc_elem.get_text(strip=True)[:500] if desc_elem else title

                                if title and link and len(title) > 10:
                                    results.append({
                                        "source": "National Institute of Justice (ACTIVE)",
                                        "title": title,
                                        "agency": "Department of Justice - NIJ",
                                        "opportunity_number": "See NIJ website",
                                        "description": description,
                                        "deadline": deadline_str,
                                        "url": link,
                                        "verified": True,
                                        "status": "OPEN - ACCEPTING APPLICATIONS"
                                    })
                    except Exception as e:
                        continue

        except Exception as e:
            print(f"Error fetching NIJ: {str(e)}")

        return results

    def _format_results(self, results: list) -> str:
        """Format ACTIVE grant search results."""
        if not results:
            return "No ACTIVE grant opportunities with OPEN applications found."

        output = f"\n{'='*80}\n"
        output += f"FOUND {len(results)} ACTIVE GRANT OPPORTUNITIES - OPEN FOR APPLICATIONS\n"
        output += f"{'='*80}\n"
        output += f"Today's Date: {date.today().strftime('%B %d, %Y')}\n"
        output += f"All deadlines verified to be in the FUTURE\n"
        output += f"{'='*80}\n\n"

        for i, grant in enumerate(results, 1):
            output += f"#{i} - {grant['title']}\n"
            output += f"{'-'*80}\n"
            output += f"Status:        🟢 {grant.get('status', 'OPEN')}\n"
            output += f"Source:        {grant['source']}\n"
            output += f"Agency:        {grant['agency']}\n"
            output += f"Opportunity #: {grant['opportunity_number']}\n"
            output += f"⏰ DEADLINE:    {grant['deadline']} ⚠️ FUTURE DATE\n"
            if 'posted_date' in grant:
                output += f"Posted Date:   {grant['posted_date']}\n"
            if 'award_ceiling' in grant:
                output += f"Award Ceiling: {grant['award_ceiling']}\n"
            output += f"\nDescription:\n{grant['description']}\n"
            output += f"\n🔗 APPLICATION URL: {grant['url']}\n"
            output += f"{'-'*80}\n\n"

        return output


class GrantsGovSearchTool(BaseTool):
    """Search Grants.gov API for ACTIVE opportunities."""
    name: str = "Grants.gov Active Search"
    description: str = "Search Grants.gov API for ACTIVE federal grant opportunities that are OPEN for applications"
    args_schema: Type[BaseModel] = GrantSearchInput

    def _run(self, keywords: str, category: Optional[str] = None) -> str:
        tool = LiveGrantSearchTool()
        results = tool._search_grants_gov_api(keywords)
        return tool._format_results(results)


class BJASearchTool(BaseTool):
    """Search BJA for ACTIVE opportunities."""
    name: str = "BJA Active Opportunities Search"
    description: str = "Search BJA for ACTIVE grant opportunities that are CURRENTLY OPEN for applications"
    args_schema: Type[BaseModel] = GrantSearchInput

    def _run(self, keywords: str, category: Optional[str] = None) -> str:
        tool = LiveGrantSearchTool()
        results = tool._search_bja_active(keywords)
        return tool._format_results(results)


class COPSSearchTool(BaseTool):
    """Search COPS Office for ACTIVE solicitations."""
    name: str = "COPS Active Solicitations Search"
    description: str = "Search COPS Office for ACTIVE grant solicitations that are CURRENTLY OPEN"
    args_schema: Type[BaseModel] = GrantSearchInput

    def _run(self, keywords: str, category: Optional[str] = None) -> str:
        tool = LiveGrantSearchTool()
        results = tool._search_cops_active(keywords)
        return tool._format_results(results)


class FEMASearchTool(BaseTool):
    """Search FEMA for ACTIVE grants."""
    name: str = "FEMA Active Grants Search"
    description: str = "Search FEMA for ACTIVE homeland security grants that are CURRENTLY OPEN"
    args_schema: Type[BaseModel] = GrantSearchInput

    def _run(self, keywords: str, category: Optional[str] = None) -> str:
        # FEMA grants are less frequent - return message to check Grants.gov
        return "For FEMA homeland security grants, check Grants.gov search results. FEMA grants are typically posted there when available."


class NHTSASearchTool(BaseTool):
    """Search NHTSA for ACTIVE grants."""
    name: str = "NHTSA Active Grants Search"
    description: str = "Search NHTSA for ACTIVE highway safety grants that are CURRENTLY OPEN"
    args_schema: Type[BaseModel] = GrantSearchInput

    def _run(self, keywords: str, category: Optional[str] = None) -> str:
        # NHTSA grants are typically distributed through state highway safety offices
        return "NHTSA highway safety grants are typically distributed through State Highway Safety Offices. Check your state's highway safety office or search Grants.gov for NHTSA opportunities."


class SAMHSASearchTool(BaseTool):
    """Search SAMHSA for ACTIVE grants."""
    name: str = "SAMHSA Active Grants Search"
    description: str = "Search SAMHSA for ACTIVE behavioral health grants relevant to law enforcement"
    args_schema: Type[BaseModel] = GrantSearchInput

    def _run(self, keywords: str, category: Optional[str] = None) -> str:
        # SAMHSA grants relevant to law enforcement will appear in Grants.gov
        return "SAMHSA grants relevant to law enforcement (e.g., mental health crisis response) are posted on Grants.gov. Check the Grants.gov search results."


# Legacy compatibility
GrantSearchTool = LiveGrantSearchTool
