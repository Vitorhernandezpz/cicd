import os
import logging

logger = logging.getLogger(__name__)

env_file_path = '.env'
var_name = "BUILD_VERSION"

def increment_env_variable():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    abs_path = os.path.join(script_dir, env_file_path)
    logger.info(f"Usando arquivo .env em: {abs_path}")

    if not os.path.exists(abs_path):
        raise FileNotFoundError(f"O arquivo {abs_path} não foi encontrado.")

    # Lê as linhas do arquivo .env
    with open(abs_path, "r") as file:
        lines = file.readlines()

    updated_lines = []
    variable_found = False

    for line in lines:
        if line.startswith(f"{var_name}="):
            key, value = line.strip().split("=", 1)
            try:
                new_value = int(value) + 1
            except ValueError:
                raise ValueError(f"O valor de {var_name} não é um número inteiro.")

            updated_lines.append(f"{key}={new_value}\n")
            logger.info(f" {key} incrementado para {new_value}")
            variable_found = True
        else:
            updated_lines.append(line)

    if not variable_found:
        raise KeyError(f"A variável {var_name} não foi encontrada no arquivo .env.")

    with open(abs_path, "w") as file:
        file.writelines(updated_lines)

    logger.info(f" Variável {var_name} atualizada com sucesso.")