"""
summary.py - Check / copy / write run summaries (scratch vs persistent)

Author       : Anuj Gupta
Created      : 2026-11-29
Last updated : 2026-12-10

Usage (run from autoANNIE_production; uses lib/)
-----
    python3 scripts/summary.py status [runs...]   compare scratch, persistent and summary
    python3 scripts/summary.py copy   [runs...]   copy new files scratch -> persistent
    python3 scripts/summary.py write  [runs...]   write R<run>_summary.txt

    No runs given = all runs in persistent.

Status labels
-------------
    COPY NEEDED       scratch has more ProcessedData files than persistent
    WRITE SUMMARY     persistent matches scratch, no summary yet
    SUMMARY OUTDATED  summary count differs from files in persistent
    ok                everything matches

Notes
-----
    copy  : runs lib/copy_grid_output.sh (existing files are skipped, never overwritten)
    write : uses helper_script.missing_after_transfer (skips runs that already have a summary)
    Paths S, P, L, RAW below; run type is 'beam'.

Requirements
------------
    Python 3 (standard library only); autoANNIE lib/ (helper_script.py, copy_grid_output.sh)
"""

import os, re, sys, subprocess
sys.path.insert(0, 'lib')

S = '/pnfs/annie/scratch/users/anujgupt/FY25/'
P = '/pnfs/annie/persistent/processed/ANNIE_Production/FY25/processed_EBV2/'
L = '/pnfs/annie/persistent/processed/ANNIE_Production/FY25/LAPPD_EB_output/'
RAW = '/pnfs/annie/persistent/raw/raw/'


def count(path):
    if not os.path.isdir(path):
        return 0
    return sum(1 for f in os.listdir(path) if f.startswith('ProcessedData') and not f.endswith('.data'))


def status(runs):
    for r in runs:
        s, p = count(S + r), count(P + 'R' + r)
        f = P + 'R' + r + '/R' + r + '_summary.txt'
        n = None
        if os.path.exists(f):
            m = re.search(r'Number of processed files:\s*(\d+)', open(f).read())
            n = int(m.group(1)) if m else -1
        if s > p:          st = 'COPY NEEDED'
        elif n is None:    st = 'WRITE SUMMARY'
        elif n != p:       st = 'SUMMARY OUTDATED'
        else:              st = 'ok'
        print(f'{r:<6} scratch {s:4d}  persist {p:4d}  summary {"-" if n is None else n:>4}  {st}')


def copy_run(runs):
    for r in runs:
        print('==', r)
        subprocess.run(['sh', 'lib/copy_grid_output.sh', r, P, S, L, 'beam'])


def write_summary(runs):
    import helper_script as hs
    for r in runs:
        print('==', r)
        try:
            hs.missing_after_transfer(r, RAW, P, 'beam')
        except Exception as e:
            print('  skipped:', e)


cmd, runs = sys.argv[1], sys.argv[2:]
if not runs:
    runs = sorted(d[1:] for d in os.listdir(P) if d.startswith('R'))
{'status': status, 'copy': copy_run, 'write': write_summary}[cmd](runs)
