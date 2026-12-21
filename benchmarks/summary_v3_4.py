"""Summarise the v3.4 timing CSVs: run count, median and sample standard deviation."""
import csv
from pathlib import Path
from statistics import median, stdev

HERE = Path(__file__).resolve().parent
PROFILES = ('sigma-v2', 'bulletproofs-v1', 'vxs-bp-exact-1')

def load(folder=HERE):
    out = {}
    for name, engine in (('python-v3_4.csv', 'python'), ('node-v3_4.csv', 'node')):
        with (folder / name).open() as f:
            for row in csv.DictReader(f):
                if row['stage'] == 'generators':
                    continue
                out.setdefault((engine, row['profile'], row['stage']), []).append(float(row['seconds']))
    return out

def cell(samples):
    if not samples: return '---'
    return '%.2f (%s)' % (median(samples), deviation(samples, 2))

def deviation(samples, digits):
    return f'{stdev(samples):.{digits}f}' if len(samples) > 1 else 'n/a'

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directory', type=Path, default=HERE, help='Directory containing the two v3.4 CSVs')
    data = load(parser.parse_args().directory)
    for (engine, profile, stage), s in sorted(data.items()):
        print('%-7s %-16s %-7s n=%d median=%.3f sd=%s min=%.3f max=%.3f' %
              (engine, profile, stage, len(s), median(s), deviation(s, 3), min(s), max(s)))
