#!/usr/bin/env python3
"""Yapısal onay değil, üretilmiş DWG dosyalarının mekanik tutarlılık testleri."""
from pathlib import Path
import unittest
import ezdwg

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'teslim' / 'DWG'
NAMES = ['00_A1_Bos_Sablon.dwg','D01_Aks_Kolon.dwg','D02_Ana_Katlar.dwg',
         'D03_SA_D_SA_C.dwg','D04_SA_B_SA_A.dwg','D05_SA_1_SA_2.dwg',
         'D06_SA_3_SA_4.dwg','D07_Ara_Ust_Katlar.dwg','D08_Baglanti_Izdusum_Kartlari.dwg']


def entities(doc, space, kind, layer=None):
    layouts = {'model':doc.modelspace(), 'paper':doc.paperspace()}
    layers = {row.handle: row.name for row in doc.layers}
    return [e for e in layouts[space].query(kind)
            if layer is None or layers.get(e.dxf.get('layer_handle')) == layer]


def has_line(doc, start, end, layer):
    a=tuple(float(x) for x in (*start, 0))
    b=tuple(float(x) for x in (*end, 0))
    return any((e.dxf['start'],e.dxf['end']) in ((a,b),(b,a))
               for e in entities(doc,'model','LINE',layer))


class CADTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.docs={n:ezdwg.read(str(OUT/n)) for n in NAMES}

    def test_native_dwg_a1_mm_and_viewports(self):
        scales={
            NAMES[0]:[], NAMES[1]:[50], NAMES[2]:[50,100,100,100],
            NAMES[3]:[100],NAMES[4]:[100],NAMES[5]:[100],NAMES[6]:[100],
            NAMES[7]:[100,100,100,100,100],NAMES[8]:[20,25],
        }
        for name,d in self.docs.items():
            with self.subTest(drawing=name):
                self.assertEqual((OUT/name).read_bytes()[:6],b'AC1015')
                self.assertEqual(d.units,'millimeters')
                layout=d.layouts()['Layout1']
                self.assertEqual((layout['paper_width'],layout['paper_height']),(841,594))
                views=entities(d,'paper','VIEWPORT')
                views=[v for v in views if abs(v.dxf['width']-841)>1e-6 or abs(v.dxf['height']-594)>1e-6]
                actual=sorted(round(v.dxf['view_height']/v.dxf['height']) for v in views)
                self.assertEqual(actual,scales[name])
                self.assertIn('PAFTA',{l.name for l in d.layers})
                self.assertIn('KOLON',{l.name for l in d.layers})

    def test_template_is_empty_model_and_border(self):
        d=self.docs[NAMES[0]]
        self.assertEqual(len(list(d.modelspace().query())),0)
        paper_lines=entities(d,'paper','LINE','PAFTA')
        endpoints={(e.dxf['start'][:2],e.dxf['end'][:2]) for e in paper_lines}
        self.assertIn(((20.0,10.0),(831.0,10.0)),endpoints)
        self.assertIn(((831.0,584.0),(20.0,584.0)),endpoints)

    def test_base_columns_schematic_locations(self):
        d=self.docs[NAMES[1]]
        self.assertEqual(len(entities(d,'model','LINE','KOLON')),16*3)
        for x in (0,3650,7000,14000):
            for y in (0,7000,14000,20000):
                self.assertTrue(has_line(d,(x,y-400),(x,y+400),'KOLON'))

    def test_main_plan_and_selected_sample(self):
        d=self.docs[NAMES[2]]
        for off in (0,30000,60000):
            for y in (0,7000,14000,20000):
                for x1,x2 in ((0,3650),(3650,7000),(7000,14000)):
                    self.assertTrue(has_line(d,(off+x1,y),(off+x2,y),'KIRIS-ANA'))
        self.assertEqual(len(entities(d,'model','LINE','CAPRAZ-YATAY')),8)
        for x in (101215,102435):
            self.assertTrue(has_line(d,(x,0),(x,6000),'KIRIS-TALI'))
        for y in (1500,3000,4500):
            self.assertTrue(has_line(d,(100000,y),(103650,y),'KIRIS-TALI'))

    def test_levels_and_height(self):
        d=self.docs[NAMES[3]]
        self.assertTrue(has_line(d,(0,0),(0,35300),'KOLON'))
        for lev in (102950,105600,108900,111250,113850,116050,118550,
                    121050,123850,127450,130250,132850,135600):
            self.assertTrue(has_line(d,(0,lev-100300),(3650,lev-100300),'KIRIS-ANA'))
        d=self.docs[NAMES[4]]
        self.assertTrue(has_line(d,(0,0),(0,29950),'KOLON'))       # SA-B +130.250
        self.assertTrue(has_line(d,(26000,0),(26000,15750),'KOLON')) # SA-A +116.050

    def test_longitudinal_frames(self):
        d=self.docs[NAMES[5]]
        for x,height in [(0,35300),(7000,35300),(14000,29950),(20000,15750)]:
            self.assertTrue(has_line(d,(x,0),(x,height),'KOLON'))
        for lev in (102950,105600,108900,111250,113850,116050):
            self.assertTrue(has_line(d,(0,lev-100300),(7000,lev-100300),'KIRIS-ANA'))
        for lev in (132850,135600):
            self.assertTrue(has_line(d,(0,lev-100300),(7000,lev-100300),'KIRIS-ANA'))
            self.assertFalse(has_line(d,(7000,lev-100300),(14000,lev-100300),'KIRIS-ANA'))

    def test_projection_card_spans(self):
        d=self.docs[NAMES[8]]
        self.assertTrue(has_line(d,(0,0),(3650,0),'KIRIS-ANA'))
        self.assertTrue(has_line(d,(20000,0),(27000,0),'KIRIS-ANA'))
        points={(e.dxf['center'][0],e.dxf['center'][1])
                for e in entities(d,'model','CIRCLE','CAPRAZ-IZDUSUM')}
        self.assertEqual(points,{(1225,0),(2425,0),(22920,0),(24080,0)})

    def test_each_project_sheet_warns_of_limitations(self):
        for name in NAMES[1:]:
            values=[e.dxf['text'] for e in entities(self.docs[name],'paper','TEXT')]
            with self.subTest(drawing=name):
                self.assertTrue(any('UYGULAMADA KULLANILMAZ' in t for t in values))
                self.assertTrue(any('100.300' in t for t in values))
                self.assertIn('TASLAK',values)

if __name__=='__main__': unittest.main(verbosity=2)
