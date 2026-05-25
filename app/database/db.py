import sqlite3


DB_NAME = "campaigns.db"


def get_connection():

    return sqlite3.connect(
        DB_NAME,
        check_same_thread=False
    )


# -----------------------------------
# DATABASE INITIALIZATION
# -----------------------------------

def initialize_database():

    conn = get_connection()

    cursor = conn.cursor()

    # Campaigns Table
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS campaigns (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            name TEXT,
            subject TEXT,

            status TEXT DEFAULT 'pending',

            total_emails INTEGER DEFAULT 0,

            sent_count INTEGER DEFAULT 0,
            failed_count INTEGER DEFAULT 0,
            pending_count INTEGER DEFAULT 0,

            completed_at TIMESTAMP,

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    # Recipients Table
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS recipients (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            campaign_id INTEGER,

            contact_name TEXT,
            job_title TEXT,
            company_name TEXT,

            work_email TEXT,
            mobile TEXT,

            industry TEXT,
            sub_industry TEXT,

            status TEXT DEFAULT 'pending',

            retry_count INTEGER DEFAULT 0,

            error_message TEXT,

            sent_at TIMESTAMP,

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    # Email Logs Table
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS email_logs (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            recipient_id INTEGER,
            campaign_id INTEGER,

            smtp_response TEXT,

            status TEXT,

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    # Campaign Analytics Table
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS campaign_analytics (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            campaign_id INTEGER,

            sent_count INTEGER DEFAULT 0,
            failed_count INTEGER DEFAULT 0,
            pending_count INTEGER DEFAULT 0,

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    conn.commit()

    conn.close()


# -----------------------------------
# CAMPAIGN HELPERS
# -----------------------------------

def create_campaign(
    name,
    subject,
    total_emails
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO campaigns (

            name,
            subject,
            status,

            total_emails,
            pending_count

        )
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            name,
            subject,
            "sending",
            total_emails,
            total_emails
        )
    )

    campaign_id = cursor.lastrowid

    conn.commit()

    conn.close()

    return campaign_id


def update_campaign_status(
    campaign_id,
    status
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE campaigns
        SET
            status = ?,
            completed_at = CURRENT_TIMESTAMP
        WHERE id = ?
        """,
        (
            status,
            campaign_id
        )
    )

    conn.commit()

    conn.close()


def update_campaign_counts(campaign_id):

    conn = get_connection()

    cursor = conn.cursor()

    # Sent Count
    cursor.execute(
        """
        SELECT COUNT(*)
        FROM recipients
        WHERE campaign_id = ?
        AND status = 'sent'
        """,
        (campaign_id,)
    )

    sent_count = cursor.fetchone()[0]

    # Failed Count
    cursor.execute(
        """
        SELECT COUNT(*)
        FROM recipients
        WHERE campaign_id = ?
        AND status = 'failed'
        """,
        (campaign_id,)
    )

    failed_count = cursor.fetchone()[0]

    # Pending Count
    cursor.execute(
        """
        SELECT COUNT(*)
        FROM recipients
        WHERE campaign_id = ?
        AND status = 'pending'
        """,
        (campaign_id,)
    )

    pending_count = cursor.fetchone()[0]

    # Update Campaign Table
    cursor.execute(
        """
        UPDATE campaigns
        SET
            sent_count = ?,
            failed_count = ?,
            pending_count = ?
        WHERE id = ?
        """,
        (
            sent_count,
            failed_count,
            pending_count,
            campaign_id
        )
    )

    conn.commit()

    conn.close()


# -----------------------------------
# RECIPIENT HELPERS
# -----------------------------------

def insert_recipient(
    campaign_id,
    data
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO recipients (

            campaign_id,

            contact_name,
            job_title,
            company_name,

            work_email,
            mobile,

            industry,
            sub_industry

        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            campaign_id,

            data.get("contact_name", ""),
            data.get("job_title", ""),
            data.get("company_name", ""),

            data.get("work_email", ""),
            data.get("mobile", ""),

            data.get("industry", ""),
            data.get("sub_industry", "")
        )
    )

    conn.commit()

    conn.close()


def update_recipient_status(
    work_email,
    status,
    error_message=None
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE recipients
        SET
            status = ?,
            error_message = ?,
            sent_at = CURRENT_TIMESTAMP
        WHERE work_email = ?
        """,
        (
            status,
            error_message,
            work_email
        )
    )

    conn.commit()

    conn.close()


# -----------------------------------
# DASHBOARD METRICS
# -----------------------------------

def get_dashboard_metrics():

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        "SELECT COUNT(*) FROM recipients"
    )

    total_recipients = cursor.fetchone()[0]

    cursor.execute(
        """
        SELECT COUNT(*)
        FROM recipients
        WHERE status='sent'
        """
    )

    sent_emails = cursor.fetchone()[0]

    cursor.execute(
        """
        SELECT COUNT(*)
        FROM recipients
        WHERE status='failed'
        """
    )

    failed_emails = cursor.fetchone()[0]

    cursor.execute(
        """
        SELECT COUNT(*)
        FROM recipients
        WHERE status='pending'
        """
    )

    pending_emails = cursor.fetchone()[0]

    conn.close()

    return {

        "total_recipients": total_recipients,

        "sent_emails": sent_emails,

        "failed_emails": failed_emails,

        "pending_emails": pending_emails
    }


# -----------------------------------
# CAMPAIGN STATUS CHECK
# -----------------------------------

def is_campaign_completed(campaign_id):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT COUNT(*)
        FROM recipients
        WHERE campaign_id = ?
        AND status = 'pending'
        """,
        (campaign_id,)
    )

    pending = cursor.fetchone()[0]

    conn.close()

    return pending == 0