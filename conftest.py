from functools import partial
from http.server import HTTPServer, SimpleHTTPRequestHandler
import os
from pathlib import Path
import shutil
import threading
from typing import Generator

from dotenv import load_dotenv
from playwright.sync_api import Page
import pytest

from pages.login_page import LoginPage
from pages.opportunities_page import OpportunitiesPage

# Carrega variáveis do arquivo .env na raiz do projeto
PROJECT_ROOT = Path(__file__).resolve().parent
load_dotenv(PROJECT_ROOT / ".env")


class _QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:
        pass  # Evita poluir o output do Pytest com logs HTTP


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args: dict) -> dict:
    """Usa o Google Chrome instalado caso o cache local do Playwright ainda não exista."""
    ms_cache = Path.home() / ".cache" / "ms-playwright"
    if not ms_cache.exists() and shutil.which("google-chrome"):
        return {**browser_type_launch_args, "channel": "chrome"}
    return browser_type_launch_args


@pytest.fixture(scope="session")
def mock_sf_url() -> Generator[str, None, None]:
    """Sobe o Mock do Salesforce Lightning em uma porta livre durante a suíte de testes."""
    mock_dir = PROJECT_ROOT / "mock_salesforce"
    handler = partial(_QuietHandler, directory=str(mock_dir))
    server = HTTPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]

    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    yield f"http://127.0.0.1:{port}/index.html"

    server.shutdown()
    server.server_close()


@pytest.fixture(scope="session")
def sf_credentials() -> tuple[str, str]:
    """Lê credenciais do .env — padrão corporativo para não commitar senhas no Git."""
    username = os.getenv("SF_USERNAME")
    password = os.getenv("SF_PASSWORD")
    assert username and password, (
        "Variáveis SF_USERNAME / SF_PASSWORD ausentes! "
        "Verifique se o arquivo .env existe na raiz do projeto."
    )
    return username, password


@pytest.fixture
def login_page(page: Page, mock_sf_url: str) -> LoginPage:
    po = LoginPage(page)
    po.navigate(mock_sf_url)
    return po


@pytest.fixture
def opp_page(
    login_page: LoginPage,
    sf_credentials: tuple[str, str],
    page: Page,
) -> OpportunitiesPage:
    """Fixture encadeada: já entrega a página de Opportunities autenticada!"""
    username, password = sf_credentials
    login_page.login(username, password)
    opportunities_po = OpportunitiesPage(page)
    opportunities_po.expect_loaded()
    return opportunities_po
