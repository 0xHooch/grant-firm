# 10-4 Grant Services Internal Dashboard

Internal management dashboard for the AI grant services firm.

## Quick Start

```bash
streamlit run dashboard.py
```

Dashboard opens at: **http://localhost:8501**

## Features

### 1. Overview Page
- **Today's Summary**: Grants found this week, proposals in progress, pending approvals, next deadline
- **Recent Activity**: Latest grants and proposals with deadline urgency indicators
- **Real-time Metrics**: Auto-updating statistics every 60 seconds

### 2. Grant Scanner
- **View All Grants**: Complete list with title, source, deadline, funding range, status
- **Manual Scan Trigger**: Button to run a new grant scan on demand
- **Deadline Highlighting**:
  - 🔴 Red: Deadlines within 7 days
  - 🟠 Orange: Deadlines within 30 days
- **Direct Links**: Click grant URLs to view solicitation pages

### 3. Proposals
- **Status Filters**: All, Draft, In Review, Approved, Submitted
- **Proposal Details**: Agency name, grant name, status, creation date
- **Full Text Viewer**: Expandable view for complete proposal text
- **Quick Summary**: See proposal summary at a glance

### 4. Approval Queue
- **Pending Items**: All items awaiting review
- **Quick Actions**: Approve or Reject buttons for each item
- **Real-time Updates**: Changes save immediately to Supabase
- **Empty State**: Shows celebration when queue is clear

### 5. Scan Logs
- **Scan History**: Last 50 scan operations
- **Statistics**: Total scans, grants found, new this week, average duration
- **Performance Tracking**: Monitor scan duration and success rate
- **Source Coverage**: See which sources were checked

## Brand Colors

- **Deep Navy**: `#1B2A4A` - Primary text and backgrounds
- **Old Gold**: `#B8962E` - Accent color for buttons and highlights
- **White**: `#FFFFFF` - Background and text on dark elements

## Auto-Refresh

Dashboard automatically refreshes every 60 seconds to show latest data. Last refresh time displayed in sidebar.

## Database Connection

Uses existing Supabase credentials from `.env`:
- `SUPABASE_URL`
- `SUPABASE_SERVICE_KEY`

No additional configuration needed.

## Technical Details

**Framework**: Streamlit 1.41.1
**Database**: Supabase (PostgreSQL)
**Data Processing**: Pandas 2.2.3
**Layout**: Wide layout with sidebar navigation
**Refresh Rate**: 60 seconds (automatic)

## Troubleshooting

**Dashboard won't start:**
```bash
# Install dependencies
pip install -r requirements.txt

# Verify .env file has Supabase credentials
grep SUPABASE .env
```

**No data showing:**
- Run a grant scan: Click "Run New Scan" on Grant Scanner page
- Create test proposal: Run `python run_proposal_writer.py`
- Check database connection in Supabase dashboard

**Port already in use:**
```bash
# Stop existing Streamlit process
pkill -f streamlit

# Start on different port
streamlit run dashboard.py --server.port 8502
```

## Keyboard Shortcuts

- **R**: Rerun the app
- **C**: Clear cache
- **?**: Show keyboard shortcuts

## Production Notes

This is an **internal management dashboard** - not intended for client access.

Features:
- No authentication (assumes internal network)
- Service role access to Supabase (full permissions)
- Real-time data without caching
- Manual scan trigger available

For client-facing dashboards, implement:
- Authentication system
- Row-level security filtering
- Read-only database access
- Scheduled scans only (no manual trigger)
