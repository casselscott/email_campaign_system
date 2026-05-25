import time
import random

from threading import Thread

from app.core.queue_manager import get_queue
from app.core.mailer import Mailer
from app.core.template_engine import render_template

from app.database.db import (

    update_recipient_status,

    update_campaign_counts,

    update_campaign_status,

    is_campaign_completed
)

from app.utils.logger import logger


BATCH_SIZE = 25

EMAIL_DELAY_MIN = 2
EMAIL_DELAY_MAX = 5

BATCH_DELAY = 120


class EmailWorker(Thread):

    def __init__(
        self,
        campaign_id,
        subject
    ):

        super().__init__()

        self.campaign_id = campaign_id

        self.subject = subject

    def run(self):

        queue = get_queue()

        mailer = Mailer()

        # -----------------------------------
        # CONNECT SMTP
        # -----------------------------------

        try:

            mailer.connect()

            logger.info(
                "SMTP Connected Successfully"
            )

        except Exception as e:

            logger.error(
                f"SMTP Connection Failed: "
                f"{str(e)}"
            )

            return

        # -----------------------------------
        # PROCESS QUEUE
        # -----------------------------------

        while not queue.empty():

            batch = []

            # Build Batch
            for _ in range(BATCH_SIZE):

                if queue.empty():
                    break

                batch.append(
                    queue.get()
                )

            logger.info(
                f"Processing Batch of "
                f"{len(batch)} Emails"
            )

            # -----------------------------------
            # SEND EMAILS
            # -----------------------------------

            for recipient in batch:

                try:

                    # Render Dynamic HTML
                    html_content = render_template(
                        "campaign.html",
                        recipient
                    )

                    # Send Email
                    mailer.send_email(

                        recipient["work_email"],

                        self.subject,

                        html_content
                    )

                    # Update Recipient Status
                    update_recipient_status(

                        recipient["work_email"],

                        "sent"
                    )

                    # Update Campaign Counts
                    update_campaign_counts(
                        self.campaign_id
                    )

                    logger.info(
                        f"Email Sent To: "
                        f"{recipient['work_email']}"
                    )

                    # Random Delay
                    delay = random.randint(

                        EMAIL_DELAY_MIN,

                        EMAIL_DELAY_MAX
                    )

                    time.sleep(delay)

                except Exception as e:

                    # Update Failed Recipient
                    update_recipient_status(

                        recipient["work_email"],

                        "failed",

                        str(e)
                    )

                    # Update Campaign Counts
                    update_campaign_counts(
                        self.campaign_id
                    )

                    logger.error(
                        f"Failed Sending To "
                        f"{recipient['work_email']} : "
                        f"{str(e)}"
                    )

            logger.info(
                "Batch Completed"
            )

            # -----------------------------------
            # CHECK CAMPAIGN COMPLETION
            # -----------------------------------

            if is_campaign_completed(
                self.campaign_id
            ):

                update_campaign_status(

                    self.campaign_id,

                    "completed"
                )

                logger.info(
                    f"Campaign "
                    f"{self.campaign_id} "
                    f"Completed Successfully"
                )

            # Delay Between Batches
            time.sleep(BATCH_DELAY)

        # -----------------------------------
        # DISCONNECT SMTP
        # -----------------------------------

        mailer.disconnect()

        logger.info(
            "SMTP Connection Closed"
        )