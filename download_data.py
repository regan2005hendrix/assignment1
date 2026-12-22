"""Fetch the public Cityflo inputs for local use; no dataset is committed."""
import csv
from pathlib import Path
from urllib.request import urlopen

ROOT = 'https://careers.cityflo.com/takehomes/ai-engineer/data/'
DEST = Path(__file__).parent / 'data'
FILES = {
    'trips.csv': {'trip_id', 'route', 'vehicle_series', 'scheduled_departure', 'scheduled_runtime_min', 'actual_arrival', 'tz_offset'},
    'schedule_v2.csv': {'route', 'revised_runtime_min', 'effective_date'},
}

def main():
    DEST.mkdir(exist_ok=True)
    for name, required in FILES.items():
        with urlopen(ROOT + name, timeout=30) as response:
            body = response.read()
        header = next(csv.reader(body.decode('utf-8-sig').splitlines()))
        if not required.issubset(header):
            raise ValueError(f'unexpected columns in {name}')
        (DEST / name).write_bytes(body)
        print(f'Fetched {name} ({len(body)} bytes)')

if __name__ == '__main__':
    main()
