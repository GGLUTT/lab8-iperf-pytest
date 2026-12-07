"""Фікстури pytest: iperf3-сервер (підняття по ssh через paramiko) і iperf3-клієнт (subprocess)."""
import os
import subprocess
import time

import paramiko
import pytest

# Дані сервера для підключення по ssh та підняття iperf3-сервера.
# Задаються змінними оточення; значення за замовчуванням — локальна перевірка.
server_ip = os.environ.get("IPERF_SERVER_IP", "127.0.0.1")
ssh_port = int(os.environ.get("IPERF_SSH_PORT", "22"))
username = os.environ.get("IPERF_SSH_USER", "")
password = os.environ.get("IPERF_SSH_PASSWORD", "")

# Параметри генерації трафіку (-b обмежує швидкість, щоб результат був відтворюваним)
BANDWIDTH = os.environ.get("IPERF_BANDWIDTH", "30M")
DURATION = os.environ.get("IPERF_DURATION", "5")


@pytest.fixture(scope="function")
def server():
    """Підключається до сервера по ssh (paramiko) і піднімає iperf3-сервер.

    Після відпрацювання тесту зупиняє iperf3 і закриває ssh-з'єднання.
    :return: повідомлення про помилку від сервера, якщо воно є (інакше порожній рядок)
    """
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(server_ip, port=ssh_port, username=username, password=password,
                timeout=10, look_for_keys=False, allow_agent=False)
    # -1: сервер обслужить одного клієнта й завершиться; -D не використовуємо, щоб бачити помилки
    stdin, stdout, stderr = ssh.exec_command("iperf3 -s -1 -4")
    time.sleep(1.5)  # даємо серверу час піднятися
    server_error = ""
    if stderr.channel.recv_stderr_ready():
        server_error = stderr.channel.recv_stderr(4096).decode(errors="replace").strip()
    try:
        yield server_error
    finally:
        # прибираємо можливий залишковий процес і закриваємо з'єднання
        ssh.exec_command("pkill -x iperf3")
        time.sleep(0.2)
        ssh.close()


@pytest.fixture(scope="function")
def client(server):
    """Підключає iperf3-клієнт до сервера через subprocess.

    :param server: фікстура сервера (помилка запуску сервера, якщо була)
    :return: (stdout, stderr) iperf3-клієнта для подальшого аналізу
    """
    cmd = ["iperf3", "-4", "-c", server_ip, "-t", DURATION, "-i", "1", "-b", BANDWIDTH]
    process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    output, error = process.communicate()
    if process.returncode != 0 and not error:
        # iperf3 пише повідомлення про невдале підключення у stdout
        error = output.strip()
    if server:
        error = (server + "\n" + error).strip()
    return output, error
