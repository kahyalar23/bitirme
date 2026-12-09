#!/usr/bin/env python3
"""A1 ön inceleme paftaları ve boş şablonu üret.

Veriler: kullanıcı tarafından verilen Paftalar_1.pdf, s. 2–17; ders notu.
Bu dosyalar hesap modeli veya tamamlanmış uygulama projesi değildir.
Model alanı mm birimindedir. Yerleşimlerde ölçekli görüntü pencereleri vardır.
"""
from __future__ import annotations

from math import atan2, degrees, hypot
from pathlib import Path
import textwrap
import ezdwg

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "teslim" / "DWG"
OUT.mkdir(parents=True, exist_ok=True)

# Kaynak s.2, 4-6: plan aksları; SA-1/SA-D başlangıçtır.
X_AXES = [("SA-1", 0), ("SA-2", 3650), ("SA-3", 7000), ("SA-4", 14000)]
Y_AXES = [("SA-D", 0), ("SA-C", 7000), ("SA-B", 14000), ("SA-A", 20000)]
BASE = 100_300
# Kaynak s.14-17, sayısal z = kot - 100.300. Bu sıfır, temel yüzü yorumu değildir.
MAIN = [105_600, 111_250, 116_050]
INTER = [102_950, 108_900, 113_850]
UPPER = [118_550, 121_050, 123_850, 127_450, 130_250, 132_850, 135_600]
ALL = sorted(MAIN + INTER + UPPER)
assert [x for _, x in X_AXES] == [0, 3650, 7000, 14000]
assert [y for _, y in Y_AXES] == [0, 7000, 14000, 20000]
assert 1225 + 1200 + 1225 == 3650
assert 2920 + 1160 + 2920 == 7000
assert 1215 + 1220 + 1215 == 3650

LAYERS = {
    "PAFTA": (7, 35),
    "ANTET": (7, 25),
    "AKS": (8, 13),
    "OLCU": (7, 13),
    "YAZI": (7, 18),
    "KOT": (7, 18),
    "KOLON": (7, 50),
    "KIRIS-ANA": (7, 50),
    "KIRIS-TALI": (7, 25),
    "CAPRAZ-IZDUSUM": (5, 25),
    "CAPRAZ-YATAY": (5, 25),
    "KONSOL": (7, 25),
    "EKIPMAN": (8, 18),
    "BOSLUK": (8, 18),
    "UYARI": (1, 35),
    "VIEWPORT": (8, 13),
}


def doc_new():
    d = ezdwg.new("AC1015")
    d.header.update(insunits=4, codepage=33, luprec=0)
    d.text_styles["Turkce"] = {"font": "Arial.ttf"}
    for name, (color, weight) in LAYERS.items():
        props = {"color_index": color, "lineweight": weight}
        # Pencere çerçevesi baskıda çıkmaz. İçerik görüntü penceresinde kalır.
        if name == "VIEWPORT":
            props["plot"] = False
        d.layers[name] = props
    # Yerleşim sözlüğü anahtarı ile gerçek yerleşim adı aynı kalsın.
    # Bu, dış CAD okuyucularında Layout1/A1 isim uyuşmazlığını önler.
    d.set_paper(841, 594, name="Layout1", margins=(0, 0, 0, 0))
    return d


def line(layout, a, b, layer="YAZI"):
    layout.add_line(a, b, layer=layer)


def rect(layout, x1, y1, x2, y2, layer="PAFTA"):
    line(layout, (x1, y1), (x2, y1), layer)
    line(layout, (x2, y1), (x2, y2), layer)
    line(layout, (x2, y2), (x1, y2), layer)
    line(layout, (x1, y2), (x1, y1), layer)


def text(layout, value, x, y, h=3.0, layer="YAZI", rot=0, center=False, width=1.0):
    kwargs = {"layer": layer, "style": "Turkce", "rotation": rot, "width": width}
    if center:
        kwargs.update(halign=1, align_point=(x, y))
    layout.add_text(value, (x, y), h, **kwargs)


def dashed(layout, a, b, layer="AKS", dash=600, gap=220):
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = hypot(dx, dy)
    if length <= 0:
        return
    ux, uy = dx / length, dy / length
    pos = 0.0
    while pos < length:
        end = min(length, pos + dash)
        line(layout, (a[0] + ux * pos, a[1] + uy * pos),
             (a[0] + ux * end, a[1] + uy * end), layer)
        pos += dash + gap


def circle(layout, x, y, radius, layer="AKS"):
    layout.add_circle((x, y), radius, layer=layer)


def balloon(layout, label, x, y, s):
    # 3.2 mm yarıçap, 2.5 mm baskı yazısı.
    circle(layout, x, y, 3.2 * s, "AKS")
    text(layout, label, x, y - 1.0*s, 2.5*s, "YAZI", center=True, width=.80)


def tick(layout, x, y, s):
    line(layout, (x-1.8*s, y-1.8*s), (x+1.8*s, y+1.8*s), "OLCU")


def dim_h(layout, coords, y_ref, y_dim, s, include_extensions=True):
    if include_extensions:
        for x in coords:
            line(layout, (x, y_ref), (x, y_dim-1.8*s), "OLCU")
    line(layout, (coords[0], y_dim), (coords[-1], y_dim), "OLCU")
    for x in coords:
        tick(layout, x, y_dim, s)
    for a, b in zip(coords, coords[1:]):
        text(layout, f"{b-a:.0f}", (a+b)/2, y_dim+1.5*s,
             2.5*s, "OLCU", center=True, width=.88)


