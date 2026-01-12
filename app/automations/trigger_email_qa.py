import os
import time
from dotenv import load_dotenv
import jenkins
import datetime
import psycopg2
import logging

logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')

load_dotenv()

DATABASE_URL = os.getenv("SQLALCHEMY_DATABASE_URI")
JENKINS_URL = os.getenv("URL_JENKINS")
JENKINS_PASS = os.getenv("TOKEN_JENKINS")
JENKINS_USER = os.getenv("USER_JENKINS")
JENKINS_JOB = os.getenv("JOB_NAME")


if not all([DATABASE_URL, JENKINS_URL, JENKINS_USER, JENKINS_PASS, JENKINS_JOB]):
    raise ValueError("Database or Jenkins environment variables not correctly defined.")


def get_db_connection():
    return psycopg2.connect(DATABASE_URL)


def check_approved_jobs():
    conn = get_db_connection()
    cursor = conn.cursor()

    query = """
        SELECT id, status
        FROM public.trrresults
        WHERE status IN ('Aprovado', 'Reprovado')
        AND created_at::date = CURRENT_DATE;
    """
    logging.info("Executing query for today")
    cursor.execute(query)
    jobs = cursor.fetchall()

    logging.info(f"Jobs found: {jobs}")

    cursor.close()
    conn.close()

    return jobs


def trigger_jenkins():
    try:
        server = jenkins.Jenkins(JENKINS_URL, username=JENKINS_USER, password=JENKINS_PASS)
        server.build_job(JENKINS_JOB)
        logging.info(f"Jenkins triggered successfully for job {JENKINS_JOB}")
    except Exception as e:
        logging.error(f"Error triggering Jenkins: {e}")

def monitor_jobs():
    return
    last_checked_date = None
    job_found = False
    attempt = 0

    while True:
        now = datetime.datetime.now()
        today = now.date()
        day_of_week = now.weekday()

        if day_of_week > 4:
            logging.warning(f"Today is weeknd ({now.strtime('%A')}), waintin until monday")
            time.sleep(60*60*24)
            continue


        if today != last_checked_date:
            logging.info(f"\n[{now}] New day started, checking jobs...")

            last_checked_date = today
            job_found = False


        if not job_found:
            if 8 <= now.hour < 20:
                approved_jobs = check_approved_jobs()
                attempt += 1
                if approved_jobs:
                    for job in approved_jobs:
                        job_id, status = job
                        if status == 'Aprovado':
                            logging.info(f"Job approved found: {job_id}. Triggering Jenkins...")
                            trigger_jenkins()
                            job_found = True
                            logging.info(f"Attempts made until approved job was found: {attempt}")
                            logging.info(f"Job approved found today. The loop will execute again tomorrow.")
                            break

                        elif status == 'Reprovado':
                            logging.info(f"Rejected job found: {job_id}. Considering the day as finished.")
                            job_found = True
                            logging.info(f"Attempts made until finding the rejected job: {attempt}")
                            logging.info(f"Rejected job found. The script will wait until tomorrow.")
                            break
                else:
                    logging.info("No approved jobs found for today.")
            else:
                logging.info("Outside of checking hours (08h-18h). Waiting...")

            time.sleep(1200)
        else:
            next_day = datetime.datetime(now.year, now.month, now.day) + datetime.timedelta(days=1)
            seconds_until_next_day = (next_day - now).total_seconds()
            logging.info(f"Waiting until {next_day}...")
            time.sleep(seconds_until_next_day)



if __name__ == "__main__":
    logging.info(f"[{datetime.datetime.now()}] Monitoring started...")
    monitor_jobs()
