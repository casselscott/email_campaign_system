import os

import streamlit as st

from app.core.csv_processor import (
    load_csv
)

from app.core.tasks import (
    send_email_task
)

from app.database.db import (

    insert_recipient,

    create_campaign
)


def render_campaign_page():

    st.title("Email Campaigns")

    st.subheader(
        "Create New Campaign"
    )

    # -----------------------------------
    # CAMPAIGN INPUTS
    # -----------------------------------

    campaign_name = st.text_input(
        "Campaign Name"
    )

    subject = st.text_input(
        "Email Subject"
    )

    uploaded_csv = st.file_uploader(
        "Upload Contacts CSV",
        type=["csv"]
    )

    uploaded_html = st.file_uploader(
        "Upload HTML Template",
        type=["html"]
    )

    df = None

    # -----------------------------------
    # LOAD CSV
    # -----------------------------------

    if uploaded_csv:

        try:

            df = load_csv(
                uploaded_csv
            )

            st.success(
                "CSV Loaded Successfully"
            )

            st.dataframe(
                df.head(),
                use_container_width=True
            )

            st.info(
                f"{len(df)} Recipients Loaded"
            )

        except Exception as e:

            st.error(str(e))

            return

    # -----------------------------------
    # START CAMPAIGN
    # -----------------------------------

    if st.button("Start Campaign"):

        # Validate Inputs
        if not campaign_name:

            st.error(
                "Please Enter Campaign Name"
            )

            return

        if not subject:

            st.error(
                "Please Enter Email Subject"
            )

            return

        if not uploaded_csv:

            st.error(
                "Please Upload CSV File"
            )

            return

        if not uploaded_html:

            st.error(
                "Please Upload HTML Template"
            )

            return

        try:

            # -----------------------------------
            # CREATE TEMPLATE DIRECTORY
            # -----------------------------------

            os.makedirs(
                "templates",
                exist_ok=True
            )

            # -----------------------------------
            # SAVE HTML TEMPLATE
            # -----------------------------------

            with open(
                "templates/campaign.html",
                "wb"
            ) as f:

                f.write(
                    uploaded_html.read()
                )

            # -----------------------------------
            # CREATE CAMPAIGN
            # -----------------------------------

            campaign_id = create_campaign(

                campaign_name,

                subject,

                len(df)
            )

            # -----------------------------------
            # PROCESS RECIPIENTS
            # -----------------------------------

            for _, row in df.iterrows():

                recipient_data = {

                    "contact_name": row.get(
                        "contact_name",
                        ""
                    ),

                    "job_title": row.get(
                        "job_title",
                        ""
                    ),

                    "company_name": row.get(
                        "company_name",
                        ""
                    ),

                    "work_email": row.get(
                        "work_email",
                        ""
                    ),

                    "mobile": row.get(
                        "mobile",
                        ""
                    ),

                    "industry": row.get(
                        "industry",
                        ""
                    ),

                    "sub_industry": row.get(
                        "sub_industry",
                        ""
                    )
                }

                # -----------------------------------
                # INSERT RECIPIENT INTO DATABASE
                # -----------------------------------

                insert_recipient(

                    campaign_id,

                    recipient_data
                )

                # -----------------------------------
                # SEND TO CELERY QUEUE
                # -----------------------------------

                send_email_task.delay(

                    campaign_id,

                    recipient_data,

                    subject
                )

            # -----------------------------------
            # SUCCESS MESSAGES
            # -----------------------------------

            st.success(
                "Campaign Started Successfully"
            )

            st.info(
                f"{len(df)} Emails Added To Queue"
            )

            st.warning(
                "Dashboard And Analytics "
                "Will Update Automatically "
                "As Emails Are Processed"
            )

        except Exception as e:

            st.error(str(e))