def dim_v(layout, coords, x_ref, x_dim, s, include_extensions=True):
    if include_extensions:
        for y in coords:
            line(layout, (x_ref, y), (x_dim-1.8*s, y), "OLCU")
    line(layout, (x_dim, coords[0]), (x_dim, coords[-1]), "OLCU")
    for y in coords:
        tick(layout, x_dim, y, s)
    for a, b in zip(coords, coords[1:]):
        text(layout, f"{b-a:.0f}", x_dim-1.6*s, (a+b)/2,
             2.5*s, "OLCU", rot=90, center=True, width=.88)


def column_symbol(layout, x, y, size=1):
    # Kesit yönü için sembolik I. Dış boyut nominal 300x800 mm;
    # başlık/gövde kalınlığı ve ankraj geometrisi olarak kullanılmaz.
    w, h = 300*size, 800*size
    line(layout, (x, y-h/2), (x, y+h/2), "KOLON")
    line(layout, (x-w/2, y-h/2), (x+w/2, y-h/2), "KOLON")
    line(layout, (x-w/2, y+h/2), (x+w/2, y+h/2), "KOLON")


def plan_axes(layout, offset=0, scale=100, dims=True, tops=True):
    xs = [offset + x for _, x in X_AXES]
    ys = [y for _, y in Y_AXES]
    for name, x in X_AXES:
        x += offset
        dashed(layout, (x, -7*scale), (x, 20000+7*scale), "AKS", 6*scale, 2*scale)
        balloon(layout, name, x, -7*scale, scale)
        if tops:
            balloon(layout, name, x, 20000+7*scale, scale)
    for name, y in Y_AXES:
        dashed(layout, (offset-7*scale, y), (offset+14000+7*scale, y), "AKS", 6*scale, 2*scale)
        balloon(layout, name, offset-7*scale, y, scale)
        if tops:
            balloon(layout, name, offset+14000+7*scale, y, scale)
    if dims:
        # İç zincir ve toplam, çizgiler/yazılar bağımsızdır (associative DIM değil).
        dim_h(layout, xs, -10.2*scale, -15*scale, scale)
        dim_h(layout, [xs[0], xs[-1]], -19*scale, -24*scale, scale)
        dim_v(layout, ys, offset-10.2*scale, offset-15*scale, scale)
        dim_v(layout, [ys[0], ys[-1]], offset-19*scale, offset-24*scale, scale)


def beam(layout, a, b, layer="KIRIS-ANA"):
    line(layout, a, b, layer)


def draw_primary_plan(layout, offset, scale=100, mark_sample=False):
    plan_axes(layout, offset, scale)
    for _, y in Y_AXES:
        for (_, x1), (_, x2) in zip(X_AXES, X_AXES[1:]):
            beam(layout, (offset+x1, y), (offset+x2, y))
    for _, x in X_AXES:
        for (_, y1), (_, y2) in zip(Y_AXES, Y_AXES[1:]):
            beam(layout, (offset+x, y1), (offset+x, y2))
    for _, x in X_AXES:
        for _, y in Y_AXES:
            column_symbol(layout, offset+x, y)
    # Kaynak sf. 4-6: sadece aynı aks üzerindeki ana kirişler; tali eleman yok.
    for x1, x2, name in [(0,3650,"HEB340"), (3650,7000,"HEB400"), (7000,14000,"HEB400")]:
        text(layout, name, offset+(x1+x2)/2, 20000+1.8*scale,
             2.5*scale, "YAZI", center=True, width=.8)
    text(layout, "HEB600", offset+3.5*scale, 9900, 2.5*scale, "YAZI", rot=90, center=True, width=.8)
    if mark_sample:
        # Örnek bölgeyi yeni paftada vurgulayan kare; kiriş veya fiziksel boşluk değildir.
        for a,b in [((-130,13870),(3780,13870)),((3780,13870),(3780,20130)),
                    ((3780,20130),(-130,20130)),((-130,20130),(-130,13870))]:
            dashed(layout, (offset+a[0],a[1]), (offset+b[0],b[1]), "UYARI", 4*scale, 2*scale)
        text(layout, "P1", offset+600, 17700, 3.0*scale, "UYARI")


