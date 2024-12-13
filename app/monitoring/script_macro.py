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

def get_start_date_from_command_line(description):
    match = re.search(r'dateini:(\d{2}-\d{2}-\d{4})', description)
    if match:
        return match.group(1)
    return None

def different_date(date_str):
    current_date = datetime.now().strftime('%Y-%m-%d')
    return date_str != current_date

def kill_stucked_process():
    gko_process_name = "PrSCF"

    for proc in psutil.process_iter(['pid', 'name']):
        if gko_process_name.lower() in str(proc.info['name']).lower():
            try:
                cmdline = proc.cmdline()
                logging.info(f"Process {gko_process_name} executable path: {cmdline[0]}")

                dateini = get_start_date_from_command_line(cmdline)
                if dateini:
                    logging.info(f"Found dateini: {dateini}")
                    if different_date(dateini) and is_cpu_usage_zero(proc):
                        logging.info(f"Process {gko_process_name} with PID {proc.info['pid']} has dateini different from today and CPU equal to zero. Forcing kill...")
                        #proc.kill()

                        logging.info(
                            f"Process {gko_process_name} with PID {proc.info['pid']} killed.")
                else:
                    logging.info("No dateini found in the description.")

            except psutil.NoSuchProcess:
                logging.info(f"Process {gko_process_name} with PID {proc.info['pid']} no longer exists.")
            except psutil.AccessDenied:
                logging.error(f"Access denied when trying to read the process: {gko_process_name}")
            except Exception as e:
                logging.error(f"Failed to kill the process: {e}")


kill_stucked_process()