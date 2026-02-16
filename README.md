# 10-4 Grant Services AI Firm

Multi-agent AI system for automating grant discovery, proposal writing, and budget development for U.S. law enforcement agencies.

## 🎯 Overview

**10-4 Grant Services** is an AI-powered grant services firm built with CrewAI and Claude. The system automates the entire grant lifecycle:

- **Grant Scout** - Monitors 8 federal sources for law enforcement grant opportunities
- **Proposal Writer** - Creates compliant grant narratives using exact client data
- **Budget Analyst** - Develops detailed budgets with 2 CFR Part 200 compliance
- **Internal Dashboard** - Streamlit dashboard for managing operations

## 🚀 Quick Start

### Prerequisites
- Python 3.12+
- Supabase account
- Anthropic API key

### Installation

```bash
# Clone repository
git clone <your-repo-url>
cd grant-firm

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Configuration

Create `.env` file with your credentials (see `.env.example`)

### Database Setup

```bash
python database/migrate.py
```

### Run the System

```bash
# Grant scan
python run_scheduled_scan.py --once

# Dashboard
streamlit run dashboard.py
```

## 📊 Features

- **Grant Scout**: Monitors 8 federal sources, 47 CFDA codes
- **Proposal Writer**: BJA-compliant narratives
- **Budget Analyst**: 2 CFR Part 200 compliant budgets
- **Dashboard**: Real-time operations management

## 📖 Documentation

- [Dashboard Guide](DASHBOARD.md)
- [Database Setup](database/SETUP.md)
- [Migration Guide](database/migrations/README.md)

## 🔧 Technology Stack

- CrewAI + Claude Sonnet 4.5
- Supabase (PostgreSQL)
- Streamlit
- BeautifulSoup + Grants.gov API

---

**Built with CrewAI and Claude**
