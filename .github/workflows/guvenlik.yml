import sys
import urllib.request

URL = "https://ne-giysem-theta.vercel.app"

GEREKLI_BASLIKLAR = [
    "Content-Security-Policy",
    "X-Content-Type-Options",
    "X-Frame-Options",
    "Referrer-Policy",
    "Permissions-Policy",
]

istek = urllib.request.Request(URL, headers={"User-Agent": "guvenlik-kontrol"})
with urllib.request.urlopen(istek, timeout=15) as yanit:
    basliklar = yanit.headers

eksikler = []
for ad in GEREKLI_BASLIKLAR:
    if basliklar.get(ad):
        print(f"VAR   {ad}")
    else:
        print(f"EKSIK {ad}")
        eksikler.append(ad)

if eksikler:
    print(f"\n{len(eksikler)} güvenlik başlığı eksik.")
    sys.exit(1)

print("\nTüm güvenlik başlıkları mevcut.")
