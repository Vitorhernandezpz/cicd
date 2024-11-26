import os
# import logger

env_path = ".env"
var_name = "BUILD_VERSION"

def increment_env_variable(env_file_path, variable_name):
    if not os.path.exists(env_file_path):
        raise FileNotFoundError(f"The file {env_file_path} does not exist.")

    with open(env_file_path, "r") as file:
        lines = file.readlines()

    updated_lines = []
    variable_found = False

    for line in lines:
        if line.startswith(f"{variable_name}="):
            key, value = line.strip().split("=", 1)
            try:
                new_value = int(value) + 1
            except ValueError:
                raise ValueError(f"The value of {variable_name} is not an integer.")

            updated_lines.append(f"{key}={new_value}\n")
            print(f"Build version incremented: {key} is now {new_value}")
            variable_found = True
        else:

            updated_lines.append(line)

    if not variable_found:
        raise KeyError(f"The variable {variable_name} was not found in the .env file.")

    with open(env_file_path, "w") as file:
        file.writelines(updated_lines)


increment_env_variable(env_path, var_name)