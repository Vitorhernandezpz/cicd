import psutil
import re
from datetime import datetime
import logging

logging.basicConfig(level=logging.DEBUG,
                    format='%(asctime)s - %(levelname)s - %(message)s')

def is_cpu_usage_zero(process):
    try:
        cpu_usage = process.cpu_percent(interval=1)
        return cpu_usage == 0

    except (psutil.NoSuchProcess, psutil.AccessDenied):
        return False

def date_from_description(description):
    match = re.search(r'dateini:(\d{2}-\d{2}-\d{4})', description)
    if match:
        return match.group(1)
    return None

def different_date(date_str):
    current_date = datetime.now().strftime('%Y-%m-%d')
    return date_str != current_date

def kill_process():
    process_name = "PRScf.exe"

    for proc in psutil.process_iter(['pid', 'name']):
        if proc.info['name'] == process_name:
            try:
                exe_path = proc.exe()
                logging.info(f"Process {process_name} executable path: {exe_path}")

                dateini = date_from_description(exe_path)
                if dateini:
                    logging.info(f"Found dateini: {dateini}")
                    if different_date(dateini) and is_cpu_usage_zero(proc):
                        logging.info(f"Process {process_name} with PID {proc.info['pid']} has dateini different from today and CPU equal to zero. Forcing kill...")
                        proc.kill()

                        logging.info(
                            f"Process {process_name} with PID {proc.info['pid']} killed.")
                else:
                    logging.info("No dateini found in the description.")

            except psutil.NoSuchProcess:
                logging.info(f"Process {process_name} with PID {proc.info['pid']} no longer exists.")
            except psutil.AccessDenied:
                logging.error(f"Access denied when trying to read the process: {process_name}")
            except Exception as e:
                logging.error(f"Failed to kill the process: {e}")


