import streamlit as st
import pandas as pd

from streamlit_autorefresh import (
    st_autorefresh
)

from app.database.db import (
    get_dashboard_metrics,
    get_connection
)


def render_dashboard():

    # -----------------------------------
    # AUTO REFRESH
    # -----------------------------------

    st_autorefresh(
        interval=5000,
        key="dashboard_refresh"
    )

    st.title(
        "Campaign Dashboard"
    )

    # -----------------------------------
    # LOAD METRICS
    # -----------------------------------

    metrics = get_dashboard_metrics()

    total_recipients = metrics[
        "total_recipients"
    ]

    sent_emails = metrics[
        "sent_emails"
    ]

    failed_emails = metrics[
        "failed_emails"
    ]

    pending_emails = metrics[
        "pending_emails"
    ]

    # -----------------------------------
    # DASHBOARD METRICS
    # -----------------------------------

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Recipients",
        total_recipients
    )

    col2.metric(
        "Emails Sent",
        sent_emails
    )

    col3.metric(
        "Failed Emails",
        failed_emails
    )

    col4.metric(
        "Pending Emails",
        pending_emails
    )

    # -----------------------------------
    # CAMPAIGN STATUS
    # -----------------------------------

    if pending_emails > 0:

        st.info(
            f"Campaign Currently Running "
            f"({pending_emails} Pending Emails)"
        )

    elif sent_emails > 0:

        st.success(
            "Campaign Completed Successfully"
        )

    # -----------------------------------
    # LOAD CAMPAIGN DATA
    # -----------------------------------

    conn = get_connection()

    campaigns_df = pd.read_sql_query(
        """
        SELECT

            id,
            name,
            subject,

            status,

            total_emails,

            sent_count,
            failed_count,
            pending_count,

            created_at

        FROM campaigns

        ORDER BY id DESC
        """,
        conn
    )

    conn.close()

    # -----------------------------------
    # RECENT CAMPAIGNS
    # -----------------------------------

    st.subheader(
        "Recent Campaigns"
    )

    if campaigns_df.empty:

        st.warning(
            "No Campaign Data Available"
        )

    else:

        st.dataframe(
            campaigns_df,
            use_container_width=True
        )