import unittest
import json
from pathlib import Path

from pywl import realtime


def fetch_json_stub(content, status_code):
    def stub(url, params):
        return status_code, json.loads(content)

    return stub


class ParsingTestCase(unittest.TestCase):

    def setUp(self):
        data_dir = Path(__file__).parent / 'data'

        with open(data_dir / 'singlestation.json') as f:
            self.single_station_json = f.read()
        with open(data_dir / 'multistation.json') as f:
            self.multi_station_json = f.read()

    def testParsingSingleStation(self):
        realtime.fetch_json = fetch_json_stub(self.single_station_json, 200)
        d = realtime.Departures(0)

        d.refresh()

        self.assertEqual(1, len(d.keys()))
        self.assertIn('Karlsplatz', d.keys(), 'Stationname not found')
        self.assertEqual(22, len(d['Karlsplatz']['departures']), 'wrong departure count')

    def testParsingMultipleStations(self):
        realtime.fetch_json = fetch_json_stub(self.multi_station_json, 200)
        d = realtime.Departures(0)
        d.refresh()

        self.assertEqual(7, len(d.keys()))
        # stops missing in the local database are named by the API response
        stations = [
            'Erzherzog-Karl-Straße', 'Karlsplatz', 'Dr.-Karl-Renner-Ring', 'Karl-Meißl-Straße', 'Karl-Bekehrty-Straße',
            'Karl-Schwed-Gasse', 'Karl-Popper-Straße']
        self.assertCountEqual(stations, list(d.keys()))
        self.assertEqual(22, len(d['Karlsplatz']['departures']), 'wrong departure count')


if __name__ == '__main__':
    unittest.main(verbosity=2)
