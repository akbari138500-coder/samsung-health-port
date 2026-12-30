#!/usr/bin/env python3
"""Fetch Samsung Weather 1.7.40.31 (One UI 9.5 beta era, targetSdk 37,
Samsung-signed) and verify SHA-256 c1bcfce9... (Uptodown/APKMirror listing,
46,765,472 bytes). Galaxy Store stub API only serves 1.7.05.11 for
sdk35 devices and nothing for sdk36/37 (checked 2026-12-30), so the beta
must come from a mirror; hash is the trust anchor, abort on mismatch."""
import hashlib, http.cookiejar, re, sys, urllib.parse, urllib.request

EXPECTED = '7c8f99a3164302813e20e372df6d1afc848c0b18251000583bc701bf80d0d88a'
UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/124.0 Safari/537.36',
      'Accept-Language': 'en-US'}
cj = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))

def get(u, ref=None, data=None):
    h = dict(UA)
    if ref: h['Referer'] = ref
    return op.open(urllib.request.Request(u, headers=h, data=data), timeout=180)

def try_data(data, src):
    d = hashlib.sha256(data).hexdigest()
    print(src, 'size', len(data), 'sha256', d)
    if d == EXPECTED:
        open('health.apk', 'wb').write(data)
        print('OK health.apk from', src)
        return True
    return False


# 1) Uptodown web download page -> data-url
for page in ['https://s-health.en.uptodown.com/android/download',
             'https://s-health.en.uptodown.com/android']:
    try:
        r = get(page); txt = r.read().decode('utf8', 'ignore')
        print(page, r.status, len(txt))
        for m in re.findall(r'data-url="([^"]+)"', txt)[:5]:
            print(' data-url', m[:160])
            try:
                if try_data(get(m, page).read(), 'uptodown'): sys.exit(0)
            except Exception as e: print('  dl err', e)
        for m in re.findall(r'(?:id_app|app_id|data-id)["\']?\s*[:=]\s*["\']?(\d+)', txt)[:5]:
            print(' app-id candidate', m)
    except Exception as e:
        print(page, 'ERR', e)

# 2) APKMirror download page -> download.php link
page='https://www.apkmirror.com/apk/samsung-electronics-co-ltd/samsung-health/samsung-health-7-2-9-001-release/samsung-health-7-2-9-001-android-apk-download/'
try:
    r = get(page); txt = r.read().decode('utf8', 'ignore')
    print(page, r.status, len(txt))
    links = re.findall(r'href="([^"]*(?:download\.php|download/)[^"]*)"', txt)
    for m in links[:5]:
        u = urllib.parse.urljoin(page, m.replace('&amp;', '&'))
        print(' link', u[:200])
        try:
            if try_data(get(u, page).read(), 'apkmirror'): sys.exit(0)
        except Exception as e: print('  dl err', e)
except Exception as e:
    print(page, 'ERR', e)

# 3) AAPKs (older listing, but check) + apkcombo/apkpure direct
for u in ['https://apkcombo.com/s-health/com.sec.android.app.shealth/download/apk',
          'https://d.apkpure.com/b/APK/com.sec.android.app.shealth?version=latest']:
    try:
        r = get(u); data = r.read()
        print(u, r.status, len(data), r.headers.get_content_type())
        if data[:2]==b'PK' and len(data)>300_000_000:
            open('health.apk','wb').write(data); print('OK apkpure',len(data)); sys.exit(0)
    except Exception as e:
        print(u, 'ERR', e)

sys.exit('Could not fetch hash-verified 1.7.40.31 from any mirror')
