#!/usr/bin/env python3
"""Build an iPhone-vertical DAILY FOOTBALL PDF from openly reusable fixture data."""
from datetime import datetime, timezone
from pathlib import Path
import json, urllib.request
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs' / 'latest.pdf'
DATA_DIR = ROOT / 'data'
SEASON = '2026-27'
LEAGUES = [
    ('en.1', 'PREMIER LEAGUE', 'İNGİLTERE'),
    ('es.1', 'LALIGA', 'İSPANYA'),
    ('it.1', 'SERIE A', 'İTALYA'),
    ('de.1', 'BUNDESLIGA', 'ALMANYA'),
    ('fr.1', 'LIGUE 1', 'FRANSA'),
]
W, H = 432, 768
BG, PANEL, MUTED, LIME, BLUE = map(HexColor, ['#07101D','#142338','#91A2B8','#C6F36B','#6CB7FF'])

def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent':'DailyFootballOpenDataReport/1.0'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode('utf-8'))

def score(m):
    s = m.get('score') or {}
    v = s.get('ft') or s.get('regular')
    return v if isinstance(v, list) and len(v) == 2 else None

def standings(matches):
    t = {}
    for m in matches:
        s = score(m)
        if not s: continue
        a,b = m.get('team1','?'),m.get('team2','?')
        for n in (a,b): t.setdefault(n, {'p':0,'w':0,'d':0,'l':0,'gf':0,'ga':0,'pts':0})
        x,y = int(s[0]),int(s[1])
        t[a]['p']+=1; t[b]['p']+=1; t[a]['gf']+=x; t[a]['ga']+=y; t[b]['gf']+=y; t[b]['ga']+=x
        if x>y: t[a]['w']+=1; t[a]['pts']+=3; t[b]['l']+=1
        elif y>x: t[b]['w']+=1; t[b]['pts']+=3; t[a]['l']+=1
        else: t[a]['d']+=1; t[b]['d']+=1; t[a]['pts']+=1; t[b]['pts']+=1
    return sorted(t.items(), key=lambda z:(-z[1]['pts'],-(z[1]['gf']-z[1]['ga']),-z[1]['gf']))

