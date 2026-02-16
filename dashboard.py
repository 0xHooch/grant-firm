"""
10-4 Grant Services AI Firm - Internal Dashboard
Streamlit dashboard for managing grant operations.
"""
import sys
from pathlib import Path

# Add src to path FIRST
sys.path.insert(0, str(Path(__file__).parent))

# Apply pkg_resources patch for Python 3.12 BEFORE any other imports
try:
    from src.patch_pkg_resources import setup_pkg_resources
    setup_pkg_resources()
except ImportError:
    pass

import streamlit as st
import pandas as pd
from datetime import datetime, timedelta, date
import time

from src.database.supabase_client import SupabaseClient
from src.scheduler.grant_scheduler import GrantScheduler

# Brand colors
DEEP_NAVY = "#1B2A4A"
OLD_GOLD = "#B8962E"
WHITE = "#FFFFFF"

# Page config
st.set_page_config(
    page_title="10-4 Grant Services Dashboard",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS with brand colors and proper contrast
st.markdown(f"""
<style>
    /* ============================================ */
    /* SIDEBAR STYLES - WHITE TEXT ON NAVY */
    /* ============================================ */
    section[data-testid="stSidebar"] {{
        background-color: {DEEP_NAVY} !important;
    }}

    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] span,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] div {{
        color: {WHITE} !important;
    }}

    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 {{
        color: {WHITE} !important;
    }}

    section[data-testid="stSidebar"] .stMarkdown {{
        color: {WHITE} !important;
    }}

    section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {{
        color: {WHITE} !important;
    }}

    /* ============================================ */
    /* MAIN CONTENT STYLES - NAVY TEXT ON WHITE */
    /* ============================================ */
    .main {{
        background-color: {WHITE};
    }}

    .main h1,
    .main h2,
    .main h3,
    .main h4 {{
        color: {DEEP_NAVY} !important;
        font-weight: bold !important;
    }}

    .main p,
    .main span:not(.metric-value),
    .main div:not(.metric-card),
    .main label {{
        color: {DEEP_NAVY} !important;
    }}

    /* DataFrames */
    .main [data-testid="stDataFrame"] {{
        color: {DEEP_NAVY} !important;
    }}

    .main table {{
        color: {DEEP_NAVY} !important;
    }}

    /* Metrics */
    .main [data-testid="stMetricValue"] {{
        color: {DEEP_NAVY} !important;
    }}

    .main [data-testid="stMetricLabel"] {{
        color: {DEEP_NAVY} !important;
    }}

    /* ============================================ */
    /* CUSTOM COMPONENTS */
    /* ============================================ */
    .metric-card {{
        background-color: {DEEP_NAVY};
        padding: 20px;
        border-radius: 10px;
        margin: 10px 0;
    }}

    .metric-value {{
        font-size: 32px;
        font-weight: bold;
        color: {OLD_GOLD} !important;
    }}

    .metric-label {{
        font-size: 14px;
        color: {WHITE} !important;
        text-transform: uppercase;
    }}

    .deadline-red {{
        background-color: #ffebee;
        border-left: 4px solid #d32f2f;
        padding: 10px;
        margin: 5px 0;
        color: {DEEP_NAVY} !important;
    }}

    .deadline-orange {{
        background-color: #fff3e0;
        border-left: 4px solid #f57c00;
        padding: 10px;
        margin: 5px 0;
        color: {DEEP_NAVY} !important;
    }}

    /* ============================================ */
    /* BUTTONS */
    /* ============================================ */
    .main button {{
        background-color: {OLD_GOLD} !important;
        color: {DEEP_NAVY} !important;
        font-weight: bold !important;
        border: none !important;
    }}

    .main button:hover {{
        background-color: {DEEP_NAVY} !important;
        color: {OLD_GOLD} !important;
    }}

    /* ============================================ */
    /* EXPANDERS */
    /* ============================================ */
    .main [data-testid="stExpander"] {{
        color: {DEEP_NAVY} !important;
    }}
</style>
""", unsafe_allow_html=True)

# Initialize database client
@st.cache_resource
def get_db_client():
    return SupabaseClient(use_service_role=True)

db = get_db_client()

# Auto-refresh functionality
if 'last_refresh' not in st.session_state:
    st.session_state.last_refresh = time.time()

# Check if 60 seconds have passed
if time.time() - st.session_state.last_refresh > 60:
    st.session_state.last_refresh = time.time()
    st.rerun()

# Sidebar navigation
st.sidebar.markdown(f"""
<div style='text-align: center; padding: 20px; background-color: {OLD_GOLD}; border-radius: 10px; margin-bottom: 20px;'>
    <h1 style='color: {DEEP_NAVY}; margin: 0; font-size: 24px;'>🎯 10-4 Grant Services</h1>
    <p style='color: {DEEP_NAVY}; margin: 5px 0 0 0; font-size: 12px;'>Internal Management Dashboard</p>
</div>
""", unsafe_allow_html=True)

page = st.sidebar.radio(
    "Navigation",
    ["Overview", "Grant Scanner", "Proposals", "Approval Queue", "Scan Logs"],
    label_visibility="collapsed"
)

# Display last refresh time
st.sidebar.markdown("---")
st.sidebar.caption(f"Last refresh: {datetime.now().strftime('%I:%M:%S %p')}")
st.sidebar.caption("Auto-refreshes every 60 seconds")


# ============================================================================
# OVERVIEW PAGE
# ============================================================================
def show_overview():
    st.title("📊 Overview")
    st.markdown(f"### Today's Summary - {datetime.now().strftime('%B %d, %Y')}")

    # Get data for metrics
    today = date.today()
    week_ago = today - timedelta(days=7)

    # Grants found this week
    scan_logs = db.get_scan_logs(limit=100)
    grants_this_week = sum(
        log.get('grants_found', 0)
        for log in scan_logs
        if log.get('created_at') and datetime.fromisoformat(log['created_at'].replace('Z', '+00:00')).date() >= week_ago
    )

    # Proposals in progress
    proposals = db.get_proposals()
    proposals_in_progress = len([p for p in proposals if p.get('status') in ['draft', 'in_review']])

    # Pending approvals
    pending_approvals = len(db.get_pending_approvals())

    # Next deadline
    grants = db.get_active_grants()
    next_deadline = None
    next_grant_title = "No upcoming deadlines"
    if grants:
        sorted_grants = sorted(grants, key=lambda x: x.get('deadline', '9999-12-31'))
        if sorted_grants:
            next_grant = sorted_grants[0]
            next_deadline_str = next_grant.get('deadline')
            if next_deadline_str:
                next_deadline = datetime.fromisoformat(next_deadline_str).date()
                days_until = (next_deadline - today).days
                next_grant_title = f"{next_grant.get('title', 'Unknown')} ({days_until} days)"

    # Display metrics in columns
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-label'>Grants Found This Week</div>
            <div class='metric-value'>{grants_this_week}</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-label'>Proposals In Progress</div>
            <div class='metric-value'>{proposals_in_progress}</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-label'>Pending Approvals</div>
            <div class='metric-value'>{pending_approvals}</div>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-label'>Next Deadline</div>
            <div class='metric-value' style='font-size: 18px;'>{next_grant_title}</div>
        </div>
        """, unsafe_allow_html=True)

    # Recent activity
    st.markdown("---")
    st.subheader("📋 Recent Activity")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Recent Grants**")
        recent_grants = db.get_grants(limit=5)
        if recent_grants:
            for grant in recent_grants:
                deadline = grant.get('deadline', 'No deadline')
                if deadline and deadline != 'No deadline':
                    deadline_date = datetime.fromisoformat(deadline).date()
                    days_until = (deadline_date - today).days
                    if days_until <= 7:
                        st.markdown(f"<div class='deadline-red'>🔴 {grant.get('title', 'Unknown')}<br><small>Deadline: {deadline} ({days_until} days)</small></div>", unsafe_allow_html=True)
                    elif days_until <= 30:
                        st.markdown(f"<div class='deadline-orange'>🟠 {grant.get('title', 'Unknown')}<br><small>Deadline: {deadline} ({days_until} days)</small></div>", unsafe_allow_html=True)
                    else:
                        st.write(f"✅ {grant.get('title', 'Unknown')}")
                        st.caption(f"Deadline: {deadline}")
                else:
                    st.write(f"✅ {grant.get('title', 'Unknown')}")
        else:
            st.info("No grants found yet")

    with col2:
        st.markdown("**Recent Proposals**")
        recent_proposals = proposals[:5] if proposals else []
        if recent_proposals:
            for proposal in recent_proposals:
                status = proposal.get('status', 'unknown').upper()
                st.write(f"📝 {proposal.get('grant_title', 'Unknown Grant')}")
                st.caption(f"Status: {status} | {proposal.get('created_at', '')[:10]}")
        else:
            st.info("No proposals yet")


# ============================================================================
# GRANT SCANNER PAGE
# ============================================================================
def show_grant_scanner():
    st.title("🔍 Grant Scanner")

    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown("### Active Grant Opportunities")
    with col2:
        if st.button("🔄 Run New Scan", use_container_width=True):
            with st.spinner("Scanning grant sources..."):
                try:
                    scheduler = GrantScheduler()
                    scheduler.run_scan_once()
                    st.success("✅ Scan completed! Refreshing data...")
                    time.sleep(2)
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ Scan failed: {e}")

    # Get all grants
    grants = db.get_grants(limit=200)

    if not grants:
        st.info("No grants found. Click 'Run New Scan' to search for opportunities.")
        return

    # Prepare data for display
    today = date.today()
    grant_data = []

    for grant in grants:
        deadline_str = grant.get('deadline', '')
        deadline_date = None
        days_until = None
        urgency = ""

        # Try multiple date formats and handle None
        if deadline_str and deadline_str != 'None':
            try:
                # Try ISO format first
                if 'T' in deadline_str or '+' in deadline_str:
                    deadline_date = datetime.fromisoformat(deadline_str.replace('Z', '+00:00')).date()
                else:
                    # Try simple date format
                    deadline_date = datetime.strptime(deadline_str[:10], '%Y-%m-%d').date()

                days_until = (deadline_date - today).days
                if days_until <= 7:
                    urgency = "🔴 URGENT"
                elif days_until <= 30:
                    urgency = "🟠 SOON"
            except Exception as e:
                # If parsing fails, just leave it blank
                pass

        funding_range = ""
        funding_min = grant.get('funding_min')
        funding_max = grant.get('funding_max')

        # Handle both numeric and None values
        if funding_min and funding_max and funding_min != 'None' and funding_max != 'None':
            try:
                funding_range = f"${float(funding_min):,.0f} - ${float(funding_max):,.0f}"
            except:
                pass
        elif funding_max and funding_max != 'None':
            try:
                funding_range = f"Up to ${float(funding_max):,.0f}"
            except:
                pass

        grant_data.append({
            'Urgency': urgency,
            'Title': grant.get('title', 'Unknown'),
            'Source': grant.get('agency_source', 'Unknown'),
            'Deadline': deadline_str[:10] if deadline_str else 'N/A',
            'Days Until': days_until if days_until is not None else 'N/A',
            'Funding Range': funding_range,
            'Status': grant.get('status', 'active').upper(),
            'URL': grant.get('url', '')
        })

    # Create DataFrame
    df = pd.DataFrame(grant_data)

    # Display summary
    total_grants = len(df)
    urgent_grants = len([g for g in grant_data if '🔴' in g['Urgency']])
    soon_grants = len([g for g in grant_data if '🟠' in g['Urgency']])

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Grants", total_grants)
    col2.metric("Urgent (≤7 days)", urgent_grants)
    col3.metric("Soon (≤30 days)", soon_grants)

    st.markdown("---")

    # Display table
    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "URL": st.column_config.LinkColumn("URL"),
            "Urgency": st.column_config.TextColumn("Urgency", width="small"),
        }
    )


# ============================================================================
# PROPOSALS PAGE
# ============================================================================
def show_proposals():
    st.title("📝 Proposals")

    # Status filter
    col1, col2, col3, col4, col5, col6 = st.columns(6)

    status_filter = "all"
    if col1.button("All", use_container_width=True):
        status_filter = "all"
    if col2.button("Draft", use_container_width=True):
        status_filter = "draft"
    if col3.button("In Review", use_container_width=True):
        status_filter = "in_review"
    if col4.button("Approved", use_container_width=True):
        status_filter = "approved"
    if col5.button("Submitted", use_container_width=True):
        status_filter = "submitted"

    if 'proposal_filter' not in st.session_state:
        st.session_state.proposal_filter = "all"

    if status_filter != "all":
        st.session_state.proposal_filter = status_filter

    # Get proposals
    proposals = db.get_proposals()

    if not proposals:
        st.info("No proposals found. Use the Proposal Writer agent to create proposals.")
        return

    # Filter proposals
    if st.session_state.proposal_filter != "all":
        proposals = [p for p in proposals if p.get('status', '').lower() == st.session_state.proposal_filter]

    st.markdown(f"### Showing: {st.session_state.proposal_filter.upper().replace('_', ' ')}")
    st.caption(f"{len(proposals)} proposal(s)")

    # Display proposals
    for proposal in proposals:
        with st.expander(f"📄 {proposal.get('grant_title', 'Unknown Grant')} - {proposal.get('status', 'unknown').upper()}"):
            col1, col2, col3 = st.columns([2, 1, 1])

            with col1:
                st.markdown(f"**Grant:** {proposal.get('grant_title', 'Unknown')}")
                # Get agency name from agency_id if not directly available
                agency_name = "Unknown"
                if proposal.get('agency_id'):
                    agency = db.get_agency(proposal.get('agency_id'))
                    if agency:
                        agency_name = agency.get('name', 'Unknown')
                st.markdown(f"**Agency:** {agency_name}")
                st.markdown(f"**Status:** {proposal.get('status', 'unknown').upper()}")

            with col2:
                # Fix timezone display - convert from UTC to local
                created_at = proposal.get('created_at', '')
                if created_at:
                    try:
                        from datetime import datetime
                        dt = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
                        # Convert to local time (simple approach - shows date only)
                        st.markdown(f"**Created:** {dt.strftime('%Y-%m-%d %I:%M %p')}")
                    except:
                        st.markdown(f"**Created:** {created_at[:10]}")
                else:
                    st.markdown(f"**Created:** Unknown")

            with col3:
                if st.button("🗑️ Delete", key=f"delete_{proposal.get('id')}", use_container_width=True):
                    try:
                        db.client.table("proposals").delete().eq("id", proposal.get('id')).execute()
                        st.success("Deleted!")
                        time.sleep(1)
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error: {e}")

            st.markdown("---")

            # Show proposal summary (first 500 chars of content)
            content = proposal.get('content', 'No proposal content available')
            summary = content[:500] + "..." if len(content) > 500 else content
            st.markdown("**Summary:**")
            st.text_area("Summary", summary, height=100, key=f"summary_{proposal.get('id')}", disabled=True, label_visibility="collapsed")

            # Button to view full proposal
            col_view, col_empty = st.columns([1, 3])
            with col_view:
                if st.button("📖 View Full Proposal", key=f"view_{proposal.get('id')}", use_container_width=True):
                    st.session_state[f"show_full_{proposal.get('id')}"] = not st.session_state.get(f"show_full_{proposal.get('id')}", False)

            # Show full proposal if button clicked
            if st.session_state.get(f"show_full_{proposal.get('id')}", False):
                st.markdown("**Full Proposal Text:**")
                st.text_area("Full Proposal", content, height=400, key=f"full_{proposal.get('id')}", disabled=True, label_visibility="collapsed")


# ============================================================================
# APPROVAL QUEUE PAGE
# ============================================================================
def show_approval_queue():
    st.title("✅ Approval Queue")

    # Get pending approvals
    pending = db.get_pending_approvals()

    if not pending:
        st.success("🎉 No items pending approval!")
        return

    st.markdown(f"### {len(pending)} item(s) pending approval")

    # Display each item
    for item in pending:
        with st.container():
            col1, col2, col3 = st.columns([2, 1, 1])

            with col1:
                st.markdown(f"**{item.get('item_type', 'Unknown').upper()}**")
                st.markdown(f"Agency: {item.get('agency_name', 'Unknown')}")
                st.caption(f"Created: {item.get('created_at', '')[:10]}")

            with col2:
                if st.button("✅ Approve", key=f"approve_{item.get('id')}", use_container_width=True):
                    try:
                        result = db.client.table("approval_queue").update({
                            "status": "approved",
                            "reviewed_at": datetime.now().isoformat()
                        }).eq("id", item.get('id')).execute()
                        st.success("Approved!")
                        time.sleep(1)
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error: {e}")

            with col3:
                if st.button("❌ Reject", key=f"reject_{item.get('id')}", use_container_width=True):
                    try:
                        result = db.client.table("approval_queue").update({
                            "status": "rejected",
                            "reviewed_at": datetime.now().isoformat()
                        }).eq("id", item.get('id')).execute()
                        st.warning("Rejected")
                        time.sleep(1)
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error: {e}")

            st.markdown("---")


# ============================================================================
# SCAN LOGS PAGE
# ============================================================================
def show_scan_logs():
    st.title("📜 Scan Logs")

    # Get scan statistics
    stats = db.get_scan_statistics(days=30)

    if stats:
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Scans", stats.get('total_scans', 0))
        col2.metric("Grants Found", stats.get('total_grants_found', 0))
        col3.metric("New This Week", stats.get('total_new_this_week', 0))
        col4.metric("Avg Duration", f"{stats.get('average_duration_seconds', 0):.1f}s")

    st.markdown("---")

    # Add info about conservative search
    st.info("""
    **ℹ️ About Grant Search Results:**
    The Grant Scout uses a **highly conservative approach** and only returns grants that meet ALL criteria:
    - ✅ Confirmed ACTIVE status from source
    - ✅ Future deadline explicitly stated
    - ✅ Direct application URL available
    - ✅ Matches law enforcement keywords

    This means we filter out ~95% of potential opportunities to ensure every result is genuinely actionable.
    While there are thousands of federal grants, most are either closed, forecasted (not yet open),
    or don't match law enforcement criteria.
    """)

    st.subheader("Scan History")

    # Get scan logs
    logs = db.get_scan_logs(limit=50)

    if not logs:
        st.info("No scan logs found yet. Run a grant scan to see history.")
        return

    # Prepare data
    log_data = []
    for log in logs:
        # Fix timezone display - convert from UTC to local
        created_at = log.get('created_at', '')
        if created_at:
            try:
                dt = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
                # Format in local time
                date_str = dt.strftime('%Y-%m-%d %I:%M %p')
            except:
                date_str = created_at[:19].replace('T', ' ')
        else:
            date_str = 'Unknown'

        log_data.append({
            'Date': date_str,
            'Sources': log.get('sources_checked', 'N/A'),
            'Grants Found': log.get('grants_found', 0),
            'New This Week': log.get('new_this_week', 0),
            'Duration': f"{log.get('duration_seconds', 0):.1f}s",
            'Status': log.get('status', 'completed').upper()
        })

    # Display as DataFrame
    df = pd.DataFrame(log_data)
    st.dataframe(df, use_container_width=True, hide_index=True)


# ============================================================================
# MAIN APP ROUTING
# ============================================================================
if page == "Overview":
    show_overview()
elif page == "Grant Scanner":
    show_grant_scanner()
elif page == "Proposals":
    show_proposals()
elif page == "Approval Queue":
    show_approval_queue()
elif page == "Scan Logs":
    show_scan_logs()
