# Lab 8 — iperf3, Python subprocess, pytest

Liutyi Yevhenii, group IK-33.

- `part1/` — iperf3 client via `subprocess` and output parser (`python3 lab8_part1.py <server_ip> <bandwidth>`; the server is started manually with `iperf3 -s`).
- `part2/` — pytest framework: `conftest.py` (server fixture over ssh/paramiko, client fixture via subprocess), `parser.py`, `iperf_test.py`, `test_parser.py`.

Run: `pip install -U pytest paramiko`, set `IPERF_SERVER_IP`, `IPERF_SSH_USER`, `IPERF_SSH_PASSWORD`, optionally `IPERF_BANDWIDTH`, then `cd part2 && pytest -v`.
