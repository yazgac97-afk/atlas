"""PC (Windows) için yerel web paketi: aynı web/index.html ve web/data, internet gerektirmez.
Kurulum paketi değildir; klasör açılıp başlatıcıyla ya da index.html'e çift tıklanarak Edge/Chrome'da açılır.
Kullanım: python3 pc/build_pc.py  ->  dist/BedenDiliAtlasi-PC-<sürüm>.zip"""
import os, re, shutil, zipfile
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VN = open(os.path.join(KOK, 'VERSION')).read().strip()
AD = f'BedenDiliAtlasi-PC-{VN}'
O = os.path.join(KOK, 'build_pc', AD)
shutil.rmtree(os.path.join(KOK, 'build_pc'), ignore_errors=True); os.makedirs(O + '/data')
h = open(os.path.join(KOK, 'web', 'index.html'), encoding='utf-8').read()
h = re.sub(r'<link rel="preconnect"[^>]*>\n?', '', h); h = re.sub(r'<link href="https://fonts.googleapis.com[^>]*>\n?', '', h)
bas = ('<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
       '<style>html,body{margin:0}img{max-width:100%}[hidden]{display:none!important}</style><script>window.PC_YEREL=true</script></head><body>')
open(O + '/index.html', 'w', encoding='utf-8').write(bas + h + '</body></html>')
for f in os.listdir(os.path.join(KOK, 'web', 'data')):
    shutil.copy(os.path.join(KOK, 'web', 'data', f), O + '/data/' + f)
bat = r'''@echo off
rem Beden Dili Atlasi - yerel PC surumu. Edge'i uygulama penceresinde acar; Edge yoksa varsayilan tarayicida acar.
set "HEDEF=%~dp0index.html"
set "URL=file:///%HEDEF:\=/%"
set "EDGE=%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe"
if not exist "%EDGE%" set "EDGE=%ProgramFiles%\Microsoft\Edge\Application\msedge.exe"
if exist "%EDGE%" (
  start "" "%EDGE%" --app="%URL%"
) else (
  start "" "%HEDEF%"
)
'''
open(O + '/Atlas-Baslat.bat', 'w', newline='\r\n', encoding='ascii').write(bat)
oku = f'''Beden Dili Atlası {VN} · PC (yerel web sürümü)

Bu bir kurulum paketi değil. Klasörü bir yere çıkar (ör. Belgeler), sonra:
  1) "Atlas-Baslat.bat" dosyasına çift tıkla: Microsoft Edge uygulama penceresinde açılır.
     Windows "Windows protected your PC" derse: "More info" → "Run anyway".
  2) Ya da "index.html" dosyasına çift tıkla: varsayılan tarayıcıda açılır.

İnternet gerekmez. Dersler, görsel test, kartlar, arama ve ilerleme bu bilgisayarda çalışır.
AI koç için internet ve kendi Anthropic API anahtarın gerekir (Ayarlar).

İlerleme bu bilgisayardaki tarayıcının yerel deposunda durur. Telefondaki ilerleme buraya kendiliğinden gelmez:
telefonda Ayarlar → İlerlemeyi dışa aktar → metni kendine gönder; burada Ayarlar → Dosyadan devam et → yapıştır.
Klasörü taşırsan ya da başka tarayıcıda açarsan ilerleme o tarayıcıda boş başlar; önce dışa aktar.

Kitap içerikleri kişisel çalışma içindir; bu klasörü paylaşma.
'''
open(O + '/BENIOKU.txt', 'w', encoding='utf-8-sig', newline='\r\n').write(oku)
os.makedirs(os.path.join(KOK, 'dist'), exist_ok=True)
z = os.path.join(KOK, 'dist', AD + '.zip')
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
    for k, _, fs in os.walk(O):
        for f in sorted(fs):
            y = os.path.join(k, f); zf.write(y, os.path.join(AD, os.path.relpath(y, O)))
print(z, os.path.getsize(z))
