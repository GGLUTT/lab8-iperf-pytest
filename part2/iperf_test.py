"""Тест-кейси для iperf3: Transfer > 2 MBytes, Bitrate > 20 Mbits/sec."""
import parser

MIN_TRANSFER = 2    # MBytes
MIN_BITRATE = 20    # Mbits/sec


class TestSuite():

    def test_iperf3_client_connection(self, client):
        """Перевіряє пропускну здатність за виводом iperf3-клієнта.

        Спершу переконуємося, що клієнт не повернув помилку (stderr порожній),
        потім парсимо інтервали й перевіряємо Transfer та Bitrate кожного з них.
        :param client: фікстура клієнта (output, error)
        """
        output, error = client
        assert not error, f"iperf3 повернув помилку: {error}"

        intervals = parser.parser(output)
        assert intervals, "У виводі iperf3 не знайдено жодного інтервалу"

        for value in intervals:
            assert value["Transfer"] > MIN_TRANSFER, \
                f"Інтервал {value['Interval']}: Transfer {value['Transfer']} MBytes <= {MIN_TRANSFER}"
            assert value["Bitrate"] > MIN_BITRATE, \
                f"Інтервал {value['Interval']}: Bitrate {value['Bitrate']} Mbits/sec <= {MIN_BITRATE}"
