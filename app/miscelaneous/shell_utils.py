import subprocess
from typing import Callable, Dict, Generator, Iterable, Optional, Union


Cmd = Union[str, Iterable[str]]


def execute_shell(
    cmd: Cmd,
    shell: bool = False,
    cwd: Optional[str] = None,
    env: Optional[Dict[str, str]] = None,
    on_start: Optional[Callable[[subprocess.Popen], None]] = None,
) -> Generator[str, None, None]:
    popen = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        universal_newlines=True,
        shell=shell,
        cwd=cwd,
        env=env,
    )

    if on_start is not None:
        try:
            on_start(popen)
        except Exception:
            pass

    assert popen.stdout is not None
    for stdout_line in iter(popen.stdout.readline, ""):
        yield stdout_line
    popen.stdout.close()
    return_code = popen.wait()
    if return_code:
        raise subprocess.CalledProcessError(return_code, cmd)