font_path = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
bold_path = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
pdfmetrics.registerFont(TTFont('DV', font_path))
pdfmetrics.registerFont(TTFont('DVB', bold_path))
now = datetime.now(timezone.utc)
local_day = now.strftime('%d.%m.%Y')
DATA_DIR.mkdir(exist_ok=True); OUT.parent.mkdir(exist_ok=True)
loaded, errors = [], []
for code, name, country in LEAGUES:
    url = f'https://raw.githubusercontent.com/openfootball/football.json/master/{SEASON}/{code}.json'
    try:
        data = fetch(url); ms = data.get('matches', [])
        loaded.append({'code':code,'name':name,'country':country,'matches':ms,'url':url})
        (DATA_DIR/f'{code}.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    except Exception as e:
        errors.append(f'{name}: {type(e).__name__}: {e}')

c = canvas.Canvas(str(OUT), pagesize=(W,H))
def page(kicker, title, subtitle=''):
    c.setFillColor(BG); c.rect(0,0,W,H,fill=1,stroke=0)
    c.setFillColor(LIME); c.setFont('DVB',9); c.drawString(30,H-38,'● DAILY FOOTBALL')
    c.setFillColor(MUTED); c.setFont('DV',7); c.drawRightString(W-30,H-38,'MORNING DASHBOARD  /  '+local_day)
    c.setFillColor(MUTED); c.setFont('DVB',8); c.drawString(30,H-86,kicker)
    c.setFillColor(white); c.setFont('DVB',25); c.drawString(30,H-121,title)
    if subtitle:
        c.setFillColor(MUTED); c.setFont('DV',8); c.drawString(30,H-143,subtitle)

def panel(y, h, title):
    c.setFillColor(PANEL); c.roundRect(25,y,W-50,h,12,fill=1,stroke=0)
    c.setFillColor(LIME); c.setFont('DVB',9); c.drawString(40,y+h-22,title)

def txt(x,y,s,size=8,color=white,font='DV'):
    c.setFillColor(color); c.setFont(font,size); c.drawString(x,y,str(s)[:68])

# Page 1: executive overview
page('FOOTBALL INTELLIGENCE / 01','Futbol Sabah','Açık veri kaynaklarına dayalı günlük görünüm')
panel(430,205,'VERİ DURUMU')
txt(42,585,f'Kontrol edilen lig: {len(loaded)} / {len(LEAGUES)}',12,LIME,'DVB')
txt(42,560,f'İndirme zamanı (UTC): {now.strftime("%H:%M")}',8)
txt(42,540,'Kaynak: OpenFootball / football.json · CC0 1.0',8,BLUE)
txt(42,505,'Bu rapor canlı skor servisi değildir.',9,white,'DVB')
txt(42,485,'Eksik veya doğrulanamayan veri gösterilmez.',8)
if errors:
    yy=455
    for e in errors[:5]: txt(42,yy,'• '+e,7,HexColor('#FF9B9B')); yy-=16
panel(185,210,'GÜNÜN MAÇ RADARI')
all_matches=[(l,m) for l in loaded for m in l['matches']]
today=now.date().isoformat()
todays=[(l,m) for l,m in all_matches if m.get('date')==today]
if not todays: txt(42,340,'Kaynakta bugün için maç kaydı bulunamadı.',9)
for i,(l,m) in enumerate(todays[:7]):
    yy=320-i*22
    txt(42,yy,f"{m.get('team1','?')}  -  {m.get('team2','?')}",8)
    sc=score(m); txt(W-55,yy,(f'{sc[0]}-{sc[1]}' if sc else 'VS'),8,LIME,'DVB')
c.setFillColor(MUTED); c.setFont('DV',7); c.drawString(30,30,'Kaynak kapsamı sınırlıdır · Resmî lig tabloları yerine oynanan maçlardan türetilen tablo kullanılır.')
c.showPage()

# One page per league
for l in loaded:
    page('AVRUPA / LİG RAPORU',l['name'],l['country']+' · OpenFootball açık veri')
    ms=l['matches']; played=[m for m in ms if score(m)]
    panel(440,190,'SONUÇLARDAN TÜRETİLEN İLK 8')
    rank=standings(ms)
    if not rank: txt(42,585,'Henüz oynanmış maç verisi bulunamadı.',9)
    for i,(team,st) in enumerate(rank[:8]):
        yy=595-i*18
        txt(42,yy,f'{i+1:>2}. {team}',8)
        txt(275,yy,f"O {st['p']}   AV {st['gf']-st['ga']:+}   P {st['pts']}",7,LIME,'DVB')
    panel(195,210,'YAKLAŞAN / SON MAÇ KAYITLARI')
    recent=sorted(ms,key=lambda m:m.get('date',''))[-8:]
    for i,m in enumerate(reversed(recent)):
        yy=350-i*18; sc=score(m)
        txt(42,yy,f"{m.get('date','')}  {m.get('team1','?')} - {m.get('team2','?')}",7)
        txt(365,yy,(f'{sc[0]}:{sc[1]}' if sc else 'VS'),7,LIME,'DVB')
    c.setFillColor(MUTED); c.setFont('DV',6); c.drawString(30,30,'Tablo resmî lig sıralaması değildir; yalnızca indirilen maç sonuçlarından hesaplanmıştır.')
    c.showPage()

# Transparency page
page('KAPSAM / KAYNAKLAR','Veri notları','Doğrulanmayan bölümler rapora eklenmez')
notes=[
 'Türkiye Süper Lig / 1. Lig: uygun ücretsiz yeniden kullanım akışı henüz bağlanmadı.',
 'UEFA kulüp turnuvaları: ayrı, doğrulanmış veri kaynağı bekleniyor.',
 'Beşiktaş kadro, sakatlık ve oyuncu verileri: doğrulanmış kaynak bekleniyor.',
 'Haberler: lisans ve kaynak doğrulaması yapılmadan içerik kopyalanmaz.',
 'Bu prototipte yalnızca OpenFootball 2026-27 JSON kayıtları kullanılır.',
 'Veri kaynağı eksikse ilgili bölüm eksik olarak bırakılır; tahmin üretilmez.'
]
y=H-195
for n in notes:
    c.setFillColor(PANEL); c.roundRect(28,y-28,W-56,42,8,fill=1,stroke=0)
    txt(42,y-10,'• '+n,7,white); y-=58
c.setFillColor(BLUE); c.setFont('DV',7); c.drawString(30,70,'Kaynak: github.com/openfootball/football.json · CC0 1.0')
c.save()
print(f'Generated {OUT} ({OUT.stat().st_size} bytes); leagues={len(loaded)} errors={len(errors)}')
