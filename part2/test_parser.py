"""Модульні тести парсера (не потребують мережі)."""
import parser

SAMPLE = """Connecting to host 10.0.0.1, port 5201
[ ID] Interval           Transfer     Bitrate         Retr  Cwnd
[  5]   0.00-1.00   sec  3.91 MBytes  32.8 Mbits/sec    0    320 KBytes
[  5]   1.00-2.00   sec  1.20 GBytes  10.3 Gbits/sec    2   1.50 MBytes
- - - - - - - - - - - - - - - - - - - - - - - - -
[  5]   0.00-2.00   sec  1.21 GBytes  5.20 Gbits/sec    2             sender
[  5]   0.00-2.00   sec  1.21 GBytes  5.20 Gbits/sec                  receiver
"""


def test_parser_skips_summary_and_headers():
    assert len(parser.parser(SAMPLE)) == 2


def test_parser_first_interval_matches_methodical_example():
    assert parser.parser(SAMPLE)[0] == {
        "Interval": "0.00-1.00", "Transfer": 3.91, "Bitrate": 32.8, "Retr": 0.0, "Cwnd": 320.0}


def test_parser_converts_units():
    second = parser.parser(SAMPLE)[1]
    assert second["Transfer"] == 1228.8      # 1.20 GBytes -> MBytes
    assert second["Bitrate"] == 10300.0      # 10.3 Gbits/sec -> Mbits/sec
    assert second["Cwnd"] == 1536.0          # 1.50 MBytes -> KBytes


def test_parser_empty_output():
    assert parser.parser("") == []
