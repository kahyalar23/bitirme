#!/usr/bin/env python3
"""DWG -> bağımsız LibreDWG DXF -> A1 çok sayfalı inceleme PDF'i.

Kullanım: python scripts/onizleme_uret.py /path/to/dwg2dxf
PDF yardımcı önizlemedir; esas düzenlenebilir dosyalar DWG'dir.
"""
from pathlib import Path
import subprocess
import sys
import tempfile
import ezdxf
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

ROOT = Path(__file__).resolve().parents[1]
DWG = ROOT/'teslim'/'DWG'
PDF = ROOT/'teslim'/'A1_Onizleme_Taslak.pdf'


def main(binary):
    files=sorted(DWG.glob('*.dwg'))
    assert len(files)==9, '9 DWG bekleniyor.'
    info={'Title':'A1 dispozisyon ön çalışması — inceleme amaçlı',
          'Subject':'Kontrol edilmemiş şematik çizimler; uygulama için kullanılmaz',
          'Creator':'DWG → LibreDWG DXF → ezdxf görsel önizleme'}
    with tempfile.TemporaryDirectory(prefix='a1-preview-') as tmp, PdfPages(PDF,metadata=info) as pdf:
        for f in files:
            converted=Path(tmp)/(f.stem+'.dxf')
            subprocess.run([binary,'-y','-o',str(converted),str(f)],check=True,
                           stdout=subprocess.PIPE,stderr=subprocess.PIPE)
            d=ezdxf.readfile(converted)
            audit=d.audit()
            if audit.errors or audit.fixes:
                raise RuntimeError(f'{f.name}: DXF audit errors/fixes')
            layout=d.layout('Layout1')
            fig=plt.figure(figsize=(841/25.4,594/25.4),facecolor='white')
            ax=fig.add_axes([0,0,1,1]);ax.set_aspect('equal')
            Frontend(RenderContext(d),MatplotlibBackend(ax)).draw_layout(layout,finalize=True)
            ax.set_xlim(0,841);ax.set_ylim(0,594);ax.axis('off')
            fig.set_size_inches(841/25.4,594/25.4,forward=True)
            pdf.savefig(fig,facecolor='white');plt.close(fig)
            print(f.name, 'bağımsız dönüşüm ve DXF audit OK')
    print('Önizleme:',PDF)

if __name__ == '__main__':
    if len(sys.argv)!=2:
        raise SystemExit('Kullanım: python scripts/onizleme_uret.py /path/to/dwg2dxf')
    main(sys.argv[1])