def draw_sample(layout, ox, oy=0, scale=50):
    # Kaynak sf.4, +105.600 planında SA-1–SA-2 / SA-B–SA-A bölgesi.
    x0, x1 = ox, ox+3650
    y0, y1 = oy, oy+6000
    for x, name in [(x0,"SA-1"),(x1,"SA-2")]:
        dashed(layout,(x,y0-8*scale),(x,y1+8*scale),"AKS",6*scale,2*scale)
        balloon(layout,name,x,y0-7*scale,scale)
        balloon(layout,name,x,y1+7*scale,scale)
    for y, name in [(y0,"SA-B"),(y1,"SA-A")]:
        dashed(layout,(x0-8*scale,y),(x1+8*scale,y),"AKS",6*scale,2*scale)
        balloon(layout,name,x0-7*scale,y,scale)
        balloon(layout,name,x1+7*scale,y,scale)
    for yy in (y0,y1): beam(layout,(x0,yy),(x1,yy))
    for xx in (x0,x1): beam(layout,(xx,y0),(xx,y1))
    for yy in [y0+1500,y0+3000,y0+4500]:
        beam(layout,(x0,yy),(x1,yy),"KIRIS-TALI")
        text(layout,"HEB300",ox+1825,yy+1.8*scale,2.5*scale,"YAZI",center=True,width=.8)
    for xx in (ox+1215,ox+2435):
        beam(layout,(xx,y0),(xx,y1),"KIRIS-TALI")
    text(layout,"IPE200", ox+1215+2*scale,oy+3100,2.5*scale,"YAZI",rot=90,center=True,width=.8)
    text(layout,"IPE200", ox+2435+2*scale,oy+3100,2.5*scale,"YAZI",rot=90,center=True,width=.8)
    # 4 adet her iki yanda L100x10; bağlantı detayı değil, plandaki konum.
    for i in range(4):
        low, high = oy+1500*i, oy+1500*(i+1)
        if i % 2 == 0:
            left=((x0,low),(ox+1215,high)); right=((x1,low),(ox+2435,high))
        else:
            left=((ox+1215,low),(x0,high)); right=((ox+2435,low),(x1,high))
        line(layout,*left,"CAPRAZ-YATAY"); line(layout,*right,"CAPRAZ-YATAY")
    for xx in (x0,x1):
        for yy in (y0,y1): column_symbol(layout,xx,yy)
    dim_h(layout,[x0,ox+1215,ox+2435,x1],y0-10*scale,y0-15*scale,scale)
    dim_h(layout,[x0,x1],y0-19*scale,y0-24*scale,scale)
    dim_v(layout,[y0,y0+1500,y0+3000,y0+4500,y1],x0-10*scale,x0-15*scale,scale)
    dim_v(layout,[y0,y1],x0-19*scale,x0-24*scale,scale)


def level_label(layout, x, y, level, scale=100):
    value = f"+{level // 1000}.{level % 1000:03d}"
    if level == BASE:
        value += " *"
    text(layout, value, x-43*scale, y-1.0*scale, 2.5*scale, "KOT", width=.85)
    line(layout,(x-15*scale,y),(x-1*scale,y),"KOT")


def draw_elev_xy(layout, ox, axis, high, scale=100):
    # SA-A...D görünüşlerinin ana çerçeveleri; detay/bağlantı analitik olarak çözülmemiştir.
    ys = [n for n in ALL if n <= high]
    for name, x in X_AXES:
        x += ox
        maxz = high-BASE if name in ("SA-1","SA-2") else 116_050-BASE
        beam(layout,(x,0),(x,maxz),"KOLON")
        dashed(layout,(x,-10*scale),(x,-4*scale),"AKS",4*scale,2*scale)
        balloon(layout,name,x,-10*scale,scale)
    for lev in ys:
        z = lev - BASE
        beam(layout,(ox,z),(ox+3650,z))
        text(layout,"HEB340",ox+1825,z+1.9*scale,2.5*scale,"YAZI",center=True,width=.78)
        if lev in MAIN:
            for x1,x2 in ((3650,7000),(7000,14000)):
                beam(layout,(ox+x1,z),(ox+x2,z))
                text(layout,"HEB400",ox+(x1+x2)/2,z+1.9*scale,2.5*scale,
                     "YAZI",center=True,width=.78)
    # Çaprazlar gerçek birleşim düğümü değil, yatay konumu okunabilen izdüşüm şemasıdır.
    bounds = [BASE] + ys
    for low, highlev in zip(bounds, bounds[1:]):
        z0, z1 = low-BASE, highlev-BASE
        dashed(layout,(ox,z0),(ox+1225,z1),"CAPRAZ-IZDUSUM",4*scale,1.4*scale)
        dashed(layout,(ox+3650,z0),(ox+2425,z1),"CAPRAZ-IZDUSUM",4*scale,1.4*scale)
    for low, highlev in zip([BASE]+MAIN[:-1], MAIN):
        z0,z1=low-BASE,highlev-BASE
        dashed(layout,(ox+7000,z0),(ox+9920,z1),"CAPRAZ-IZDUSUM",4*scale,1.4*scale)
        dashed(layout,(ox+14000,z0),(ox+11080,z1),"CAPRAZ-IZDUSUM",4*scale,1.4*scale)
    # Kesit etiketleri bölgeyi belirtir; kolon ekinin kesin konumu verilmiş değildir.
    text(layout,"HEB800 (F)",ox+7000+3*scale,3500,2.5*scale,"YAZI",rot=90,center=True,width=.78)
    if high > 116_050:
        text(layout,"HEB700 (F)",ox+3*scale,(116_050+high)/2-BASE,
             2.5*scale,"YAZI",rot=90,center=True,width=.78)
    for lev in [BASE]+ys:
        level_label(layout,ox,lev-BASE,lev,scale)
    dim_h(layout,[ox+x for _,x in X_AXES],-15*scale,-21*scale,scale)
    dim_h(layout,[ox,ox+14000],-25*scale,-31*scale,scale)
    text(layout, f"{axis} AKS GÖRÜNÜŞÜ",ox+7000,-39*scale,3.5*scale,
         "YAZI",center=True,width=.9)


