"""Plot saved reduced-order simulation results; does not run ngspice or hardware."""
from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent


def main():
    result = json.loads((ROOT/'results.json').read_text())
    cases = result['cases']
    requested = np.array([c['bpm'] for c in cases])
    detected = np.array([c['measured_bpm'] for c in cases])
    assert sum(c['matched'] for c in cases) == sum(c['truth'] for c in cases) == 209
    order = np.argsort(requested)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'svg.fonttype':'none'})
    fig, ax = plt.subplots(figsize=(9,4.8),layout='constrained')
    ax.axhline(0,color='#a7b2bd',linewidth=1)
    ax.scatter(requested[order],(detected-requested)[order],s=75,color='#087f8c',zorder=3)
    for c in cases:
        ax.annotate(f"{c['matched']}/{c['truth']} beats", (c['bpm'], c['measured_bpm']-c['bpm']),xytext=(0,12 if c['bpm'] not in [60,80,120] else -22),textcoords='offset points',ha='center',fontsize=9,color='#334155')
    ax.set(xlabel='Applied synthetic heart rate (BPM)',ylabel='Estimated minus applied rate (BPM)',ylim=(-.6,1.1),xticks=[45,60,75,90,120,150,180])
    ax.set_title('Selected synthetic ECG cases',loc='left',fontweight='bold',fontsize=17,pad=17)
    ax.grid(axis='y',alpha=.15)
    ax.spines[['top','right']].set_visible(False)
    fig.text(.99,.98,'209 / 209 in-window beats matched',ha='right',va='top',fontsize=10,color='#087f8c')
    dest=ROOT.parent/'docs/figures';dest.mkdir(parents=True,exist_ok=True)
    fig.savefig(dest/'rate-summary.svg')
    print('Saved rate summary from seven existing synthetic test cases.')


if __name__=='__main__':main()
