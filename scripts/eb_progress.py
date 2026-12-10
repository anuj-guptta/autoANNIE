"""
eb_progress.py - Event-building progress plot (one bar per run)

Author       : Anuj Gupta
Last updated : 2026-12-10

Usage
-----
    python3 scripts/eb_progress.py runs.list
    runs.list : one run number per line (lines starting with '#' are ignored)

Output
------
    progress.pdf (replaced on each run) + a one-line summary printed to the terminal

What it shows
-------------
    Bar   : ProcessedData files in scratch / RAWData files in raw, per run
            green >= 98 %, yellow partial, grey not started
    Text  : processed/raw count, percentage, persistent flag
            T  = some files already in persistent (processed_EBV2/R<run>)
            TF = persistent has every raw part number (fully transferred)
    Title : total parts and runs done, with timestamp (gpvm local time, US Central)

Paths (edit if needed)
----------------------
    RAW, SCRATCH, PERSIST constants below

Requirements
------------
    Python 3, matplotlib (uses the non-interactive 'Agg' backend; no display needed)
"""

import os, sys
from datetime import datetime
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.weight': 'bold', 'axes.labelweight': 'bold', 'axes.titleweight': 'bold'})

RAW     = '/pnfs/annie/persistent/raw/raw/'
SCRATCH = '/pnfs/annie/scratch/users/anujgupt/FY25/'
PERSIST = '/pnfs/annie/persistent/processed/ANNIE_Production/FY25/processed_EBV2/'

def names(path, prefix):
    try:
        return {e.name for e in os.scandir(path) if e.name.startswith(prefix)}
    except FileNotFoundError:
        return set()

runs = [l.split()[0] for l in open(sys.argv[1]) if l.strip() and not l.startswith('#')]
raw  = [len(names(RAW + r, 'RAWData')) for r in runs]
done = [len(names(SCRATCH + r, 'ProcessedData')) for r in runs]

# T = some files in persistent, F = persistent has every raw part
flag = []
for r in runs:
    per   = {f.rsplit('p', 1)[-1] for f in names(PERSIST + 'R' + r, 'ProcessedData') if not f.endswith('.data')}
    raw_p = {f.rsplit('p', 1)[-1] for f in names(RAW + r, 'RAWData')}
    flag.append(('T' if per else '') + ('F' if per and per == raw_p else ''))

frac = [100 * d / max(n, 1) for d, n in zip(done, raw)]

color = ['#2e7d32' if f >= 98 else '#f9a825' if f > 0 else '#bdbdbd' for f in frac]
tot_d, tot_r = sum(done), sum(raw)

fig, ax = plt.subplots(figsize=(8, 1.5 + 0.18 * len(runs)))
y = range(len(runs))
ax.barh(y, [100] * len(runs), color='#eeeeee', height=0.5)
ax.barh(y, frac, color=color, height=0.5)
for i, (d, n) in enumerate(zip(done, raw)):
    ax.text(101, i, f'{d}/{n}', va='center', fontsize=6)
    ax.text(110, i, f'{frac[i]:.2f}%', va='center', fontsize=6)
    ax.text(118, i, flag[i], va='center', fontsize=6)

ax.set_yticks(list(y))
ax.set_yticklabels(runs, fontsize=6)
ax.invert_yaxis()
ax.set_xlim(0, 122)
ax.set_xticks([0, 20, 40, 60, 80, 100])
ax.tick_params(axis='x', labelsize=6)
ax.set_xlabel('Processed Percentage(%)', fontsize=7)
ax.set_ylabel('Run Number', fontsize=7)
n_done = sum(f >= 98 for f in frac)
ax.set_title(f'FY25 ANNIE Production, {datetime.now():%Y-%m-%d %H:%M}\n'
             f'{tot_d}/{tot_r} part files ({100 * tot_d / max(tot_r, 1):.0f}%), '
             f'{n_done}/{len(runs)} runs done', fontsize=8)
for s in ('top', 'right'):
    ax.spines[s].set_visible(False)
fig.tight_layout()

out = 'progress.pdf'
if os.path.exists(out):
    os.remove(out)
fig.savefig(out)
print(f'{tot_d}/{tot_r} parts ({100 * tot_d / max(tot_r, 1):.1f}%), {n_done}/{len(runs)} runs done -> {out}')