def draw_elev_y(layout, ox, axis, tower, scale=100):
    # SA-1 / SA-2 veya SA-3 / SA-4, yatay koordinat SA-D -> SA-A.
    for name,x in Y_AXES:
        if tower and name in ("SA-D","SA-C"):
            maxlev=135_600
        elif tower and name == "SA-B":
            maxlev=130_250
        else:
            maxlev=116_050
        beam(layout,(ox+x,0),(ox+x,maxlev-BASE),"KOLON")
        balloon(layout,name,ox+x,-10*scale,scale)
    # +102.950, +108.900, +113.850 yalnız SA-1 / SA-2 üzerinde.
    for lev in sorted(MAIN+(INTER if tower else [])):
        z=lev-BASE
        profile = "HEB400" if lev in INTER else "HEB600"
        for (_,x1),(_,x2) in zip(Y_AXES,Y_AXES[1:]):
            beam(layout,(ox+x1,z),(ox+x2,z))
            text(layout,profile,ox+(x1+x2)/2,z+1.8*scale,2.5*scale,
                 "YAZI",center=True,width=.78)
    if tower:
        for lev in UPPER:
            z=lev-BASE
            spans=[(0,7000)] + ([(7000,14000)] if lev <= 130_250 else [])
            for x1,x2 in spans:
                beam(layout,(ox+x1,z),(ox+x2,z))
                text(layout,"HEB450",ox+(x1+x2)/2,z+1.8*scale,2.5*scale,
                     "YAZI",center=True,width=.78)
    text(layout,"HEB800 (F)",ox+20000+3*scale,3500,2.5*scale,"YAZI",rot=90,center=True,width=.78)
    if tower:
        text(layout,"HEB700 (F)",ox+3*scale,25000,2.5*scale,"YAZI",rot=90,center=True,width=.78)
    levs = [BASE]+sorted(MAIN+(INTER+UPPER if tower else []))
    for lev in levs:
        level_label(layout,ox,lev-BASE,lev,scale)
    dim_h(layout,[ox+x for _,x in Y_AXES],-15*scale,-21*scale,scale)
    dim_h(layout,[ox,ox+20000],-25*scale,-31*scale,scale)
    text(layout, f"{axis} AKS GÖRÜNÜŞÜ",ox+10000,-39*scale,3.5*scale,
         "YAZI",center=True,width=.9)


def draw_strip(layout, ox, ymax, longitudinal, scale=100):
    # Tek katlı, yalnız aks üzeri ana kiriş çizgileri.
    active_y = [(name,y) for name,y in Y_AXES if y<=ymax]
    for name,x in X_AXES[:2]:
        x += ox
        dashed(layout,(x,-7*scale),(x,ymax+7*scale),"AKS",6*scale,2*scale)
        balloon(layout,name,x,-7*scale,scale)
        balloon(layout,name,x,ymax+7*scale,scale)
    for name,y in active_y:
        dashed(layout,(ox-7*scale,y),(ox+3650+7*scale,y),"AKS",6*scale,2*scale)
        balloon(layout,name,ox-7*scale,y,scale)
        beam(layout,(ox,y),(ox+3650,y))
        for x in (ox,ox+3650): column_symbol(layout,x,y)
    for x in (ox,ox+3650):
        beam(layout,(x,0),(x,ymax))
    dim_h(layout,[ox,ox+3650],-10*scale,-15*scale,scale)
    dim_v(layout,[y for _,y in active_y],ox-10*scale,ox-15*scale,scale)
    dim_v(layout,[0,ymax],ox-19*scale,ox-24*scale,scale)
    text(layout,longitudinal,ox+2*scale,ymax/2,2.5*scale,"YAZI",rot=90,center=True,width=.78)
    text(layout,"HEB340",ox+1825,ymax+1.8*scale,2.5*scale,"YAZI",center=True,width=.78)


def paper_base(d, number="", title="", sources="", scale_text="", blank=False):
    p=d.paperspace()
    rect(p,20,10,831,584,"PAFTA")   # A1: sol 20, diğer 10 mm.
    line(p,(20,562),(831,562),"PAFTA")
    line(p,(651,10),(651,562),"PAFTA")
    if blank:
        text(p,"A1 YATAY  /  BOŞ DİSPOZİSYON ŞABLONU",27,570,4.5,"PAFTA",width=.9)
        text(p,"GENEL NOTLAR",658,550,3.5,"ANTET")
        line(p,(657,544),(825,544),"ANTET")
        text(p,"REVİZYONLAR",658,165,3.5,"ANTET")
        line(p,(657,160),(825,160),"ANTET")
        for yy in (148,136,124,112): line(p,(657,yy),(825,yy),"ANTET")
        for xx in (680,712,790): line(p,(xx,112),(xx,160),"ANTET")
        for xx, label in [(660,"NO"),(684,"TARİH"),(716,"AÇIKLAMA"),(793,"KONTROL")]:
            text(p,label,xx,153,2.5,"ANTET",width=.85)
    else:
        text(p,f"{number}  /  {title}",27,570,4.5,"PAFTA",width=.9)
        text(p,"ÖN ÇALIŞMA  •  KONTROLSÜZ  •  UYGULAMADA KULLANILMAZ",365,570,3.1,"UYARI",width=.9)
    # 180 mm genişlikte antet. Kullanıcı bilgileri boş bırakılır.
    rect(p,651,10,831,104,"ANTET")
    for yy in (88,70,53,38,23): line(p,(651,yy),(831,yy),"ANTET")
    for xx,y1,y2 in [(711,53,70),(767,53,70),(741,38,53),(711,23,38),(771,23,38)]:
        line(p,(xx,y1),(xx,y2),"ANTET")
    text(p,"PROJE",655,99,2.5,"ANTET")
    text(p,"PAFTA ADI",655,83,2.5,"ANTET")
    text(p,"PAFTA NO",655,65,2.5,"ANTET")
    text(p,"ÖLÇEK",715,65,2.5,"ANTET")
    text(p,"BOYUT",771,65,2.5,"ANTET")
    text(p,"HAZIRLAYAN",655,48,2.5,"ANTET")
    text(p,"KONTROL EDEN",745,48,2.5,"ANTET")
    text(p,"TARİH",655,33,2.5,"ANTET")
    text(p,"REVİZYON",715,33,2.5,"ANTET")
    text(p,"DURUM",775,33,2.5,"ANTET")
    text(p,"KAYNAK / AÇIKLAMA",655,18,2.5,"ANTET")
    if not blank:
        text(p,"ÇELİK PROSES KULESİ",655,91,3.4,"ANTET",width=.85)
        text(p,title,655,74,3.0,"ANTET",width=.80)
        text(p,number,655,56,3.2,"ANTET")
        text(p,scale_text,715,56,3.0,"ANTET",width=.85)
        text(p,"A1",775,56,3.0,"ANTET")
        text(p,"09.12.2026",655,26,2.6,"ANTET",width=.85)
        text(p,"ÖN-0",715,26,2.8,"ANTET")
        text(p,"TASLAK",775,26,2.8,"UYARI")
        text(p,sources,655,12.5,2.5,"ANTET",width=.82)
    return p


