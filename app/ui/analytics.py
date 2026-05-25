import streamlit as st
import pandas as pd
import plotly.express as px

from streamlit_autorefresh import (
    st_autorefresh
)

from app.database.db import (
    get_connection
)


def render_analytics():

    # -----------------------------------
    # AUTO REFRESH
    # -----------------------------------

    st_autorefresh(
        interval=5000,
        key="analytics_refresh"
    )

    st.title(
        "Campaign Analytics"
    )

    conn = get_connection()

    # -----------------------------------
    # RECIPIENT ANALYTICS
    # -----------------------------------

    recipients_df = pd.read_sql_query(
        """
        SELECT

            campaign_id,

            industry,

            sub_industry,

            status,

            company_name,

            created_at

        FROM recipients
        """,
        conn
    )

    # -----------------------------------
    # CAMPAIGN ANALYTICS
    # -----------------------------------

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
    # EMPTY STATE
    # -----------------------------------

    if recipients_df.empty:

        st.warning(
            "No Analytics Data Available"
        )

        return

    # -----------------------------------
    # DELIVERY STATUS CHART
    # -----------------------------------

    st.subheader(
        "Email Delivery Status"
    )

    status_counts = (

        recipients_df["status"]

        .value_counts()

        .reset_index()
    )

    status_counts.columns = [
        "Status",
        "Count"
    ]

    fig = px.pie(

        status_counts,

        names="Status",

        values="Count",

        title="Delivery Status Distribution"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # -----------------------------------
    # INDUSTRY SEGMENTATION
    # -----------------------------------

    st.subheader(
        "Recipients By Industry"
    )

    industry_df = recipients_df[
        recipients_df["industry"] != ""
    ]

    if not industry_df.empty:

        industry_counts = (

            industry_df["industry"]

            .value_counts()

            .reset_index()
        )

        industry_counts.columns = [
            "Industry",
            "Count"
        ]

        fig2 = px.bar(

            industry_counts,

            x="Industry",

            y="Count",

            title="Industry Segmentation"
        )

        st.plotly_chart(
            fig2,
            use_container_width=True
        )

    else:

        st.info(
            "No Industry Data Available"
        )

    # -----------------------------------
    # CAMPAIGN PERFORMANCE
    # -----------------------------------

    st.subheader(
        "Campaign Performance"
    )

    if campaigns_df.empty:

        st.warning(
            "No Campaign Data Available"
        )

    else:

        performance_df = campaigns_df[[
            "id",
            "name",
            "status",
            "total_emails",
            "sent_count",
            "failed_count",
            "pending_count",
            "created_at"
        ]]

        st.dataframe(
            performance_df,
            use_container_width=True
        )

    # -----------------------------------
    # CAMPAIGN STATUS BREAKDOWN
    # -----------------------------------

    st.subheader(
        "Campaign Status Breakdown"
    )

    if not campaigns_df.empty:

        campaign_status_counts = (

            campaigns_df["status"]

            .value_counts()

            .reset_index()
        )

        campaign_status_counts.columns = [
            "Status",
            "Count"
        ]

        fig3 = px.bar(

            campaign_status_counts,

            x="Status",

            y="Count",

            title="Campaign Lifecycle Status"
        )

        st.plotly_chart(
            fig3,
            use_container_width=True
        )

    # -----------------------------------
    # RECENT RECIPIENT ACTIVITY
    # -----------------------------------

    st.subheader(
        "Recent Recipient Activity"
    )

    recent_df = recipients_df.sort_values(
        by="created_at",
        ascending=False
    ).head(20)

    st.dataframe(
        recent_df,
        use_container_width=True
    )