#!/usr/bin/env python3
"""Is a FLAT drawn arm one a person would really make? Exit 1 if any arm fails.
  ./run naturalcheck.py <film hands folder or its holds.py>     (films drawn like dinner-with-her-dad)
  ./run naturalcheck.py rows.json                               (any film, format in README)
  --only NAME   check the rows whose name holds NAME
  --full        search every depth for the palm figure (slower, for tuning)
  --json FILE   also write the results"""
import argparse
import concurrent.futures
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from armbody import flat, solve  # noqa: E402


def load(path):
    if path.endswith('.json'):
        return json.load(open(path))['rows']
    import film_rows
    return film_rows.rows(os.path.dirname(os.path.abspath(path)) if path.endswith('.py') else path)


def run(rows, only=None, full=False):
    """character lengths come from ALL rows, then the chosen rows are judged"""
    sizes = flat.lengths([r for r in rows if not r.get('upper') and not r.get('missing')], solve.FORE_RATIO)
    out, jobs = [], []
    for r in rows:
        if only and only not in r['name']:
            continue
        if r.get('missing'):
            out.append((r['name'], dict(ok=False, reasons=['NEVER CHECKED: this hand has a row in holds.py, but no drawing of it was found'],
                                        notes=[], instead=None, palm_deg=None)))
            continue
        upper, fore = (r['upper'], r['fore']) if r.get('upper') else sizes[r['who']]
        jobs.append((r, upper, fore, full))
    if len(jobs) < 4:
        return [(j[0]['name'], flat.check(*j)) for j in jobs] + out
    with concurrent.futures.ProcessPoolExecutor(5) as pool:          # arms do not depend on each other
        return [(j[0]['name'], res) for j, res in zip(jobs, pool.map(flat.check, *zip(*jobs)))] + out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('film')
    ap.add_argument('--only')
    ap.add_argument('--full', action='store_true')
    ap.add_argument('--json')
    a = ap.parse_args(argv)
    results = run(load(a.film), a.only, a.full)
    failed = 0
    for name, res in results:
        failed += not res['ok']
        print(f"{'PASS' if res['ok'] else 'FAIL'}  {name}" + (f"  (palm {res['palm_deg']})" if res['palm_deg'] is not None else ''))
        if res['palm_deg'] is None:
            print('        palm not checked: look at it yourself')
        for text in res['reasons']:
            print(f'        {text}')
        if res['instead']:
            print(f"        {res['instead']}")
        if not res['ok']:
            for text in res['notes']:
                print(f'        note: {text}')
    print(f'{len(results) - failed} pass, {failed} fail')
    if a.json:
        json.dump(dict(results), open(a.json, 'w'), indent=1)
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
