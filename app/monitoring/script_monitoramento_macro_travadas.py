import psutil
import re
from datetime import datetime, timedelta
import logging

logging.basicConfig(level=logging.DEBUG,
                    format='%(asctime)s - %(levelname)s - %(message)s')


def get_start_datetime_from_command_line(arguments):
    pattern = r"/dateini:(\d{2}/\d{2}/\d{4}) /horaini:\s?(\d{1,2}:\d{2}:\d{2}),\d{2}"
    match = re.search(pattern, arguments)

    if match:
        date_str = match.group(1)  # Data
        time_str = match.group(2) 
        datetime_obj = datetime.strptime(f"{date_str} {time_str}", "%d/%m/%Y %H:%M:%S")
        return datetime_obj
    return datetime.now()


def kill_stucked_process():
    HOURS_12 = 12
    gko_process_name = "PrSCF"

    for proc in psutil.process_iter(['pid', 'name']):
        if gko_process_name.lower() in str(proc.info['name']).lower():
            try:
                cmdline = proc.cmdline()
                arguments = ' '.join(cmdline[1:])
                datetime_ini = get_start_datetime_from_command_line(arguments)
                delta = datetime.now() - datetime_ini
                
                logging.info(f"Process {gko_process_name} executable path: {cmdline[0]}. Args: {arguments}")
                
                if delta > timedelta(hours=HOURS_12):
                    logging.info(f"Detected process ({proc.info['pid']}) with more than {HOURS_12}h of execution: {arguments}. Forcing kill...")
                    proc.kill()
                    logging.info(
                        f"Process {gko_process_name} with PID {proc.info['pid']} was killed.")

            except psutil.NoSuchProcess:
                logging.info(f"Process {gko_process_name} with PID {proc.info['pid']} no longer exists.")
            except psutil.AccessDenied:
                logging.error(f"Access denied when trying to read the process: {gko_process_name}")
            except Exception as e:
                logging.error(f"Failed to kill the process: {e}")


if __name__ == "__main__":
    kill_stucked_process()