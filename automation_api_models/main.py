import start_stop_services as services
import start_stop_pool_aplication as iis
import copy_files as cf
import increment_dotenv as idt
import logging

logger = logging.getLogger(__name__)

def main():
    service_name = "SCF_WIN_SRV_Vr685_qa_hml"
    pool_name = "qa_hml"
    version = "685"

    logger.info(" ================== Alterando privilegios de ADM ===================")
    services.updateToAdmin()

    logger.info(f" ==================== Stop serviço {service_name} ===================")
    services.stop_service(service_name)

    logger.info(f" =================== Stop no pool {pool_name} ===================")
    iis.stop_iis_pool(pool_name)

    logger.info(f" =================== copiando arquivos para ambiente QA ===================")
    cf.copy_homologation_api(version)

    logger.info(f" ==================== Start serviço {service_name} ===================")
    services.start_service(service_name)

    logger.info(f" ==================== Start no pool {pool_name} ===================")
    iis.start_iis_pool(pool_name)

    logger.info(" =================== Incrementando +1 na variavel build ===================")
    idt.increment_env_variable()

if __name__ == "__main__":
    main()

