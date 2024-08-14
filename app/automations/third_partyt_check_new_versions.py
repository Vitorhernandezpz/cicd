import requests
import logging

logging.basicConfig(
    format='%(asctime)s %(levelname)-8s %(message)s',
    level=logging.INFO,
    datefmt='%Y-%m-%d %H:%M:%S')

logger = logging.getLogger(__name__)

DBX_ORACLE_HISTORY_PAGE_URL="https://www.devart.com/dbx/oracle/revision_history.html"
DBX_ORACLE_HISTORY_PAGE_LAST_SIZE=23529

DBX_SQLSERVER_HISTORY_PAGE_URL="https://www.devart.com/dbx/sqlserver/revision_history.html"
DBX_SQLSERVER_HISTORY_PAGE_LAST_SIZE=24975

SECURE_BRIDGE_HISTORY_PAGE_URL="https://www.devart.com/sbridge/revision_history.html"
SECURE_BRIDGE_HISTORY_PAGE_LAST_SIZE=33324

NGINX_HISTORY_PAGE_URL="https://nginx.org/en/download.html"
NGINX_HISTORY_PAGE_LAST_SIZE=11098




def get_page_current_size(url, title)-> int:
    try:
        respose = requests.get(url)
        if respose.status_code != 200:
            logger.error(f'Devart {title} history page url not found: {url}')
            return 0
        return len(respose.text)
    
    except Exception as e:
        logger.error(f'Error on trying to get Devart {title} History page: {e}')
        return 0



def get_dbx_oracle_history_page_current_size()-> int:
    return get_page_current_size(DBX_ORACLE_HISTORY_PAGE_URL, "Dbx Oracle")
    
def get_dbx_sqlserver_history_page_current_size()-> int:
    return get_page_current_size(DBX_SQLSERVER_HISTORY_PAGE_URL, "Dbx SQL Server")

def get_secure_bridge_history_page_current_size()-> int:
    return get_page_current_size(SECURE_BRIDGE_HISTORY_PAGE_URL, "Secure Bridge")

def get_nginx_history_page_current_size()-> int:
    return get_page_current_size(NGINX_HISTORY_PAGE_URL, "Nginx")
    
    
    
def check_if_has_updates():
    logger.warning('Checking new version for DBX Oracle...')
    if DBX_ORACLE_HISTORY_PAGE_LAST_SIZE != get_dbx_oracle_history_page_current_size():
        raise AssertionError(f"The DBX Oracle history page has change for new version. Check it out on {DBX_ORACLE_HISTORY_PAGE_URL}")
    
    logger.warning('Checking new version for DBX SQL Server...')
    if DBX_SQLSERVER_HISTORY_PAGE_LAST_SIZE != get_dbx_sqlserver_history_page_current_size():
        raise AssertionError(f"The DBX SQL Server history page has change for new version. Check it out on {DBX_SQLSERVER_HISTORY_PAGE_URL}")
    
    logger.warning('Checking new version for Secure Bridge...')
    if SECURE_BRIDGE_HISTORY_PAGE_LAST_SIZE != get_secure_bridge_history_page_current_size():
        raise AssertionError(f"The Secure Bridge history page has change for new version. Check it out on {SECURE_BRIDGE_HISTORY_PAGE_URL}")
    
    logger.warning('Checking new version for Nginx...')
    if NGINX_HISTORY_PAGE_LAST_SIZE != get_nginx_history_page_current_size():
        raise AssertionError(f"The Nginx history page has change for new version. Check it out on {NGINX_HISTORY_PAGE_URL}")
 
   
if __name__ == "__main__":    
    check_if_has_updates()