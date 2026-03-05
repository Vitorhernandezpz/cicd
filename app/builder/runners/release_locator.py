import os
from datetime import datetime as dt
from typing import Optional

from miscelaneous.logger import get_logger

logger = get_logger(__name__)


def locate_release_across_months(source_dir: str, target_release: str, months: int = 2) -> Optional[str]:
    """Busca um release específico no mês atual e em meses anteriores.

    Por padrão verifica o mês atual e o mês anterior (months=2).

    Resolve o problema de releases compiladas em mês anterior mas aprovadas em mês atual.
    Exemplo: Release 561.440 compilada em novembro, mas TRR aprovado em dezembro.

    Estrutura esperada:
      <source_dir>/<YYYY.MM>/<target_release>
    """

    current_date = dt.now()

    logger.info(
        f"Searching for release {target_release} in current and previous month(s)..."
    )

    if months <= 0:
        raise ValueError("months must be >= 1")

    for months_back in range(months):
        year_to_check = current_date.year
        month_to_check = current_date.month - months_back

        if month_to_check <= 0:
            month_to_check += 12
            year_to_check -= 1

        year_month = f"{year_to_check}.{month_to_check:02d}"
        candidate_path = os.path.join(source_dir, year_month, target_release)
        logger.info(f"Checking if exists: {candidate_path}")

        if os.path.exists(candidate_path):
            logger.info(
                f"Found release {target_release} in {year_month} ({candidate_path})"
            )
            return candidate_path

        logger.info(f"Not found in {year_month}")

    logger.error(
        f"Release {target_release} not found in the last {months} month(s) in {source_dir}"
    )
    return None
