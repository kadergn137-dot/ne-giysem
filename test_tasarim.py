"""Fiziksel ürün ailesi ve koleksiyon sınırları."""
from collections import defaultdict
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import random
import unittest

import katalog as k
import recete


class TasarimTest(unittest.TestCase):
    def test_gorsel_ve_kok_izolasyonu(self):
        root = Path(__file__).resolve().parent
        kaynak = json.loads((root / 'veri/gorseller.json').read_text(encoding='utf8'))
        gruplar = defaultdict(set)
        aileler = defaultdict(set)
        for g in kaynak['gorseller']:
            p = k.URUNLER[g['id']]
            temel = kaynak['kaynaklar'][g['kaynak']]['kaynak_kimligi']
            ozet = sha256((root / 'public' / g['dosya'][1:]).read_bytes()).hexdigest()
            self.assertEqual(ozet, g['sha256'])
            gruplar[p['cinsiyet']].update({
                ('urun', p['id']), ('model', p['model_id']), ('dosya', g['dosya']),
                ('hash', ozet), ('kaynak', temel, g['cell']),
                ('kaynak', g.get('kaynak_kimligi', temel), g['cell']),
                ('aile', p['design_family'])})
            aileler[p['design_family']].add(p['model_id'])
        self.assertEqual(len(aileler), 221)
        self.assertTrue(all(len(ids) == 1 for ids in aileler.values()))
        for a, b in combinations(('kadin', 'erkek', 'hepsi'), 2):
            self.assertFalse(gruplar[a] & gruplar[b])

    def test_etiket_degistirmek_yetmez(self):
        for p in k.KATALOG:
            if p['cinsiyet'] != 'hepsi':
                sahte = dict(p, cinsiyet='hepsi')
                self.assertFalse(k.koleksiyona_uygun(sahte, 'notr'))

    def test_sokak_stili_yaz(self):
        for grup in ('kadin', 'erkek', 'notr'):
            c = k.gecmisle_sec(27, 'gunluk', grup, 0, (), random.Random(90507), profil='streetwear')
            ana = [p for p in c if p['kategori'] != 'aksesuar']
            self.assertEqual({p['kategori'] for p in ana}, {'ust', 'alt', 'ayakkabi'})
            self.assertEqual({p['cinsiyet'] for p in ana}, {'hepsi' if grup == 'notr' else grup})

    def test_ayni_kosulda_uc_koleksiyon(self):
        for j, stil in enumerate(recete.TARIFLER):
            for i, (amac, t, y) in enumerate([('gunluk', -6, 80), ('is', 14, 0),
                                              ('resmi', 21, 60), ('date', 32, 0)]):
                ortak = set()
                for g in ('kadin', 'erkek', 'notr'):
                    c = k.gecmisle_sec(t, amac, g, y, (), random.Random(90500+4*j+i), profil=stil)
                    self.assertTrue(all(k.koleksiyona_uygun(p, g) for p in c))
                    aileler = {p['design_family'] for p in c if p['cinsiyet'] != 'hepsi'}
                    self.assertFalse(ortak & aileler)
                    ortak.update(aileler)
                    if g == 'notr':
                        self.assertTrue(all(p['cinsiyet'] == 'hepsi' for p in c))