def notes(p, blocks):
    x,y = 658,552
    text(p,"NOTLAR / KONTROL",x,y,3.5,"ANTET")
    line(p,(658,548),(824,548),"ANTET")
    y=540
    for heading, content in blocks:
        text(p,heading,x,y,3.0,"UYARI" if heading.startswith("ÖNEMLİ") else "ANTET")
        y-=6
        for para in content:
            for piece in textwrap.wrap(para,width=53,break_long_words=False,break_on_hyphens=False):
                text(p,piece,x,y,2.65,"YAZI",width=.88)
                y-=4.3
            y-=1.5
        y-=4
    if y < 111:
        raise ValueError(f"notlar antete taştı: y={y:.1f}")


def north(p,x,y,size=12):
    # Kaynak planlardaki kuzey yönü +Y'dir.
    line(p,(x,y),(x,y+size),"YAZI")
    line(p,(x,y+size),(x-2.2,y+size-4),"YAZI")
    line(p,(x,y+size),(x+2.2,y+size-4),"YAZI")
    text(p,"K",x,y+size+1.5,3,"YAZI",center=True)


def viewport(p,cx,cy,w,h,vx,vy,scale):
    p.add_viewport((cx,cy),w,h,view_center=(vx,vy),view_height=h*scale,layer="VIEWPORT")


def save(d, file):
    target=OUT/file
    result=d.save(target)
    if result.skipped_entities or result.diagnostics:
        raise RuntimeError(f"DWG yazma kaybı: {result}")
    print(file, "entities",result.written_entities,"bytes",target.stat().st_size)


def sheet_template():
    d=doc_new(); paper_base(d,blank=True); save(d,"00_A1_Bos_Sablon.dwg")


def sheet_d01():
    d=doc_new(); m=d.modelspace(); s=50
    plan_axes(m,0,s)
    for _, x in X_AXES:
        for _, y in Y_AXES:
            column_symbol(m,x,y)
    p=paper_base(d,"D-01","AKS VE KOLON YERLEŞİMİ","Kaynak: PDF s.2", "1:50")
    viewport(p,319,286,570,500,7000,10000,50)
    north(p,603,500,14)
    text(p,"ANA AKS KESİŞİMLERİNDE KOLONLAR  /  1:50",42,36,3.5,"YAZI")
    notes(p,[
        ("ÖNEMLİ — TABAN KOTU",[
            "Kaynak s.2, +100.300 kotunu B.O.BP (taban plakası altı) olarak yazıyor.",
            "Kaynak s.14–17 aynı sayıyı T.O.BP (taban plakası üstü) olarak yazıyor.",
            "Üst/alt yüz ve plaka kalınlığı teyit edilmeden kot tanımlamayın."]),
        ("GÖSTERİLEN",[
            "SA-1/SA-D orijin; +X doğu, +Y kuzey. Aks aralıkları mm'dir.",
            "Ana 16 kolon HEB800 (F): kaynak s.2. I işareti yalnız gövde yönü sembolüdür.",
            "Sembol, gerçek kesit geometrisi veya taban plakası değildir."]),
        ("EKSİK / KONTROL",[
            "Ankraj, taban plakası, mesnet tipi ve uç serbestlikleri belirlenmedi.",
            "Yardımcı kolonlar ve merdiven bu şemada gösterilmemiştir.",
            "Yapısal analiz veya uygulama için kullanmayın."]),
    ])
    save(d,"D01_Aks_Kolon.dwg")


