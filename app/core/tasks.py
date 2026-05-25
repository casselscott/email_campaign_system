import time
import random

from app.core.celery_app import celery

from app.core.mailer import Mailer
from app.core.template_engine import render_template

from app.database.db import (

    update_recipient_status,

    update_campaign_counts,

    update_campaign_status,

    is_campaign_completed
)

from app.utils.logger import logger


@celery.task
def send_email_task(

    campaign_id,

    recipient,

    subject
):

    mailer = Mailer()

    try:

        mailer.connect()

        html_content = render_template(
            "campaign.html",
            recipient
        )

        mailer.send_email(

            recipient["work_email"],

            subject,

            html_content
        )

        update_recipient_status(

            recipient["work_email"],

            "sent"
        )

        update_campaign_counts(
            campaign_id
        )

        logger.info(
            f"Email Sent To "
            f"{recipient['work_email']}"
        )

        delay = random.randint(1, 3)

        time.sleep(delay)

        if is_campaign_completed(
            campaign_id
        ):

            update_campaign_status(

                campaign_id,

                "completed"
            )

    except Exception as e:

        update_recipient_status(

            recipient["work_email"],

            "failed",

            str(e)
        )

        logger.error(str(e))

    finally:

        mailer.disconnect()