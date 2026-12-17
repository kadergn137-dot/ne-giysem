"""Ne Giysem? - hazır kıyafet kataloğu (SVG ikonlar + otomatik kombin).
Önizleme için:  python katalog.py   ->  onizleme.html oluşur, tarayıcıda aç.
"""
import random
import colorsys
import moda
import deneyim
import recete
import koleksiyon
from bisect import bisect_right
from itertools import combinations
from statistics import mean, pstdev

from katalog_verisi import GUNES_ROLLERI, KIS_ROLLERI, katalog_yukle


# ---------- küçük yardımcılar ----------
def koyu(h, f=0.72):
    r, g, b = (int(h[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02x%02x%02x" % (int(r * f), int(g * f), int(b * f))


def svg(ic):
    return ('<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg" '
            'aria-hidden="true">%s</svg>' % ic)


def p(d, dolgu, w=2):
    return ('<path d="%s" fill="%s" stroke="%s" stroke-width="%s" '
            'stroke-linejoin="round"/>' % (d, dolgu, koyu(dolgu), w))


def cz(d, renk, w=2, ek=""):
    return ('<path d="%s" fill="none" stroke="%s" stroke-width="%s" '
            'stroke-linecap="round" stroke-linejoin="round" %s/>' % (d, renk, w, ek))


def e(tag, dolgu, w=2, **a):
    oz = " ".join('%s="%s"' % (k, v) for k, v in a.items())
    return '<%s %s fill="%s" stroke="%s" stroke-width="%s"/>' % (tag, oz, dolgu, koyu(dolgu), w)


def dugmeler(k, xs, ys, r=2.2):
    return "".join(e("circle", k, cx=x, cy=y, r=r) for x in xs for y in ys)


# ---------- üst giyim silüeti ----------
def _cift(detay):
    return detay + '<g transform="translate(100 0) scale(-1 1)">' + detay + '</g>'


def _dikis(d, renk="#fff"):
    return cz(d, renk, .52, 'stroke-dasharray="1.2 .85" opacity=".57"')


def _kumas(r, kimlik, doku):
    # Her kalıbın ışık ve dokuma tanımları aynı sayfada ayrı kalır.
    ad = kimlik + r[1:]
    desen = {"orgu": "M0 0Q0 1.6 1.5 3Q3 1.6 3 0",
             "yun": "M0 1L1 0M1 3L3 1", "kot": "M0 3L3 0",
             "bez": "M.2 2.5L1.5 2", "hasir": "M0 1Q1 2 3 1"}.get(doku)
    isik = "".join(
        f'<stop offset="{x}%" stop-color="{renk}" stop-opacity="{op}"/>'
        for x, renk, op in [(0, "black", .32), (12, "white", .09),
                            (27, "white", .24), (46, "black", .08),
                            (66, "white", .1), (86, "black", .16), (100, "black", .42)])
    tanim = f'<defs><linearGradient id="{ad}" y2="12%">{isik}</linearGradient>'
    if desen:
        tanim += (f'<pattern id="{ad}d" width="3" height="3" patternUnits="userSpaceOnUse">'
                  + cz(desen, "#fff", .52, 'opacity=".13"') + '</pattern>')
    tanim += '</defs>'

    def panel(d):
        parca = p(d, r, .85) + f'<path d="{d}" fill="url(#{ad})"/>'
        if desen:
            parca += f'<path d="{d}" fill="url(#{ad}d)"/>'
        return parca

    return tanim, panel


def _kollar(panel, omuz):
    kol = panel(f"M{omuz} 16 Q15 19 12 39 L7 67 L21 70 Q27 53 31 31 Z")
    return _cift(kol + '<path d="M13 43Q17 48 24 46Q17 51 13 43Z" opacity=".16"/>'
                 + cz("M10 59L22 62", "#000", .9, 'opacity=".35"')
                 + _dikis("M9 65L21 68"))


def kaban(r, model="notr"):
    omuz, bel, etek = {"kadin": (27, 35, 18), "erkek": (21, 26, 24),
                       "notr": (24, 29, 22)}[model]
    tanim, panel = _kumas(r, "kaban" + model, "yun")
    k = koyu(r, .55)
    govde = panel(f"M{omuz} 16 L40 10 H60 L{100-omuz} 16 Q{100-bel} 44 {100-etek} 88 "
                  f"Q50 94 {etek} 88 Q{bel} 44 {omuz} 16Z")
    yaka = _cift(panel("M40 10 L30 20 L37 22 L33 25 L50 43Z")
                 + _dikis("M32 20L39 22L35 25L48 39"))
    cep = _cift(cz("M30 66L39 57", k, 2.6) + _dikis("M31 67L40 58")
                + cz("M30 86Q36 78 36 65", "#fff", 1.4, 'opacity=".15"'))
    ek = cz("M50 40V90", k, 1) + _dikis("M52 42V89")
    if model == "kadin":
        ek += panel("M29 46Q50 49 71 46V52Q50 55 29 52Z") + panel("M54 47L62 71L57 73L51 50Z")
    return svg(tanim + _kollar(panel, omuz) + govde + p("M40 10H60L50 41Z", k, 0)
               + yaka + cep + ek + dugmeler(k, (44, 56) if model != "notr" else (50,), (45, 58, 71), 1.7)
               + _dikis(f"M{etek+2} 86Q50 92 {98-etek} 86"))


def _kat(d, op=.17, renk="black"):
    return f'<path d="{d}" fill="{renk}" opacity="{op}"/>'


def _kapuson(panel, k):
    return (panel("M34 20Q26 4 50 5Q74 4 66 20L50 28Z")
            + p("M36 16Q50 9 64 16L50 26Z", k, .5)
            + _cift(_dikis("M34 16Q32 8 46 7")))


def _fermuar(d, k):
    return cz(d, k, 2) + cz(d, "#ddd", .8, 'stroke-dasharray=".6 1"')


def sisme(r, kalin, model="notr"):
    tanim, panel = _kumas(r, f"sisme{kalin}{model}", None)
    k = koyu(r)
    en = {"kadin": 28, "erkek": 22, "notr": 25}[model]
    adim, adet = (13, 4) if kalin else (8, 5)
    boy = 25 + adim * adet
    kol = _kollar(panel, en)
    govde = panel(f"M{en} 17L39 12H61L{100-en} 17V25Q50 31 {en} 25Z")
    for i in range(adet):
        y = 25 + adim * i
        x = en + (2 if model == "kadin" and i == 2 else 0)
        govde += panel(f"M{x} {y}Q50 {y+6} {100-x} {y}q4 {adim/2} 0 {adim}"
                       f"Q50 {y+adim+6} {x} {y+adim}q-4 {-adim/2} 0 {-adim}Z")
        govde += cz(f"M{x+2} {y+2}Q50 {y+8} {98-x} {y+2}", "#fff", 1.6, 'opacity=".22"')
    detay = _cift(cz("M14 34L27 38M12 44L24 48M10 54L22 58", k, .85)
                  + _fermuar(f"M32 {boy-6}l8 -10", k))
    yaka = _kapuson(panel, k) if kalin else panel("M38 9Q50 12 62 9V19L50 24L38 19Z")
    return svg(tanim + kol + govde + detay + yaka + _fermuar(f"M50 23V{boy+3}", k))


def _ust(r, tur, boy, model="notr"):
    omuz, bel, kenar = {"notr": (24, 26, 24), "erkek": (20, 25, 25),
                        "kadin": (27, 35, 26)}[model]
    if boy > 80:
        kenar -= 6 if model == "kadin" else 3
    elif model == "kadin":
        boy -= 4
    doku = {"deri": None, "ruzgar": None, "hirka": "orgu", "mont": "yun"}.get(tur, "bez")
    tanim, panel = _kumas(r, tur + model, doku)
    k = koyu(r)
    kol = _kollar(panel, omuz)
    if tur in ("tisort", "bluz"):
        h = 36 if tur == "tisort" else 48
        kol = _cift(panel(f"M{omuz} 16Q16 19 9 {h}L24 {h+6}L32 24Z")
                    + _dikis(f"M11 {h-1}l13 5"))
    yaka = "L50 43L61 12" if tur in ("blazer", "hirka", "trenc") else "Q50 30 61 12"
    govde = panel(f"M39 12{yaka}L{100-omuz} 16Q{100-bel} 44 {100-kenar} {boy}"
                  f"Q50 {boy+6} {kenar} {boy}Q{bel} 44 {omuz} 16Z")
    ek = _cift(_dikis(f"M{omuz+1} 18q7 9 3 17")
               + _kat(f"M29 36q4 8 15 9q-11 1 -15 -9Z")
               + _kat(f"M{kenar+2} {boy-3}l6 -17l-2 17Z", .14, "white"))
    ek += _dikis(f"M{kenar+2} {boy-2}Q50 {boy+4} {98-kenar} {boy-2}", k)
    if tur in ("trenc", "blazer", "deri"):
        ek += _cift(panel("M39 12L31 21L37 23L32 26L50 44Z") + _dikis("M34 26L48 41"))
    if tur in ("mont", "ruzgar", "hoodie"):
        ek += _kapuson(panel, k)
    if tur in ("trenc", "blazer", "mont", "deri", "ruzgar"):
        ek += _cift(panel("M29 56L42 50L43 54L30 60Z") + _dikis("M31 58L41 53"))
    if tur in ("mont", "ruzgar", "deri"):
        ek += _fermuar(f'M50 26L{59 if tur == "deri" else 50} {boy+2}', k)
        if tur == "ruzgar":
            ek += _cift(cz("M26 29L50 38", "#fff", 3, 'opacity=".52"'))
        elif tur == "mont":
            ek += _cift(_dikis("M30 61L28 88") + cz("M36 47H49", k, 2))
    elif tur in ("trenc", "blazer", "hirka", "gomlek"):
        bas = 24 if tur == "gomlek" else 43
        ek += cz(f"M50 {bas}V{boy+2}", k, 3 if tur == "hirka" else 1)
        ek += dugmeler(k, (44, 56) if tur == "trenc" else (50,), range(bas+6, boy-2, 11), 1.15)
        if tur == "trenc":
            ek += panel("M28 43Q50 46 72 43V49Q50 52 28 49Z")
            ek += cz("M46 44H55V51H46Z", "#c7a775", 1.6)
        elif tur == "gomlek":
            ek += _cift(panel("M39 12L34 20L41 30L50 22Z"))
            ek += _dikis("M56 33H69V42L62 45L56 42Z", k)
        elif tur == "hirka":
            ek += cz("M39 12L50 43L61 12", k, 3)
    elif tur == "hoodie":
        ek += panel("M38 49H62Q62 57 69 60V67H31V60Q38 57 38 49Z")
        ek += _cift(cz("M45 24L43 41", "#eee", 1.3) + _dikis("M39 51Q39 57 33 61"))
    elif tur == "bluz":
        ek += _cift(panel("M50 22Q31 10 37 30Z") + panel("M50 22L40 38L45 37Z"))
    else:
        ek += cz("M39 12Q50 30 61 12", k, 2.6) + _dikis("M39 13Q50 31 61 13")
    return svg(tanim + kol + govde + ek)


def uzun(r, tren=False, model="notr"):
    return _ust(r, "trenc" if tren else "mont", 90, model)


def deri(r, model="notr"):
    return _ust(r, "deri", 64, model)


def blazer(r, model="notr"):
    return _ust(r, "blazer", 72, model)


def hirka(r, model="notr"):
    return _ust(r, "hirka", 74, model)


def ruzgarlik(r):
    return _ust(r, "ruzgar", 68)


def kazak(r, bogaz=False, model="notr"):
    omuz, en, boy = {"kadin": (27, 30, 63), "erkek": (21, 24, 76),
                     "notr": (23, 21, 70)}[model]
    tanim, panel = _kumas(r, f"kazak{bogaz}{model}", "orgu")
    k = koyu(r)
    yaka = "L50 30L61 12" if model == "kadin" and not bogaz else "Q50 31 61 12"
    govde = panel(f"M39 12{yaka} L{100-omuz} 16 Q{97-en} 36 {102-en} {boy-9} "
                  f"L{100-en} {boy} Q50 {boy+4} {en} {boy} L{en-2} {boy-9} Q{en+3} 36 {omuz} 16Z")
    lastik = panel(f"M{en} {boy} q{50-en} 4 {100-2*en} 0 v7 q{en-50} 4 {2*en-100} 0Z")
    lastik += (cz(f"M{en+1} {boy+3.5}Q50 {boy+7.5} {99-en} {boy+3.5}", k, 6,
                 'stroke-dasharray=".3 1.8"').replace('linecap="round"', 'linecap="butt"'))
    detay = _cift(_dikis(f"M38 16Q35 26 {omuz+2} 34")
                  + cz(f"M{en} {boy-10}q5 4 16 4", "#000", 1.8, 'opacity=".17"')
                  + cz(f"M{en+2} {boy-8}q6 4 12 4", "#fff", 1, 'opacity=".25"'))
    boyun = (panel("M39 7Q50 4 61 7V17Q50 25 39 17Z") + _dikis("M40 15Q50 22 60 15")
             if bogaz else cz("M39 12" + yaka, k, 4) + _dikis("M39 12" + yaka))
    return svg(tanim + _kollar(panel, omuz) + govde + detay + lastik + boyun)


def hoodie(r):
    return _ust(r, "hoodie", 72)


def tisort(r, model="notr"):
    return _ust(r, "tisort", 66, model)


def uzunkol(r, model="notr"):
    return _ust(r, "uzunkol", 70, model)


def gomlek(r, model="notr"):
    return _ust(r, "gomlek", 74, model)


def bluz(r):
    return _ust(r, "bluz", 67, "kadin")


def _pile(panel, y, h):
    return (panel(f"M35 {y}H65Q69 {y+17} 84 {h}Q75 {h+5} 64 {h}Q50 {h+6} 36 {h}Q25 {h+5} 16 {h}Z")
            + _cift(_kat(f"M40 {y}L28 {h}L36 {h}Z M46 {y}L42 {h}L47 {h}Z")
                    + _kat(f"M39 {y}L22 {h}L28 {h}Z", .18, "white")
                    + _dikis(f"M19 {h-1}Q26 {h+2} 36 {h-2}Q43 {h} 50 {h}"))
            + panel(f"M35 {y-5}Q50 {y-2} 65 {y-5}V{y+1}Q50 {y+4} 35 {y+1}Z"))


def elbise(r):
    tanim, panel = _kumas(r, "elbise", "bez")
    return svg(tanim + panel("M35 42Q37 36 31 24L36 9L41 8Q50 31 59 8L64 9L69 24Q63 36 65 42Z")
               + _dikis("M40 10Q50 33 60 10") + _kat("M32 24L57 38L42 34Z")
               + _pile(panel, 42, 90))


def pantolon(r, stil="duz", model="notr"):
    bel, kalca, paca, ag = {"kadin": (34, 24, 20, 34), "erkek": (28, 25, 26, 40),
                            "notr": (31, 26, 29, 37)}[model]
    dar = stil in ("jogger", "kalin")
    if dar:
        paca += 4
    tanim, panel = _kumas(r, stil + model, {"kot": "kot", "kalin": "yun"}.get(stil, "bez"))
    k = koyu(r)
    ip = "#edca86" if stil == "kot" else "#fff"
    bacak = panel(f"M{bel} 9H50V{ag}Q46 60 47 91Q36 93 {paca} 91 "
                  f"L{kalca} 32Q{kalca} 20 {bel} 9Z")
    bacak += _dikis(f"M{kalca+1} 33L{paca+1} 89H46", ip)
    cep = "M32 16Q33 26 43 26" if stil == "kot" else "M39 16L29 29"
    bacak += cz(cep, k, 1.7) + _dikis(cep, ip)
    if stil == "kumas":
        bacak += cz(f"M39 26L{(paca+47)/2} 89", k, .75)
    else:
        bacak += ('<path d="M29 55Q34 61 44 59Q35 63 29 55Z M46 33L33 30L46 35Z" opacity=".18"/>'
                  + cz("M30 56Q35 59 41 58", "#fff", .9, 'opacity=".21"'))
    if dar:
        bacak += panel(f"M{paca} 85H47L46 92H{paca+1}Z")
    cevre = panel(f"M{bel} 9H{100-bel}L{102-bel} 16H{bel-2}Z")
    ek = (cz("M50 14L46 24M50 14L54 22", "#eee", 1.2) if stil == "jogger"
          else dugmeler(k, (50,), (12,), 1.4) + _dikis("M54 17V28Q54 32 50 33", ip))
    return svg(tanim + _cift(bacak) + cevre + ek)


def sort(r, model="notr"):
    tanim, panel = _kumas(r, "sort" + model, "bez")
    h, x = {"kadin": (53, 33), "erkek": (70, 28), "notr": (62, 30)}[model]
    return svg(tanim + _cift(panel(f"M{x} 15H50V38L46 {h}Q34 {h+3} 21 {h}Z")
                              + _dikis(f"M23 {h-2}Q34 {h+1} 45 {h-2}M39 23L30 34", koyu(r))
                              + _kat("M49 35L32 38L46 38Z"))
               + panel(f"M{x} 15H{100-x}L{102-x} 22H{x-2}Z")
               + dugmeler(koyu(r), (50,), (19,), 1) + _dikis("M54 23V32L50 35", koyu(r)))


def etek(r):
    tanim, panel = _kumas(r, "etek", "bez")
    return svg(tanim + _pile(panel, 20, 76))


def _ayakkabi(r, tur):
    spor_tip = tur == "spor"
    yuksek = tur in ("bot", "kar", "yagmur")
    tanim, panel = _kumas(r, tur, "bez" if spor_tip else None)
    k = koyu(r)
    ust = {"spor": "M12 67Q11 51 15 41Q29 49 39 35Q53 55 71 55",
           "klasik": "M12 67L15 41Q30 46 39 40Q49 54 71 56",
           "bot": "M12 67L17 23L44 21L47 43Q54 54 71 55",
           "kar": "M12 67L15 15H47L49 43Q59 55 71 55",
           "yagmur": "M12 67L16 10H46L44 39Q43 53 71 55"}[tur]
    dis = panel(ust + "Q89 56 92 66Q81 74 53 70L12 69Z")
    dis += _kat("M13 66Q23 49 42 63Q61 72 92 64L80 70H13Z")
    dis += _kat("M60 57Q79 55 85 62Q71 59 60 61Z", .3, "white")
    dis += _dikis("M15 65Q52 66 63 68Q80 69 89 65")
    if tur == "yagmur":
        dis += panel("M15 10H47V16H15Z") + _kat("M20 18H25L21 48L17 57Z", .3, "white")
    else:
        ip = "#faf5e8" if spor_tip or yuksek else "#30251f"
        dis += _dikis("M18 46Q28 52 27 64M61 55Q70 59 69 67")
        bag = "M38 43l7 -3M43 48l7 -3M49 52l7 -3"
        if yuksek:
            bag += "M37 29l9 2M37 35l9 2M37 41l9 -1"
            dis += _dikis("M32 26V46L45 58")
            dis += (panel("M15 22L45 20V26L15 28Z") if tur == "bot" else
                    p("M12 12Q18 6 24 10Q32 6 38 10Q53 6 50 23Q43 27 36 23Q27 27 21 23Q9 27 12 12Z", "#efe5d4", .6))
        dis += cz(bag, "#252326", 3) + cz(bag, ip, 1.55)
    if spor_tip:
        dis += panel("M15 53Q35 48 47 59L61 56L47 65Q30 56 15 61Z")
        dis += _dikis("M17 55Q34 50 47 61L57 58")
    taban = "#eeeae2" if spor_tip else "#393738"
    dis += p("M10 66Q40 66 58 69Q80 71 93 64L94 71Q82 81 49 76L11 76Z", taban, 1)
    dis += cz("M13 69Q39 69 58 72Q79 74 91 68", "#fff", 1, 'opacity=".45"')
    if tur == "klasik":
        dis += p("M12 76H34L32 81H12Z", "#282322", 1)
    else:
        dis += cz("M13 77H55Q77 80 91 73", "#29282a", 2.6, 'stroke-dasharray="4 3"')
    return svg(tanim + dis)


def spor(r):
    return _ayakkabi(r, "spor")


def klasik(r):
    return _ayakkabi(r, "klasik")


def bot(r, kurk=False):
    return _ayakkabi(r, "kar" if kurk else "bot")


def topuklu(r):
    tanim, panel = _kumas(r, "topuk", None)
    return svg(tanim + p("M19 53L32 58L26 91H22Z", koyu(r), .8)
               + panel("M14 31L25 32Q49 70 66 59Q85 63 93 74Q68 82 53 74Q27 54 18 57Z")
               + _dikis("M17 34L20 54Q33 54 54 72")
               + cz("M19 57Q30 54 53 75Q70 82 92 75M22 91H26", "#342d29", 1.8)
               + _kat("M62 65Q72 60 84 70L69 67Z", .35, "white"))


def babet(r):
    tanim, panel = _kumas(r, "babet", None)
    return svg(tanim + panel("M11 49Q40 64 62 52Q91 50 93 67Q74 76 13 70Z")
               + cz("M13 70Q74 76 92 68", "#3c3030", 3) + _dikis("M14 52Q41 66 62 54")
               + panel("M61 54Q44 41 50 56L61 54Q78 43 73 57Z")
               + dugmeler("#d7b16d", (61,), (54,), 1.8))


def sandalet(r):
    tanim, panel = _kumas(r, "sandalet", None)
    return svg(tanim + p("M9 64Q53 68 91 63V72Q58 80 10 74Z", "#987051", 1)
               + _dikis("M12 68Q46 73 88 67") + cz("M11 74Q58 79 90 72", "#41362a", 2)
               + panel("M15 65L13 43Q39 34 53 66H43Q30 47 21 51L24 65Z")
               + panel("M56 66Q67 37 85 64L76 65Q70 53 65 66Z")
               + cz("M24 42L32 43L30 52L22 50Z", "#dfba78", 1.6))


def atki(r):
    tanim, panel = _kumas(r, "atki", "orgu")
    return svg(tanim + cz("M26 78l-2 8M31 79l-2 8M36 80l-2 8M57 86v7M63 85l2 8M69 84l2 8", r, 2)
               + panel("M41 34L23 79L40 83L56 41Z")
               + panel("M44 39L55 88L73 84L58 32Z") + _dikis("M56 85L70 82M26 77L39 80")
               + panel("M18 20Q44 39 79 19L84 39Q54 66 16 41Z")
               + _kat("M18 28Q44 50 80 27Q54 58 18 28Z")
               + _dikis("M19 39Q51 61 81 38"))


def bere(r):
    tanim, panel = _kumas(r, "bere", "orgu")
    return svg(tanim + panel("M18 65Q17 22 50 21Q83 22 82 65Z")
               + _cift(_dikis("M48 23Q33 28 34 56", koyu(r))
                       + _kat("M22 46Q36 60 49 51L25 61Z"))
               + panel("M16 57Q50 51 84 57L85 74Q51 69 15 74Z")
               + cz("M19 66Q50 61 81 66", koyu(r), 1.5, 'stroke-dasharray="1 2"')
               + _dikis("M18 72Q51 67 82 72")
               + panel("M42 18Q39 10 46 10Q50 4 54 10Q63 10 58 18Q60 24 50 24Q40 24 42 18Z"))


def eldiven(r):
    tanim, panel = _kumas(r, "eldiven", "orgu")
    tek = panel("M16 74Q5 58 7 34Q10 27 14 35L16 47L14 23Q18 16 21 23L23 44"
                "L22 17Q26 10 29 18L30 44L31 23Q35 17 38 25L38 53Q46 37 48 47Q45 62 38 73Z")
    return svg(tanim + _cift(tek + _kat("M38 52Q30 58 35 70Q34 59 41 55Z")
                             + _dikis("M17 49Q25 54 35 48")
                             + panel("M14 70L40 68L41 83L15 85Z")
                             + _dikis("M17 82L39 80")))


def semsiye(r):
    tanim, panel = _kumas(r, "semsiye", "bez")
    return svg(tanim + cz("M50 16V83Q49 96 39 86", "#484249", 3)
               + _cift(panel("M50 20Q15 21 6 55Q16 47 30 55Z"))
               + panel("M30 55Q33 25 50 20Q67 25 70 55Q50 46 30 55Z")
               + _cift(_dikis("M29 52Q32 28 47 21")))


def gozluk(r):
    tanim, panel = _kumas(r, "gozluk", None)
    cam = panel("M7 39Q24 33 46 40Q45 69 21 64Q9 63 7 39Z")
    return svg(tanim + cz("M43 44Q50 39 57 44M5 41H10M90 41H95", koyu(r), 4)
               + _cift(cam + cz("M9 40Q24 35 44 41", "#b9a784", 1.3)
                       + _kat("M13 42L29 39L17 58Z M33 40H37L22 60Z", .31, "white")))


def canta(r):
    tanim, panel = _kumas(r, "canta", "hasir")
    return svg(tanim + p("M30 40C30 4 70 4 70 40H65C65 11 35 11 35 40Z", koyu(r))
               + panel("M18 35H82L78 84Q50 89 22 84Z")
               + _dikis("M21 41H79", koyu(r)))


def sapka(r):
    tanim, panel = _kumas(r, "sapka", "hasir")
    return svg(tanim + panel("M6 66Q10 53 50 54Q90 53 94 66Q93 78 50 77Q7 78 6 66Z")
               + _dikis("M10 67Q48 83 90 67", koyu(r))
               + panel("M25 60Q27 22 41 27Q50 30 59 27Q73 22 75 60Q50 70 25 60Z")
               + p("M26 51Q50 59 74 51L75 60Q50 69 25 60Z", koyu(r, .44), .6))


# ---------- katalog tablosu ----------
RENK = {"Siyah": "#2b2b2e", "Beyaz": "#f4f4f4", "Gri": "#8d949c", "Lacivert": "#233a66", "Mavi": "#3f7fd0",
        "Kırmızı": "#c8322f", "Bordo": "#7a1f33", "Pembe": "#e8a5b8", "Yeşil": "#3f7a52", "Haki": "#7b8456",
        "Hardal": "#d9a21c", "Kahverengi": "#7a4e2d", "Bej": "#d6c0a0", "Krem": "#efe4cf", "Camel": "#b98a52",
        "Turuncu": "#e2782b", "Sarı": "#f2c230", "Mor": "#7a56b3", "Turkuaz": "#2aa7a7"}

BANTLAR = ("cok_soguk", "soguk", "serin", "ilik", "sicak", "cok_sicak", "asiri_sicak")
ESIKLER = (0, 10, 16, 24, 30, 35)


def hava_bandi(hissedilen):
    return BANTLAR[bisect_right(ESIKLER, hissedilen)]


# JSON yalnızca kayıtlı çizicileri seçer. Bir çiziciyi birden çok model kullanabilir.
_KALIPLI = {
    "kaban": kaban, "kalin_sisme": lambda r, model="notr": sisme(r, True, model),
    "ince_sisme": lambda r, model="notr": sisme(r, False, model),
    "uzun": uzun, "trenc": lambda r, model="notr": uzun(r, True, model),
    "deri": deri, "blazer": blazer, "hirka": hirka, "kazak": kazak,
    "balikci": lambda r, model="notr": kazak(r, True, model),
    "uzunkol": uzunkol, "tisort": tisort, "gomlek": gomlek,
    "kalin": lambda r, model="notr": pantolon(r, "kalin", model),
    "kot": lambda r, model="notr": pantolon(r, "kot", model),
    "kumas": lambda r, model="notr": pantolon(r, "kumas", model),
    "jogger": lambda r, model="notr": pantolon(r, "jogger", model),
    "pantolon": pantolon, "sort": sort,
}
_CIZICILER = {
    **_KALIPLI, "ruzgarlik": ruzgarlik, "hoodie": hoodie, "bluz": bluz,
    "elbise": elbise, "etek": etek, "spor": spor, "klasik": klasik,
    "bot": bot, "kar": lambda r: bot(r, True), "yagmur": lambda r: _ayakkabi(r, "yagmur"),
    "topuklu": topuklu, "babet": babet, "sandalet": sandalet, "atki": atki,
    "bere": bere, "eldiven": eldiven, "gozluk": gozluk, "sapka": sapka, "canta": canta, "semsiye": semsiye,
}
MODELLER, URUNLER, KATALOG = katalog_yukle(RENK, BANTLAR, _CIZICILER)
# Eski katalog görünümü. Motor ürün adına göre kural aramaz.
for mid, model in MODELLER.items():
    if "recete_temeli" in model and model["kategori"] == "ayakkabi":
        moda.AYAKKABI[moda.no(mid)] = {p["renk"] for p in KATALOG if p["model_id"] == mid}
recete.katalogla_bagla(MODELLER)
RECETELER = recete.Motor(URUNLER)
AILE_KOLEKSIYONU = {p["design_family"]: MODELLER[p["model_id"]]["cinsiyet"] for p in KATALOG}


def koleksiyona_uygun(p, tercih):
    sahip = AILE_KOLEKSIYONU.get(p["design_family"])
    return sahip == p["cinsiyet"] and sahip in ("hepsi", tercih)

MODEL_PALETLERI = {mid: tuple(r for r in RENK if r in moda.palet(mid)) for mid in MODELLER}
STIL_RESMIYET = {m["model"]: (tuple(m["stiller"]), m["resmiyet"]) for m in MODELLER.values()}


# ---------- otomatik kombin ----------
# Paletler tercih bonusudur; farklı paletler yasak değildir.
PALETLER = [
    ({"Bordo", "Krem", "Bej"}, {"Beyaz"}),
    ({"Lacivert", "Mavi", "Beyaz"}, {"Gri", "Bej"}),
    ({"Haki", "Kahverengi", "Camel", "Bej"}, {"Krem"}),
    ({"Siyah", "Beyaz", "Gri"}, {"Bordo", "Lacivert"}),
    ({"Yeşil", "Krem", "Kahverengi"}, {"Bej"}),
    ({"Lacivert", "Camel", "Krem"}, {"Kahverengi"}),
]
NOTRLER = {"Siyah", "Beyaz", "Gri"}
HSV = {ad: colorsys.rgb_to_hsv(*(int(hex_[i:i+2], 16)/255
                                for i in (1, 3, 5))) for ad, hex_ in RENK.items()}
HEDEF = {"gunluk": 2, "is": 4, "resmi": 5, "date": 3.5}
STIL_KOPRULERI = {frozenset(x) for x in [
    ("spor", "modern_casual"), ("minimalist", "smart_casual"),
    ("klasik", "elegant"), ("klasik", "smart_casual"),
    ("elegant", "smart_casual"), ("modern_casual", "smart_casual"),
    ("minimalist", "modern_casual"), ("minimalist", "elegant"),
    ("old_money", "klasik"), ("old_money", "smart_casual"), ("old_money", "elegant"),
    ("streetwear", "spor"), ("streetwear", "modern_casual"), ("vintage", "streetwear"),
    ("vintage", "smart_casual"), ("vintage", "modern_casual"),
    ("preppy", "old_money"), ("preppy", "smart_casual"),
    ("workwear", "streetwear"), ("workwear", "vintage"),
    ("athleisure", "spor"), ("athleisure", "modern_casual")]}


# Renk ilişkileri kesin giyim kuralları değil, katalog için tercih sinyalleridir.
DOGAL_TONLAR = {"Bej", "Krem", "Kahverengi", "Camel", "Haki"}
# Yaklaşık görünür alan. Elbise üst ve alt alanlarını birlikte kaplar.
RENK_ALANI = {"dis": 4, "ust": 4, "alt": 3, "ayakkabi": 2, "aksesuar": .65}
CANLI = {ad for ad, (_, s, v) in HSV.items() if s * v >= .45}


def _cift_puani(a, b):
    if a == b or (a in NOTRLER and b in NOTRLER):
        return 96
    h1, s1, v1 = HSV[a]
    h2, s2, v2 = HSV[b]
    fark = abs(v1 - v2)
    if a in NOTRLER or b in NOTRLER:
        # Akromatik kumaşlarda ölçülen küçük renk tonu farkı anlamlı değil.
        puan = 90 + min(4, 7 * fark)
    else:
        d = min(abs(h1 - h2), 1 - abs(h1 - h2)) * 360
        # Ara açılarda da puan yumuşak geçer. 120 ve 150 tek başına
        # üçlü veya ayrık tamamlayıcı bir düzeni kanıtlamaz.
        ton = max(0, 1 - d / 14)
        analog = max(0, 1 - abs(d - 26) / 32)
        karsit = max(0, 1 - (180 - d) / 35)
        ara = max(0, 1 - abs(d - 120) / 30, 1 - abs(d - 150) / 26)
        puan = 51 + max(40 * ton, 36 * analog, 41 * karsit, 26 * ara)
        puan += min(7, 9 * fark + 6 * abs(s1 - s2))
        sicak1 = h1 * 360 <= 75 or h1 * 360 >= 315
        sicak2 = h2 * 360 <= 75 or h2 * 360 >= 315
        if sicak1 == sicak2:
            puan += 2
        elif d > 135:
            puan += 3
        if a in DOGAL_TONLAR or b in DOGAL_TONLAR:
            # Krem ve bej, beyazdan farklı olarak sıcak alt tonlarını korur.
            puan = max(puan, 81 + 7 * (1 - min(s1, s2)) + 3 * fark)
        if min(s1 * v1, s2 * v2) >= .45:
            puan -= 32 * max(0, 1 - abs(d - 49) / 24) * (1 - fark)
        if min(s1 * v1, s2 * v2) < .3:
            puan = max(puan, 68 + 8 * fark)
        puan = min(95, puan)

    cift = {a, b}
    for cekirdek, opsiyonel in PALETLER:
        if cift <= cekirdek:
            puan = max(puan, 98)
        elif cift <= cekirdek | opsiyonel and cift & cekirdek:
            puan = max(puan, 92)
    return round(puan, 2)


# Katalog sabit olduğundan renk çiftlerini her aday için yeniden hesaplama.
_CIFTLER = {(a, b): _cift_puani(a, b) for a in RENK for b in RENK}


def renk_uyumu(a, b):
    return _CIFTLER[a, b]


def _uclu_iliskisi(renkler):
    """Üç rengin çember üzerindeki ardışık yaylarını karşılaştır."""
    a, b, c = sorted(HSV[r][0] * 360 for r in renkler)
    yaylar = sorted((b - a, c - b, 360 - c + a))
    if max(abs(y - 120) for y in yaylar) <= 24:
        return "uclu"
    if all(abs(y - hedef) <= 20 for y, hedef in zip(yaylar, (60, 150, 150))):
        return "ayrik"
    return None


def renk_dengesi(kombin):
    """Alan ağırlıklı renk puanı ve bütün kombine ait ciddi çatışma sayısı."""
    if not kombin:
        return 0, 0
    alan = {}
    ana = set()
    for p in kombin:
        r = p["renk"]
        pay = 7 if p.get("tek_parca") else RENK_ALANI[p["kategori"]]
        alan[r] = alan.get(r, 0) + pay
        if p["kategori"] != "aksesuar":
            ana.add(r)
    if len(alan) == 1 or alan.keys() <= NOTRLER:
        return 96, 0

    toplam = sum(alan.values())
    sirali = sorted(alan, key=alan.get, reverse=True)
    baskin, yardimci = (alan[r] / toplam for r in sirali[:2])
    vurgu = max(0, 1 - baskin - yardimci)
    renkli = [r for r in sirali if r not in NOTRLER and HSV[r][1] >= .2]
    # Aksesuar ana üçlüyü bozamaz, tek başına zayıf bir çifti de kurtaramaz.
    ana_tonlar = [r for r in renkli if r in ana]
    uclu = ana_tonlar if len(ana_tonlar) == 3 else renkli
    destek = 0
    if len(uclu) == 3 and _uclu_iliskisi(uclu):
        destek = 1 if len(ana_tonlar) == 3 else .25
    agirlik = birikim = 0
    en_zayif = 100
    for a, b in combinations(sirali, 2):
        puan = renk_uyumu(a, b)
        if destek and a in uclu and b in uclu:
            puan += destek * max(0, 85 - puan)
        w = alan[a] * alan[b]
        birikim += w * puan
        agirlik += w
        # Küçük bir aksesuar, iki ana parçanın çatışması kadar etkili olmasın.
        etki = min(1, .5 + 3 * min(alan[a], alan[b]) / toplam)
        en_zayif = min(en_zayif, 100 - (100 - puan) * etki)

    ortalama = birikim / agirlik
    if len(alan) == 2 and yardimci < .2:
        ortalama += max(0, 90 - ortalama) * (1 - 5 * yardimci)
    sonuc = ortalama - .32 * max(0, ortalama - en_zayif)
    # 60/30/10 yalnızca küçük bir bonus; tek renk ve iki renk de geçerlidir.
    sapma = abs(baskin - .6) + abs(yardimci - .3) + abs(vurgu - .1)
    sonuc += max(0, 3 - 5 * sapma)
    canli = ana & CANLI
    ciddi = False
    if destek:
        sonuc += 4 * destek
    if len(canli) >= 3 and destek < 1:
        yogunluk = sum(alan[r] for r in canli) / toplam
        sonuc -= 12 * (len(canli) - 2) * yogunluk
        ciddi = len(canli) >= 4 and yogunluk > .7 and en_zayif < 60
    return round(max(0, min(100, sonuc)), 2), int(ciddi)


def stil_uyumu(a, b):
    if set(a) & set(b):
        return 100
    return 80 if any(frozenset((x,y)) in STIL_KOPRULERI for x in a for y in b) else 25


def resmiyet_uyumu(parcalar, amac):
    degerler = [k["resmiyet"] for k in parcalar if k["kategori"] != "aksesuar"]
    if not degerler:
        return 0
    hedef = HEDEF.get(amac, 2)
    return max(0, 100 - 12*abs(mean(degerler)-hedef)
               - 10*pstdev(degerler) - 5*(max(degerler)-min(degerler)))


def _hava_degerlendir(kombin, t, yagmur):
    bant = hava_bandi(t)
    roller = {p.get("aksesuar_rolu") for p in kombin}
    kategoriler = {p["kategori"] for p in kombin}
    eksik = len({"ust", "ayakkabi"} - kategoriler)
    eksik += "alt" not in kategoriler and not any(p.get("tek_parca") for p in kombin)
    risk = max(0, min(100, yagmur)) / 100
    kayip = 0
    ciddi = False

    for p in kombin:
        if bant not in p["hava"]:
            # Komşu bant sınırlarında küçük sapmaları daha hafif değerlendir.
            uzaklik = min(abs(BANTLAR.index(bant) - BANTLAR.index(b)) for b in p["hava"])
            kayip += 15 * uzaklik
            ciddi |= uzaklik >= 2
        if p.get("yagmur_riski"):
            kayip += risk * p["yagmur_riski"]
            ciddi |= risk >= .7
        elif p.get("aksesuar_rolu") in GUNES_ROLLERI:
            kayip += 12 * risk
        elif "sicaklik_cezasi" in p:
            kural = p["sicaklik_cezasi"]
            kayip += min(kural["tavan"], max(0, t - kural["esik"]) * kural["derece_basina"])

    if "dis" not in kategoriler and t < 20:
        kayip += min(65, (20 - t) * 4)
        ciddi |= t < 10
    if t < 10:
        koruma = min(1, (10 - t) / 10)
        eksik_aksesuar = KIS_ROLLERI - roller
        bot_eksik = not any(p.get("soguk_ayakkabi") for p in kombin)
        kayip += koruma * (15 * len(eksik_aksesuar) + 35 * bot_eksik)
        ciddi |= t < 0 and (bot_eksik or len(eksik_aksesuar) >= 2)
    if "yagis" not in roller:
        kayip += 70 * max(0, risk - .3)
        ciddi |= risk >= .7
    return max(0, 100 - kayip), eksik, ciddi


def kombin_puanla(kombin, hissedilen, amac="gunluk", yagmur=0):
    if not kombin:
        return 0
    return _aday_puanla(kombin, hissedilen, amac, yagmur)[0]


def _aday_puanla(kombin, hissedilen, amac, yagmur, profil=None):
    """Seçimde kullanılan alt puanları tekrar hesaplamadan döndür."""
    ana = [k for k in kombin if k["kategori"] != "aksesuar"]
    renk, renk_cezasi = renk_dengesi(kombin)
    stiller = [stil_uyumu(a["stiller"], b["stiller"]) for a,b in combinations(ana, 2)]
    hava, eksik, ciddi = _hava_degerlendir(kombin, hissedilen, yagmur)
    ceza = renk_cezasi + sum(x <= 25 for x in stiller)
    ceza += sum(abs(a["resmiyet"]-b["resmiyet"]) >= 4 for a,b in combinations(ana, 2))
    ceza += ciddi + eksik
    stil = mean(stiller or [100])
    resmiyet = resmiyet_uyumu(kombin, amac)
    puan = .30 * renk + .25 * stil + .20 * resmiyet + .25 * hava
    puan -= moda.ceza(ana, hissedilen, profil)
    tavan = 49 if ceza else 100
    if eksik:
        tavan = 20 if eksik >= 2 else 39
    return max(0, min(tavan, puan - 25 * ceza)), kombin, hava, stil, resmiyet


def _model_sec(kayit, cinsiyet):
    cizici = _KALIPLI.get(MODELLER[kayit["model_id"]]["svg_yedek"])
    if not cizici or cinsiyet not in ("kadin", "erkek"):
        return kayit
    return dict(kayit, svg=cizici(RENK[kayit["renk"]], model=cinsiyet))


def ana_kimlik(kombin):
    return tuple(p["id"] for p in kombin if p["kategori"] != "aksesuar")


def _cesitli_sec(adaylar, rng, gecmis=(), genislet=False, tercih=None, profil=None, sinyal=None, katman=None):
    """Kalite filtresinden sonra yeni kombinleri, gerekirse en eskiyi seç."""
    en_iyi = max(adaylar, key=lambda aday: aday[0])
    if en_iyi[0] < 50:
        return en_iyi[1]

    # Puanı yakın seçeneklerde dahi belirgin hava kaybına izin verme.
    alt_sinir = max(50, en_iyi[0] - 5)
    yakin = [aday for aday in adaylar if aday[0] >= alt_sinir]
    hava_esigi = max(aday[2] for aday in yakin) - 4
    uygun = []
    tur_sayisi = {}
    renk_sayisi = {}
    for puan, secim, hava, stil, resmiyet in yakin:
        if hava < hava_esigi:
            continue
        ana = [p for p in secim if p["kategori"] != "aksesuar"]
        tur = tuple(p.get("model_id", p["parca"]) for p in ana)
        renk = tuple(p["renk"] for p in ana)
        tur_sayisi[tur] = tur_sayisi.get(tur, 0) + 1
        renk_sayisi[renk] = renk_sayisi.get(renk, 0) + 1
        # Nadir bir türün düşük stil veya resmiyet uyumunu gölgelemesini sınırla.
        kalite = (stil + resmiyet) / 200
        agirlik = (1 + (puan - alt_sinir) / 5) * kalite ** 4
        if tercih:
            agirlik *= koleksiyon.agirlik(ana, tercih)
        uygun.append((secim, tur, renk, agirlik))

    if tercih:
        # Elbise iki ayrı parçanın yerini tuttuğu için kapsama oranını kullan.
        def oran(aday):
            return sum(p.get("cinsiyet", "hepsi") != "hepsi" for p in aday[0]
                       if p["kategori"] != "aksesuar") / len(aday[1])

        esik = min(.75 if profil == 'streetwear' else .5, max(map(oran, uygun)))
        belirgin = [aday for aday in uygun if oran(aday) >= esik]
        if belirgin and any(ana_kimlik(aday[0]) not in gecmis for aday in belirgin):
            uygun = belirgin


    if gecmis:
        sira = {tuple(ids): i for i, ids in enumerate(gecmis)}
        yeni = [aday for aday in uygun if ana_kimlik(aday[0]) not in sira]
        if not yeni:
            if genislet:
                return None
            return min(uygun, key=lambda aday: sira[ana_kimlik(aday[0])])[0]
        uygun = yeni

    # Sıklığın etkisini yumuşat, yaygın seçenekler de seçilebilir kalsın.
    agirliklar = [agirlik / (tur_sayisi[tur] * renk_sayisi[renk]) ** .8
                  for _, tur, renk, agirlik in uygun]
    if sinyal or katman:
        # Bir grubun toplam olasılığını değiştirmeden, yalnızca eşdeğer
        # hava ve resmiyet düzeyindeki geçerli adaylar arasında dağıt.
        siniflar = {}
        degerler = {id(c): (hava, resmiyet) for _, c, hava, _, resmiyet in yakin}
        for i, (c, *_) in enumerate(uygun):
            siniflar.setdefault(degerler[id(c)], []).append(i)
        for grup in siniflar.values():
            if len(grup) < 2:
                continue
            eski = sum(agirliklar[i] for i in grup)
            for i in grup:
                ana = [p for p in uygun[i][0] if p["kategori"] != "aksesuar"]
                agirliklar[i] *= deneyim.carpan(ana, sinyal, katman)
            oran = eski / sum(agirliklar[i] for i in grup)
            for i in grup:
                agirliklar[i] *= oran
    return rng.choices(uygun, weights=agirliklar, k=1)[0][0]


def kombin_sec(hissedilen, amac="gunluk", cinsiyet="notr", yagmur=0, rng=random):
    return gecmisle_sec(hissedilen, amac, cinsiyet, yagmur, (), rng)


def gecmisle_sec(hissedilen, amac, cinsiyet, yagmur, gecmis, rng=random, *, profil=None, ruzgar=0, iz=None, sinyal=None, katman=None):
    """Geçmiş istek sahibinden gelir; katalog herhangi bir kullanıcı durumu tutmaz."""
    bant = hava_bandi(hissedilen)
    kategoriler = {kat: [] for kat in ("dis", "ust", "alt", "ayakkabi", "aksesuar")}
    for p in KATALOG:
        if (bant in p["hava"] and koleksiyona_uygun(p, cinsiyet) and moda.uygun(p)
                and (not p.get("amac_zorunlu") or amac in p["amac"])
                and p.get("aksesuar_rolu") != "yagis"
                and (not p.get("yagis_ayakkabisi") or yagmur >= 50)):
            kategoriler[p["kategori"]].append(p)

    def adaylar(kat, amac_sart=True):
        return [p for p in kategoriler[kat] if not amac_sart or amac in p["amac"]]

    def amaca_yakin(kat):
        uygun = adaylar(kat)
        if uygun:
            return uygun
        # Dar koleksiyonda sadece hava ve koleksiyon filtresini geçmiş
        # seçenekler arasında amacın resmiyet düzeyine en yakın olanı kullan.
        yedek = adaylar(kat, False)
        if not yedek or amac not in ("is", "resmi"):
            return yedek
        derece = max(p["resmiyet"] for p in yedek)
        return [p for p in yedek if p["resmiyet"] == derece]

    havuz = {kat: amaca_yakin(kat) for kat in ("dis", "ust", "alt", "ayakkabi")}
    if yagmur >= 50:
        # Süet gibi düşük su dayanımlı yeni dış katmanları yağmurda geri çek.
        kuru = [p for p in havuz["dis"] if p.get("su_dayanikliligi", 3) >= 2]
        havuz["dis"] = kuru or havuz["dis"]
    # Soğukta koruyucu parçalar amaç filtresinden önce gelir.
    if hissedilen < 10:
        botlar = [p for p in adaylar("ayakkabi", False)
                  if p.get("soguk_ayakkabi") and (amac == "gunluk" or p["soguk_ayakkabi"] == "genel")]
        if hissedilen <= 2:
            havuz["ayakkabi"] = [p for p in botlar if amac in p["amac"]] or botlar
        elif amac in ("is", "resmi"):
            koruyucu = [p for p in botlar if amac in p["amac"]] or botlar
            havuz["ayakkabi"].extend(p for p in koruyucu if p not in havuz["ayakkabi"])
    elif yagmur >= 50:
        kapali = [p for p in havuz["ayakkabi"] if not p.get("yagmur_riski")]
        if not kapali:
            kapali = [p for p in adaylar("ayakkabi", False) if not p.get("yagmur_riski")]
        bot = [p for p in kapali if p.get("yagis_ayakkabisi")]
        havuz["ayakkabi"] = bot or kapali or havuz["ayakkabi"]

    # Kişisel tercih, hava ve amaç filtrelerini geçen havuza uygulanır.
    planlar = list(RECETELER.havuz(havuz, profil, amac, hissedilen, cinsiyet))
    tercih = koleksiyon.odak(profil, cinsiyet)
    if not planlar and profil in moda.IMZA:
        for kat, parcalar in havuz.items():
            eslesen = [p for p in parcalar if moda.tercih(p, profil)]
            if profil == "elegant" and not eslesen:
                eslesen = [p for p in parcalar if moda.model(p) in moda.ZARIF_DESTEK
                           and p["renk"] in moda.PALETLER[profil]]
            if eslesen:
                havuz[kat] = eslesen * (1 + len(parcalar) // len(eslesen)) + parcalar

    aksesuarlar = {}
    for p in adaylar("aksesuar", False):
        rol = p["aksesuar_rolu"]
        # İnce eldiven ve kasket donma noktasında kışlık koruma yerine geçmez.
        if hissedilen <= 2 and rol in KIS_ROLLERI and p.get("yalitim", 4) < 3:
            continue
        if rol == "gunes_bas" and profil in ("elegant", "old_money", "smart_casual", "minimalist") and moda.model(p) != 37:
            continue
        if amac in p["amac"] or (rol in KIS_ROLLERI and hissedilen < 10):
            aksesuarlar.setdefault(rol, []).append(p)
    semsiyeler = [p for p in KATALOG if p.get("aksesuar_rolu") == "yagis" and koleksiyona_uygun(p, cinsiyet)]
    # Tercih oranları güneş veya bulutluluk tahmini değildir.
    olasilik = {
        "bas": min(1, max(0, (8 - hissedilen + min(2, ruzgar / 20)) / 6)),
        "el": min(1, max(0, (8 - hissedilen) / 5)),
        "boyun": 0,
        "canta": .14 if amac in ("is", "date") else .06,
        "gunes_goz": .24 * (1 - yagmur / 100) if hissedilen >= 20 else 0,
        "gunes_bas": min(.55, max(0, (hissedilen - 24) / 16)) * (1 - yagmur / 100),
    }
    adaylar_puanli = []
    gorulen = set()
    kaynak = {}
    for deneme in range(80):
        tarif = None
        if planlar:
            sira = deneme % len(planlar)
            if not sira:
                rng.shuffle(planlar)
            tarif, katlar = planlar[sira]
            # Hava, amaç ve reçeteden sonra aynı yuvadaki koleksiyon kalıbını dene.
            secim = []
            for kat in katlar:
                ozel = ()
                if profil and cinsiyet in ("kadin", "erkek") and deneme % 3 != 2:
                    ozel = tuple(p for p in kat if p["cinsiyet"] == cinsiyet)
                secim.append(rng.choice(ozel or kat))
        else:
            secim = []
            for kat in havuz:
                if kat == "alt" and any(k.get("tek_parca") for k in secim):
                    continue
                if havuz[kat]:
                    secim.append(rng.choice(havuz[kat]))
        # Aksesuarları değiştirmek aynı ana kombine ek seçim hakkı vermesin.
        kimlik = tuple(p["id"] for p in secim)
        if kimlik in gorulen:
            continue
        gorulen.add(kimlik)
        if iz is not None:
            kaynak[kimlik] = tarif
        renkler = tuple(p["renk"] for p in secim)
        def uyum(p):
            renk = p["renk"]
            return (min(renk_uyumu(renk, r) for r in renkler)
                    + 9 * (renk in renkler) + 3 * (profil in p["stiller"]))
        olasilik["boyun"] = moda.atki(hissedilen, ruzgar, secim, profil)
        if hissedilen > 5 and ruzgar < 15:
            olasilik["boyun"] *= .65
        if yagmur >= 50:
            secim.append(max(semsiyeler, key=uyum))
        for rol, secenekler in aksesuarlar.items():
            if rng.random() < olasilik[rol]:
                # Eşit renk ve stil uyumunda JSON sırası eski ürünleri kayırmasın.
                puanlar = {}
                for aday in secenekler:
                    puanlar.setdefault(uyum(aday), []).append(aday)
                denk = puanlar[max(puanlar)]
                parca = denk[0] if len(denk) == 1 else rng.choice(denk)
                if rol == "canta" and (parca["renk"] not in renkler or
                                       (profil == "elegant" and moda.model(parca) == 127)):
                    continue
                secim.append(parca)
        adaylar_puanli.append(_aday_puanla(secim, hissedilen, amac, yagmur, profil))
        # Uygun adayların hepsi görüldüyse eskiye dönmeden önce havuzu genişlet.
        if len(adaylar_puanli) in (20, 30, 40):
            if len(adaylar_puanli) < 40 and sum(aday[0] >= 50 for aday in adaylar_puanli) < 5:
                continue
            sonuc = _cesitli_sec(adaylar_puanli, rng, gecmis, tercih=tercih, profil=profil, sinyal=sinyal, katman=katman, genislet=len(adaylar_puanli) < 40)
            if sonuc is not None:
                break
    else:
        sonuc = _cesitli_sec(adaylar_puanli, rng, gecmis, tercih=tercih, profil=profil, sinyal=sinyal, katman=katman)
    if iz is not None:
        iz.update(recete=kaynak[ana_kimlik(sonuc)], secenek=len(planlar))
    return [_model_sec(kayit, cinsiyet) for kayit in sonuc]


# ---------- önizleme sayfası ----------
if __name__ == "__main__":
    adlar = {"dis": "Dış giyim", "ust": "Üst", "alt": "Alt", "ayakkabi": "Ayakkabı", "aksesuar": "Aksesuar"}
    html = ['<!doctype html><html lang="tr"><meta charset="utf-8"><title>Katalog önizleme</title>'
            '<style>body{font-family:Segoe UI,Arial,sans-serif;margin:24px;background:#eef2f6;color:#223}'
            'h2{margin:28px 0 10px}.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(120px,1fr));gap:10px}'
            'figure{margin:0;background:#fff;border-radius:12px;padding:10px;text-align:center}'
            'svg{width:84px;height:84px}figcaption{font-size:12px;margin-top:4px}</style>'
            '<h1>Ne Giysem? - %d parça</h1>' % len(KATALOG)]
    for kat, baslik in adlar.items():
        html.append("<h2>%s</h2><div class='g'>" % baslik)
        html += ["<figure>%s<figcaption>%s</figcaption></figure>" % (k["svg"], k["ad"])
                 for k in KATALOG if k["kategori"] == kat]
        html.append("</div>")
    with open("onizleme.html", "w", encoding="utf-8") as f:
        f.write("".join(html))
    ornek = kombin_sec(8, "gunluk", "kadin", yagmur=60)
    print(len(KATALOG), "parça. Örnek kombin (8°, günlük, yağmurlu):", ", ".join(k["ad"] for k in ornek))
