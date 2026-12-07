"""Лабораторна робота №8, частина 1.
Клієнт iperf3 на Python (subprocess) + парсер виводу.
Сервер піднімається вручну:  iperf3 -s

Запуск:  python3 lab8_part1.py [server_ip] [bandwidth]
"""
import subprocess
import sys

import parser

# IP-адреса iperf3-сервера (сервер запущено вручну в іншому терміналі)
server_ip = sys.argv[1] if len(sys.argv) > 1 else "127.0.0.1"
bandwidth = sys.argv[2] if len(sys.argv) > 2 else "30M"


def client(server_ip, bandwidth="30M", duration=5):
    """Підключає iperf3-клієнт до сервера за допомогою subprocess.Popen.

    :param server_ip: адреса сервера, до якого підключається клієнт
    :return: (stdout, stderr) команди
    """
    cmd = ["iperf3", "-4", "-c", server_ip, "-t", str(duration), "-i", "1", "-b", bandwidth]
    process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    output, error = process.communicate()
    # iperf3 пише помилки підключення у stdout, тому враховуємо код повернення
    if process.returncode != 0 and not error:
        error = output.strip()
    return output, error


if __name__ == "__main__":
    result, error = client(server_ip, bandwidth)
    if error:
        print(error)
        sys.exit(1)
    result_list = parser.parser(result)
    print("Усі інтервали:")
    for value in result_list:
        print("  ", value)
    print("\nІнтервали, де Transfer > 2 MBytes та Bitrate > 20 Mbits/sec:")
    for value in result_list:
        if value["Transfer"] > 2 and value["Bitrate"] > 20:
            print("  ", value)
