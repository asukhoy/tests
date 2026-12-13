import os
import shutil
import socket

# subprocess нужен только для запуска тестового Java-сервера.
import subprocess  # nosec B404
import time
import uuid
from pathlib import Path

import pytest
import requests

from ru.hse.client.Client import Client


def _wait_port(host: str, port: int, timeout_s: float = 10.0) -> None:
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        try:
            with socket.create_connection((host, port), timeout=0.3):
                return
        except OSError:
            time.sleep(0.1)
    raise RuntimeError(f"Server did not start on {host}:{port} within {timeout_s}s")


def _wait_ready(base_url: str, timeout_s: float = 10.0) -> None:
    """Ждёт, пока сервер начнёт обрабатывать маршруты API.

    Порт открывается раньше, чем регистрируются маршруты, и первый запрос
    мог получить 404. Поэтому опрашиваем /login, пока ответ не перестанет
    быть 404.
    """
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        try:
            response = requests.post(f"{base_url}/login", json={}, timeout=1)
            if response.status_code != 404:
                return
        except requests.RequestException:
            pass
        time.sleep(0.1)
    raise RuntimeError(f"Server API at {base_url} is not ready within {timeout_s}s")


def _unique_login(prefix: str) -> str:
    # uuid вместо randint(0, 2000): сервер хранит аккаунты между запусками,
    # и случайное число из маленького диапазона давало коллизии логинов.
    return f"{prefix}_{uuid.uuid4().hex[:12]}"


def _stop_server(process: subprocess.Popen) -> None:
    """Корректно останавливает сервер командой stop, иначе завершает процесс."""
    try:
        process.communicate("stop\n", timeout=5)
    except subprocess.TimeoutExpired:
        process.kill()
        process.communicate()


class TestServerClientSystem:
    @pytest.fixture(scope="module", autouse=True)
    def server_for_tests(self):
        server_url = os.getenv("SERVER_URL")
        if server_url:
            yield "external-server"
            return

        java = shutil.which("java")
        if java is None:
            raise RuntimeError("java is not installed: system tests need the server")

        project_root = Path(__file__).resolve().parents[4]
        server_dir = project_root / "server"
        jar_path = server_dir / "HomeTask04Java.jar"

        # Аргументы фиксированы (абсолютный путь к java и jar из репозитория),
        # shell не используется, внешнего ввода нет.
        process = subprocess.Popen(  # nosec B603
            [java, "-jar", jar_path.name],
            cwd=str(server_dir),
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            text=True,
        )
        try:
            _wait_port("127.0.0.1", 7000, timeout_s=12)
            _wait_ready("http://localhost:7000")
            yield "local-server"
        finally:
            _stop_server(process)

    def setup_method(self):
        self.client = Client(os.getenv("SERVER_URL", "http://localhost:7000"), None)

    def test_client_register_success(self):
        # arrange
        login = _unique_login("loginRegisterCorrect")

        # act
        account = self.client.register(login, "somePassword")

        # assert
        assert account is not None
        # Номер сессии 0 корректен (сервер выдаёт его первым), поэтому
        # проверяем наличие сессии, а не её "истинность".
        assert account.active_session is not None

        self.client.logout(account)

    def test_client_login_success(self):
        # arrange
        login = _unique_login("loginCorrectForRelogin")
        account = self.client.register(login, "somePassword")
        self.client.logout(account)

        # act
        account = self.client.login(login, "somePassword")

        # assert
        assert account is not None
        assert account.active_session is not None

        self.client.logout(account)