def sheet_d02():
    d=doc_new(); m=d.modelspace()
    for off in (0,30000,60000): draw_primary_plan(m,off,100,off==0)
    draw_sample(m,100000,0,50)
    p=paper_base(d,"D-02","ANA KAT AKS KİRİŞLERİ VE P1","Kaynak: PDF s.4–6", "1:100 / 1:50")
    for cx,off,cap in [(125,0,"T.O.S. +105.600"),(325,30000,"T.O.S. +111.250"),(525,60000,"T.O.S. +116.050")]:
        viewport(p,cx,410,198,260,off+7000,10000,100)
        text(p,cap,cx,275,3.3,"YAZI",center=True)
        north(p,cx+82,520,8)
    viewport(p,125,142,190,180,101825,3000,50)
    text(p,"P1 / +105.600  /  SA-1–2 ve SA-B–A",30,43,3.0,"YAZI")
    text(p,"P1: KAYNAK SF.4'TEN SEÇİLİ ALT SİSTEM",244,230,3.7,"YAZI")
    line(p,(244,225),(630,225),"ANTET")
    for y,t in [
        (216,"Kenar kirişleri: HEB340 (1–2) ve HEB600 (A–B)."),
        (208,"Tali kirişler: HEB300; ızgara taşıyıcıları: IPE200."),
        (200,"Mavi çizgiler: kaynakta gösterilen L100x10 yatay çaprazlar."),
        (190,"Planda IPE200 aralıkları: 1215 / 1220 / 1215 mm."),
        (182,"Bu ölçü, düşey çapraz izdüşümündeki 1225 / 1200 / 1225"),
        (174,"ölçüsünden farklıdır; birbiri yerine kullanılmamalıdır."),
        (160,"ÜSTTEKİ ÜÇ PLAN YALNIZ ANA AKS KİRİŞLERİNİ GÖSTERİR."),
        (152,"Tali kirişler, çaprazlar, boşluklar ve konsollar genelde yoktur."),
        (144,"P1 yalnız belirtilen bölgeye aittir; diğer katlara genellenmez."),
    ]: text(p,t,244,y,2.8,"UYARI" if y in (160,152) else "YAZI",width=.9)
    notes(p,[
        ("ÖNEMLİ — KAPSAM",[
            "Üç plan tam kat planı değildir: sadece ana aks üzerindeki kirişler ve kolon izleri çizildi. I işaretleri semboliktir.",
            "P1, yalnız +105.600 planında gösterilen tek bir bölgenin yeniden çizimidir.",
            "Planlar model alanında sunum için ayrı konumlardadır; ortak 3B koordinat modeli değildir."]),
        ("KOT VE KESİT",[
            "T.O.S.: çelik üst yüzü kotu. Kaynak kat planları s.4, 5 ve 6'dır.",
            "1–2 aksı HEB340; 2–3 ve 3–4 aksları HEB400; boyuna ana kirişler HEB600 olarak okunmuştur.",
            "(F)/(FP) ekleri kaynakta yer alır; detay ve anlamları ayrıca doğrulanmalıdır."]),
        ("KONTROL",[
            "Kat planlarındaki ekipman açıklıkları, tali elemanlar, kat çaprazları ve konsollar kaynakla tamamlanmalıdır.",
            "+100.300 için s.2 ile s.14–17 üst/alt taban plakası çelişkilidir.",
            "Bu şema 3B analiz modeli ve uygulama paftası değildir."]),
    ])
    save(d,"D02_Ana_Katlar.dwg")


def transverse_notes(p, sources, axes):
    notes(p,[
        ("ÖNEMLİ — BAĞLANTI",[
            "Kesikli çaprazlar yalnızca görünüş/izdüşüm şemasıdır; uçlar fiziksel bağlantı kotu değildir.",
            "T.O.S. kiriş üstüdür. Guse, bulon, kaynak, gerçek uç ofseti ve birleşim tipi belirlenmedi."]),
        ("OKUNAN AÇIKLIKLAR",[
            "SA-1–SA-2: HEB300 çapraz; yatay izdüşüm 1225 / 1200 / 1225 = 3650 mm.",
            "SA-3–SA-4: HEB340 çapraz; 2920 / 1160 / 2920 = 7000 mm.",
            "Ana kiriş etiketleri kaynak görünüşlerdeki profil isimleridir.",
            "Alt kolonlar HEB800 (F); üst kulede HEB700 (F). Kolon ek kotu kontrol edilmelidir."]),
        ("SINIRLAR",[
            f"Kaynak görünüş: {sources}; burada {axes} aksları yeniden çizildi.",
            "Merdivenler, konsollar, ekipman mesnetleri ve tüm birleşim detayları gösterilmedi.",
            "+100.300 için s.2 B.O.BP, s.14–17 T.O.BP demektedir; kot referansını doğrulayın.",
            "Görünüşler sunum için yan yana 2B çizilidir; 3B analiz modeli değildir.",
            "Mesnet ve uç serbestliği atanmadı. Analiz/imalat için kullanmayın."]),
    ])


def sheet_d03():
    d=doc_new();m=d.modelspace()
    draw_elev_xy(m,0,"SA-D",135_600); draw_elev_xy(m,26000,"SA-C",135_600)
    p=paper_base(d,"D-03","SA-D VE SA-C AKS GÖRÜNÜŞLERİ","Kaynak: PDF s.14–15", "1:100")
    viewport(p,329,292,610,500,17500,15500,100)
    transverse_notes(p,"PDF s.14–15","SA-D ve SA-C")
    save(d,"D03_SA_D_SA_C.dwg")


def sheet_d04():
    d=doc_new();m=d.modelspace()
    draw_elev_xy(m,0,"SA-B",130_250); draw_elev_xy(m,26000,"SA-A",116_050)
    p=paper_base(d,"D-04","SA-B VE SA-A AKS GÖRÜNÜŞLERİ","Kaynak: PDF s.16–17", "1:100")
    viewport(p,329,292,610,500,17500,15500,100)
    transverse_notes(p,"PDF s.16–17","SA-B ve SA-A")
    save(d,"D04_SA_B_SA_A.dwg")


