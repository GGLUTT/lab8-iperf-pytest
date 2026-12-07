"""Парсер виводу iperf3-клієнта (лабораторна робота №8, частина 1)."""
import re

# Рядок виводу з інтервальною статистикою, наприклад:
# [  5]   1.00-2.00   sec  3.91 MBytes  32.8 Mbits/sec    0    320 KBytes
REGEXP = re.compile(
    r"^\[\s*\d+\]\s+"
    r"(?P<interval>\d+\.\d+-\d+\.\d+)\s+sec\s+"
    r"(?P<transfer>\d+(?:\.\d+)?)\s+(?P<transfer_unit>[KMGT]?)Bytes\s+"
    r"(?P<bitrate>\d+(?:\.\d+)?)\s+(?P<bitrate_unit>[KMGT]?)bits/sec"
    r"(?:\s+(?P<retr>\d+)\s+(?P<cwnd>\d+(?:\.\d+)?)\s+(?P<cwnd_unit>[KMGT]?)Bytes)?",
    re.MULTILINE,
)

KEYS = ("Interval", "Transfer", "Bitrate", "Retr", "Cwnd")

# Множники для приведення до MBytes / Mbits/sec (у лабораторній 1024 для байтів, 1000 для бітів)
_BYTES = {"": 1 / 1024 ** 2, "K": 1 / 1024, "M": 1.0, "G": 1024.0, "T": 1024.0 ** 2}
_BITS = {"": 1e-6, "K": 1e-3, "M": 1.0, "G": 1e3, "T": 1e6}


def parser(output):
    """Розбирає вивід iperf3-клієнта.

    :param output: текстовий вивід iperf3 (stdout)
    :return: список словників
        {'Interval': '1.00-2.00', 'Transfer': MBytes, 'Bitrate': Mbits/sec,
         'Retr': int, 'Cwnd': KBytes}
    Підсумкові рядки (sender/receiver) пропускаються — беруться лише інтервали
    із сумарним проміжком, що містяться між двома секундами одного кроку (-i).
    """
    result = []
    for line in output.splitlines():
        if line.rstrip().endswith(("sender", "receiver")):
            continue  # підсумок за весь тест, не окремий інтервал
        m = REGEXP.match(line)
        if not m:
            continue
        cwnd = m.group("cwnd")
        result.append({
            "Interval": m.group("interval"),
            "Transfer": round(float(m.group("transfer")) * _BYTES[m.group("transfer_unit")], 2),
            "Bitrate": round(float(m.group("bitrate")) * _BITS[m.group("bitrate_unit")], 2),
            "Retr": float(m.group("retr")) if m.group("retr") is not None else 0.0,
            "Cwnd": round(float(cwnd) * _BYTES[m.group("cwnd_unit")] * 1024, 2) if cwnd else 0.0,
        })
    return result
