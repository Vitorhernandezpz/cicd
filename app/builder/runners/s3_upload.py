import os
from pathlib import Path
from typing import Optional

import boto3
from botocore.exceptions import ClientError, NoCredentialsError

from botocore.config import Config
from botocore.exceptions import ClientError, NoCredentialsError

from miscelaneous.logger import get_logger
from builder.runners.release_locator import locate_release_across_months
from dotenv import load_dotenv

logger = get_logger(__name__)

_DEFAULT_RETRIES = {"max_attempts": 10, "mode": "standard"}


def _env(name: str, default: Optional[str] = None, required: bool = False) -> str:
    value = os.getenv(name, default)
    if required and (value is None or str(value).strip() == ""):
        raise RuntimeError(f"Variável obrigatória ausente: {name}")
    return "" if value is None else str(value)

def _load_local_env_if_needed():
    """
    Se estiver rodando fora do Jenkins e as variáveis AWS não existirem,
    tenta carregar .env automaticamente.
    """

    # Se já existe credencial no ambiente (ex: Jenkins), não faz nada
    if os.getenv("AWS_ACCESS_KEY_ID") and os.getenv("AWS_SECRET_ACCESS_KEY"):
        return

    # Tenta carregar .env
    env_path = Path(".env")
    if env_path.exists():
        load_dotenv(dotenv_path=env_path)
        logger.info("Variáveis carregadas do .env para execução local.")
        
def _validate_aws_identity() -> None:
    """
    Força autenticação logo no início.
    Requer permissão: sts:GetCallerIdentity
    """
    try:
        sts = boto3.client("sts")
        ident = sts.get_caller_identity()
        arn = ident.get("Arn", "<unknown>")
        acct = ident.get("Account", "<unknown>")
        logger.info(f"AWS autenticado. Account={acct} Arn={arn}")
    except NoCredentialsError:
        logger.error("Credenciais AWS não encontradas (AWS_ACCESS_KEY_ID/SECRET).")
        raise
    except ClientError as e:
        # Se você não tiver permissão no STS, vai cair aqui
        logger.error(f"Falha ao validar identidade via STS: {e}")
        raise

def _s3_client():
    _load_local_env_if_needed()
    _validate_aws_identity()
    region = os.getenv("AWS_DEFAULT_REGION") or os.getenv("AWS_REGION")
    config = Config(retries=_DEFAULT_RETRIES, connect_timeout=15, read_timeout=120)

    if region:
        return boto3.client("s3", region_name=region, config=config)
    return boto3.client("s3", config=config)


def upload_zips_from_directory_production_to_s3(full_release: str = '') -> None:
    """Upload de zips do DIRECTORY_PRODUCTION para S3.

    Env vars esperadas:
      - DIRECTORY_PRODUCTION (obrigatório)
      - RELEASE_VERSION (obrigatório)
      - BUILD_VERSION (obrigatório)
      - S3_BUCKET (obrigatório)
      - S3_PREFIX (opcional; default: 'build_production')
      - AWS_DEFAULT_REGION/AWS_REGION (opcional)

    As chaves no S3 ficam assim:
      s3://<bucket>/<prefix>/<full_release>/Vr<version>/<arquivo>.zip
    """
    source_dir = os.getenv("DIRECTORY_PRODUCTION")
    bucket = os.getenv("S3_BUCKET")
    prefix = (os.getenv("S3_PREFIX", "build_production") or "build_production").strip("/")

    if not source_dir or not bucket:
        logger.error("DIRECTORY_PRODUCTION ou S3_BUCKET não configurados no .env")
        return

    if not full_release:
        release_version = os.getenv("RELEASE_VERSION")
        build_version = os.getenv("BUILD_VERSION")
        if not release_version or not build_version:
            logger.error("RELEASE_VERSION e BUILD_VERSION não configurados no .env")
            return
        full_release = f"{release_version}.{build_version}"
        logger.info(f"Using release from .env: {full_release}")
    else:
        logger.info(f"Using release from parameter: {full_release}")

    logger.info("Uploading ZIP files from DIRECTORY_PRODUCTION to S3...")

    source_release = locate_release_across_months(source_dir, full_release)
    if not source_release or not os.path.exists(source_release):
        logger.warning(f"Source release in DIRECTORY_PRODUCTION not found: {source_release}")
        return

    s3 = _s3_client()
    failures = 0

    for root, _, files in os.walk(source_release):
        for file in files:
            if file.endswith('.zip') and "Vr" in file:
                version = file.split("Vr")[-1].split('.')[0]
                key = f"{prefix}/{full_release}/Vr{version}/{file}"
                source_zip_path = os.path.join(root, file)

                try:
                    s3.upload_file(source_zip_path, bucket, key)
                    logger.info(f"Uploaded: {source_zip_path} -> s3://{bucket}/{key}")
                except NoCredentialsError:
                    raise
                except ClientError as e:
                    failures += 1
                    logger.error(f"Falha ao enviar {file}: {e}")

    if failures:
        raise RuntimeError(f"Upload finalizado com falhas: {failures} arquivo(s) não enviado(s).")