def longitudinal_notes(p, source, tower):
    specific = ([
        "SA-D / SA-C kolonları +135.600'e, SA-B kolonları +130.250'ye, SA-A kolonları +116.050'ye uzanır.",
        "Ana kat kirişleri HEB600; ara kotlarda HEB400, kule kotlarında HEB450 olarak kaynakta etiketlenmiştir.",
    ] if tower else [
        "Ana katlar +105.600, +111.250 ve +116.050 T.O.S.; ana kirişler HEB600 olarak okunmuştur.",
        "Yerel +108.350 platformu ve dış konsollar bu ana çerçeve görünüşüne işlenmedi.",
    ])
    notes(p,[
        ("ÖNEMLİ — OKUMA",[
            "Çizgiler kiriş üst kotları üzerinden hazırlanmış şematik aks gösterimidir; fiziksel birleşim detayı değildir.",
            "+100.300 sayısal referanstır; taban plakasının üstü/altı çelişkisi çözülmemiştir.",
            "Görünüşler sunum için yan yana 2B çizilidir; ortak 3B model değildir."]),
        ("KAYNAK BİLGİSİ", specific+[f"Kaynak: {source}; kaynakta (F) ve (FP) ekleri vardır."]),
        ("EKSİK / KONTROL",[
            "Tali kiriş, ekipman, yürüme yolu, merdiven ve bütün birleşimler aktarılmadı.",
            "Destekler ve uç serbestlikleri atanmadı. Görünüş analiz modeli veya uygulama projesi değildir.",
            "Kesit değişimi, kot ve bağlantılar özgün proje ile kontrol edilmelidir."]),
    ])


def sheet_d05():
    d=doc_new();m=d.modelspace()
    draw_elev_y(m,0,"SA-1",True);draw_elev_y(m,29000,"SA-2",True)
    p=paper_base(d,"D-05","SA-1 VE SA-2 AKS GÖRÜNÜŞLERİ","Kaynak: PDF s.11–12", "1:100")
    viewport(p,329,292,610,500,22000,15500,100)
    longitudinal_notes(p,"PDF s.11–12",True)
    save(d,"D05_SA_1_SA_2.dwg")


def sheet_d06():
    d=doc_new();m=d.modelspace()
    draw_elev_y(m,0,"SA-3",False);draw_elev_y(m,29000,"SA-4",False)
    p=paper_base(d,"D-06","SA-3 VE SA-4 AKS GÖRÜNÜŞLERİ","Kaynak: PDF s.13", "1:100")
    viewport(p,329,322,610,380,22000,6500,100)
    text(p,"ANA KATLAR: T.O.S. +105.600 / +111.250 / +116.050",40,110,3.2,"YAZI")
    text(p,"Yerel +108.350 platformu ve konsollar bu şemada yoktur.",40,101,3.0,"UYARI")
    longitudinal_notes(p,"PDF s.13",False)
    save(d,"D06_SA_3_SA_4.dwg")


def sheet_d07():
    d=doc_new();m=d.modelspace()
    data=[(0,20000,"HEB400"),(15000,20000,"HEB400"),(30000,20000,"HEB400"),
          (45000,14000,"HEB450"),(60000,7000,"HEB450")]
    for ox,ymax,profile in data: draw_strip(m,ox,ymax,profile)
    p=paper_base(d,"D-07","ARA VE KULE KATLARI — ANA AKSLAR","Kaynak: PDF s.2, 3, 7–10", "1:100")
    centers=[84,197,310,423,536]
    for (ox,ymax,_),cx in zip(data,centers):
        viewport(p,cx,354,110,270,ox+1825,10000,100)
        north(p,cx+42,508,8)
    caps=[("+102.950","PDF s.3"),("+108.900","PDF s.7"),("+113.850","PDF s.7"),
          ("+118.550…+130.250","PDF s.8–10"),("+132.850 / +135.600","PDF s.10 / s.2")]
    for cx,(a,b) in zip(centers,caps):
        text(p,a,cx,205,2.6,"YAZI",center=True,width=.85)
        text(p,b,cx,198,2.5,"YAZI",center=True,width=.85)
    text(p,"KULE KOTLARI: ANA AKS KİRİŞLERİ",35,171,4.0,"YAZI")
    line(p,(35,165),(625,165),"ANTET")
    for y,t in [(156,"+118.550 / +121.050 / +123.850 / +127.450 / +130.250: SA-D–SA-B."),
                (147,"+132.850 / +135.600: SA-D–SA-C."),
                (134,"Üstteki şemalar yalnız aks kirişlerini gösterir; katlar arasındaki tali eleman,"),
                (126,"çapraz, boşluk, konsol ve ekipman mesnedi farkları burada gösterilmemiştir."),
                (113,"Yerel +104.000, +104.750 ve +108.350 platformları bu şemalara dahil değildir.")]:
        text(p,t,35,y,3.0,"UYARI" if y in (134,126) else "YAZI",width=.9)
    notes(p,[
        ("ÖNEMLİ — KAPSAM",[
            "Bunlar tam kat planları değil, SA-1–SA-2 arasındaki ana aks kirişlerinin kat bazında özetidir.",
            "Planlar sunum için model alanında ayrı konumlara yerleştirilmiştir; ortak 3B koordinat modeli değildir.",
            "I şeklindeki kolon işaretleri kesit geometrisi değil, yön sembolüdür."]),
        ("KOTLAR / PROFİLLER",[
            "102.950, 108.900 ve 113.850 ara kotlarında aks boyuna kirişleri HEB400; enine HEB340 okunmuştur.",
            "Kulede gösterilen boyuna ana kiriş HEB450; enine aks kirişi HEB340'dır.",
            "Kotlar T.O.S. olup metre, diğer ölçüler mm'dir."]),
        ("DOĞRULAMA",[
            "Ekipman açıklıkları, tüm ikincil elemanlar, mesnet ve birleşimler kaynakla tamamlanmalıdır.",
            "+100.300 taban plakası üst/alt açıklaması kaynak sayfalar arasında çelişir.",
            "Kontrol edilmemiş ön çalışmadır; analiz ve uygulama için kullanmayın."]),
    ])
    save(d,"D07_Ara_Ust_Katlar.dwg")



