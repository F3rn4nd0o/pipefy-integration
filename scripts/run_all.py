import os
import subprocess
import sys
import time

from sqlalchemy import create_engine, text

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://postgres:postgres@localhost:5433/pefyteste",
)
TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql+psycopg://postgres:postgres@localhost:5434/pefyteste_test",
)


def run(command: list[str]) -> None:
    subprocess.run(command, check=True)


def wait_for_database(url: str, timeout_seconds: int = 30) -> None:
    engine = create_engine(url, future=True, pool_pre_ping=True)
    started = time.time()
    while True:
        try:
            with engine.connect() as connection:
                connection.execute(text("SELECT 1"))
            return
        except Exception:
            if time.time() - started > timeout_seconds:
                raise TimeoutError(f"Banco indisponivel em {url}")  # noqa: B904
            time.sleep(1)


def main() -> int:
    print("==> Instalando dependencias")
    run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])

    print("==> Subindo bancos PostgreSQL")
    run(["docker", "compose", "up", "-d", "postgres", "postgres_test"])

    print("==> Aguardando banco principal")
    wait_for_database(DATABASE_URL)
    print("==> Aguardando banco de testes")
    wait_for_database(TEST_DATABASE_URL)

    print("==> Aplicando migrations")
    run([sys.executable, "-m", "alembic", "upgrade", "head"])

    print("==> Executando testes")
    run([sys.executable, "-m", "pytest", "-q"])

    print("==> Fluxo concluido com sucesso")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
