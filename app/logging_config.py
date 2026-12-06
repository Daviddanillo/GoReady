import logging
import sys


def configurar_logs(nivel: str) -> None:
    """Logs na saída padrão, que é onde o Docker lê."""
    logging.basicConfig(
        level=nivel,
        stream=sys.stdout,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
        force=True,
    )