def draw_position_card(layout, ox, span, d1, d2, left_axis, right_axis, scale):
    # Yalnızca kaynak görünüşten ölçülen yatay izdüşüm. Çapraz veya birleşim geometrisi değildir.
    beam(layout,(ox,0),(ox+span,0))
    for xx,mark in [(ox+d1,"X1"),(ox+d2,"X2")]:
        circle(layout,xx,0,2*scale,"CAPRAZ-IZDUSUM")
        text(layout,mark,xx,-6.5*scale,2.5*scale,"YAZI",center=True)
    for xx,name in [(ox,left_axis),(ox+span,right_axis)]:
        balloon(layout,name,xx,-9*scale,scale)
        line(layout,(xx,-5*scale),(xx,2*scale),"AKS")
    dim_h(layout,[ox,ox+d1,ox+d2,ox+span],2*scale,14*scale,scale)
    dim_h(layout,[ox,ox+span],18*scale,25*scale,scale)


def sheet_d08():
    d=doc_new();m=d.modelspace()
    draw_position_card(m,0,3650,1225,2425,"SA-1","SA-2",20)
    draw_position_card(m,20000,7000,2920,4080,"SA-3","SA-4",25)
    p=paper_base(d,"D-08","YATAY BAĞLANTI İZDÜŞÜM KARTLARI","Kaynak: PDF s.14–17", "1:20 / 1:25")
    text(p,"K1  /  SA-1–SA-2  /  1:20",35,515,3.6,"YAZI")
    text(p,"K2  /  SA-3–SA-4  /  1:25",325,515,3.6,"YAZI")
    viewport(p,170,404,280,170,1825,200,20)
    viewport(p,480,404,320,170,23500,250,25)
    text(p,"X1 / X2 YALNIZ YATAY İZDÜŞÜMDÜR;",35,300,3.3,"UYARI")
    text(p,"GERÇEK BİRLEŞİM VEYA BULON NOKTASI DEĞİLDİR.",35,292,3.3,"UYARI")
    line(p,(35,278),(631,278),"ANTET")
    for x,label in [(38,"KART"),(83,"KAYNAK T.O.S."),(174,"X1 / X2 (mm)"),(307,"KESİT BİLGİSİ"),(484,"FİZİKSEL BAĞLANTI KOTU")]:
        text(p,label,x,267,2.8,"ANTET",width=.9)
    line(p,(35,262),(631,262),"ANTET")
    for y,vals in [(249,("K1","+105.600","1225 / 2425","HEB340 kiriş / HEB300 çapraz","BELİRLENMEDİ")),
                   (236,("K2","+111.250","2920 / 4080","HEB400 kiriş / HEB340 çapraz","BELİRLENMEDİ"))]:
        for x,value in zip((38,83,174,307,484),vals): text(p,value,x,y,2.8,"YAZI",width=.85)
    line(p,(35,230),(631,230),"ANTET")
    for y,value in [(214,"T.O.S. = kiriş üst yüzü kotu; bağlantı, bulon veya guse kotu değildir."),
                    (204,"X1 ve X2 ilgili sol kolon aksından yatay izdüşüm mesafesidir."),
                    (194,"Düşey çapraz uçları, ofsetler ve birleşim tipi bu kartlarda çizilmemiştir."),
                    (180,"Kaynak: SA-D, SA-C, SA-B ve SA-A görünüşleri, PDF sayfa 14–17.")]:
        text(p,value,38,y,3.0,"YAZI",width=.9)
    notes(p,[
        ("ÖNEMLİ — KOT",[
            "Bu pafta imalat veya birleşim detayı değildir. Kaynak T.O.S. kirişin üst yüzünü gösterir.",
            "Çaprazın gerçek uç kotu, plakalar, bulonlar, kaynaklar ve serbestlikler belirlenmedi."]),
        ("X KONUMU",[
            "K1: SA-1–SA-2, 1225 / 1200 / 1225 mm; HEB300 çapraz.",
            "K2: SA-3–SA-4, 2920 / 1160 / 2920 mm; HEB340 çapraz.",
            "D02 P1 planındaki 1215 / 1220 / 1215 mm, farklı IPE200 aralıklarıdır."]),
        ("TAMAMLAMA",[
            "Güncel 3B model ve birleşim/ankraj çizimleriyle fiziksel kot ve detayları doğrulayın.",
            "+100.300 için s.2 B.O.BP, s.14–17 T.O.BP demektedir.",
            "Analiz veya imalat için kullanmayın."]),
    ])
    save(d,"D08_Baglanti_Izdusum_Kartlari.dwg")


def main():
    sheet_template();sheet_d01();sheet_d02();sheet_d03();sheet_d04();sheet_d05();sheet_d06();sheet_d07();sheet_d08()

if __name__ == "__main__":
    main()
