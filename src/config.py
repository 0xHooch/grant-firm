"""Configuration management for the Grant Services AI Firm."""
import os
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

# API Configuration
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
MODEL_NAME = os.getenv("MODEL_NAME", "claude-sonnet-4-5-20250929")

# Validate required configuration
if not ANTHROPIC_API_KEY:
    raise ValueError("ANTHROPIC_API_KEY not found in environment variables")

# Grant Sources Configuration
GRANT_SOURCES = {
    "grants_gov": {
        "name": "Grants.gov",
        "base_url": "https://www.grants.gov",
        "api_url": "https://www.grants.gov/grantsws/rest/opportunities/search",
        "description": "Federal government grant opportunities"
    },
    "bja": {
        "name": "Bureau of Justice Assistance",
        "base_url": "https://bja.ojp.gov",
        "opportunities_url": "https://bja.ojp.gov/funding/opportunities",
        "description": "DOJ grants for criminal justice and law enforcement"
    },
    "cops": {
        "name": "COPS Office",
        "base_url": "https://cops.usdoj.gov",
        "opportunities_url": "https://cops.usdoj.gov/grants",
        "description": "Community Oriented Policing Services grants"
    },
    "fema": {
        "name": "FEMA",
        "base_url": "https://www.fema.gov",
        "opportunities_url": "https://www.fema.gov/grants",
        "description": "Emergency management and preparedness grants"
    },
    "nhtsa": {
        "name": "NHTSA",
        "base_url": "https://www.nhtsa.gov",
        "opportunities_url": "https://www.nhtsa.gov/highway-safety-grants",
        "description": "Highway safety and traffic enforcement grants"
    },
    "samhsa": {
        "name": "SAMHSA",
        "base_url": "https://www.samhsa.gov",
        "opportunities_url": "https://www.samhsa.gov/grants",
        "description": "Behavioral health and substance abuse prevention grants"
    },
    "cdc": {
        "name": "CDC",
        "base_url": "https://www.cdc.gov",
        "opportunities_url": "https://www.cdc.gov/grants/index.html",
        "description": "Public health and violence prevention grants"
    },
    "nij": {
        "name": "National Institute of Justice",
        "base_url": "https://nij.ojp.gov",
        "opportunities_url": "https://nij.ojp.gov/funding/current",
        "description": "Criminal justice research and technology grants"
    }
}

# CFDA Category Codes for Law Enforcement
# These codes target grant categories most relevant to law enforcement
CFDA_CODES = {
    "public_safety": [
        "16.007",  # Law Enforcement Assistance - Byrne Justice Assistance Grant
        "16.523",  # Juvenile Accountability Block Grants
        "16.525",  # Grants to Reduce Domestic Violence, Dating Violence, Sexual Assault, and Stalking on Campus
        "16.540",  # Juvenile Justice and Delinquency Prevention
        "16.544",  # Youth Gang Prevention
        "16.575",  # Crime Victim Assistance
        "16.582",  # Crime Victim Compensation
        "16.590",  # Grants to Encourage Arrest Policies and Enforcement of Protection Orders
        "16.710",  # Public Safety Partnership and Community Policing Grants
        "16.726",  # Juvenile Mentoring Program
        "16.727",  # Enforcing Underage Drinking Laws Program
        "16.738",  # Edward Byrne Memorial Justice Assistance Grant Program
        "16.741",  # DNA Backlog Reduction Program
        "16.742",  # Paul Coverdell Forensic Sciences Improvement Grant Program
        "16.745",  # Criminal and Juvenile Justice and Mental Health Collaboration Program
        "16.750",  # Support for Adam Walsh Act Implementation Grant Program
        "16.751",  # Edward Byrne Memorial Competitive Grant Program
        "16.753",  # Congressionally Recommended Awards
        "16.754",  # Harold Rogers Prescription Drug Monitoring Program
        "16.755",  # Southwest Border Prosecution Initiative
        "16.812",  # Second Chance Act Prisoner Reentry Initiative
        "16.813",  # NICS Act Record Improvement Program
        "16.816",  # John R. Justice Prosecutors and Defenders Incentive Act
        "16.817",  # Byrne Criminal Justice Innovation Program
        "16.820",  # Postconviction Testing of DNA Evidence
        "16.822",  # Improving the Investigation and Prosecution of Child Abuse
    ],
    "law_enforcement": [
        "16.710",  # COPS - Community Policing
        "16.738",  # JAG - Justice Assistance Grant
        "16.741",  # DNA Backlog Reduction
        "16.742",  # Forensic Science Improvement
        "16.835",  # Body Worn Camera Policy and Implementation
    ],
    "emergency_management": [
        "97.036",  # Public Assistance Grants
        "97.039",  # Hazard Mitigation Grant
        "97.042",  # Emergency Management Performance Grants
        "97.043",  # State Fire Training Systems Grants
        "97.044",  # Assistance to Firefighters Grant
        "97.067",  # Homeland Security Grant Program
        "97.082",  # Earthquake Consortium
        "97.083",  # Staffing for Adequate Fire and Emergency Response (SAFER)
    ],
    "homeland_security": [
        "97.067",  # Homeland Security Grant Program
        "97.091",  # Homeland Security Biowatch Program
        "97.106",  # Securing the Cities
    ],
    "traffic_safety": [
        "20.600",  # State and Community Highway Safety
        "20.601",  # Alcohol Impaired Driving Countermeasures Incentive Grants
        "20.608",  # Minimum Penalties for Repeat Offenders for Driving While Intoxicated
        "20.610",  # State Traffic Safety Information System Improvement Grants
        "20.613",  # Child Safety and Child Booster Seats Incentive Grants
        "20.616",  # National Priority Safety Programs
    ],
    "mental_health": [
        "93.243",  # Substance Abuse and Mental Health Services Projects
        "93.959",  # Block Grants for Prevention and Treatment of Substance Abuse
        "16.745",  # Criminal and Juvenile Justice and Mental Health Collaboration
    ],
    "violence_prevention": [
        "93.136",  # Injury Prevention and Control Research and State and Community Based Programs
        "93.262",  # Occupational Safety and Health Program
    ]
}

# Flatten CFDA codes for easy searching
ALL_CFDA_CODES = []
for category, codes in CFDA_CODES.items():
    ALL_CFDA_CODES.extend(codes)
ALL_CFDA_CODES = list(set(ALL_CFDA_CODES))  # Remove duplicates

# Agent Configuration
AGENT_CONFIG = {
    "temperature": 0.7,
    "max_tokens": 4096,
    "verbose": True
}

# Scheduler Configuration
SCHEDULER_CONFIG = {
    "daily_scan_time": "09:00",  # 9 AM daily scan
    "log_directory": "grant_logs",
    "enable_auto_scan": True
}

# State Agencies Configuration (to be expanded)
STATE_AGENCIES = {
    # Format: "state_code": {"name": "", "saa_url": "", "grants_url": ""}
    # Will be populated as states are added
}

print(f"✓ Configuration loaded successfully")
print(f"✓ Using model: {MODEL_NAME}")
print(f"✓ Monitoring {len(GRANT_SOURCES)} federal sources")
print(f"✓ Tracking {len(ALL_CFDA_CODES)} CFDA category codes")
