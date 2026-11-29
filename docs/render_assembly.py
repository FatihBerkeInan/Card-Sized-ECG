"""Reproduce the assembled-board visual using KiCad 9's installed model library."""
from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]


def main():
    subprocess.run([sys.executable,str(ROOT/'docs/make_assembly_model.py')],check=True)
    cli=shutil.which('kicad-cli') or r'C:\Program Files\KiCad\9.0\bin\kicad-cli.exe'
    library=Path(os.environ.get('KICAD9_3DMODEL_DIR',r'C:\Program Files\KiCad\9.0\share\kicad\3dmodels'))
    board=ROOT/'hardware/ECG_Thumb_Card.kicad_pcb'
    text=board.read_text(encoding='utf-8').replace('${KICAD9_3DMODEL_DIR}',library.as_posix()).replace('${KIPRJMOD}',board.parent.as_posix())
    with tempfile.TemporaryDirectory(prefix='ecg_render_') as folder:
        work=Path(folder)
        rendered_board=work/'assembly.kicad_pcb';rendered_board.write_text(text,encoding='utf-8')
        env=os.environ.copy()
        for name,child in [('KICAD_CONFIG_HOME','config'),('KICAD_CACHE_HOME','cache')]:
            path=work/child;path.mkdir();env[name]=str(path)
        subprocess.run([cli,'pcb','render','--output',str(ROOT/'docs/figures/board-3d.png'),'--width','1800','--height','1100','--quality','high','--background','opaque','--floor','--perspective','--rotate','325,0,20','--zoom','.95',str(rendered_board)],env=env,check=True)


if __name__=='__main__':main()
