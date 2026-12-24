#!/usr/bin/env python3
"""Prove the landing page's button serves the file the page describes.

    python3 site/verify_landing.py            # against the local folder and the live asset
    python3 site/verify_landing.py --live     # against the live page instead of the local file

Checks, in order: the page's href equals version.json's apk field; that URL downloads and its
length and sha256 equal the APK in this folder; the version printed on the page equals
version.json's name. Exits non-zero on any mismatch.
"""
import hashlib, json, os, re, sys, urllib.request

here = os.path.dirname(os.path.abspath(__file__))
LIVE = 'https://ahmedelking200539-ctrl.github.io/mawaqit/'
use_live = '--live' in sys.argv

def get(url, method='GET', timeout=300):
    req = urllib.request.Request(url, method=method, headers={'User-Agent': 'mawaqit-verify'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.headers, (r.read() if method == 'GET' else b'')

meta = json.load(open(os.path.join(here, 'version.json'), encoding='utf-8'))
apk_local = os.path.join(here, 'Mawaqit.apk')
local_size = os.path.getsize(apk_local)
local_hash = hashlib.sha256(open(apk_local, 'rb').read()).hexdigest()

page = (LIVE if use_live else 'file://' + os.path.join(here, 'index.html'))
if use_live:
    status, _, body = get(LIVE + '?verify=1')
    html = body.decode('utf-8')
else:
    html = open(os.path.join(here, 'index.html'), encoding='utf-8').read()

href = re.search(r'<a class="dl" href="([^"]+)"', html).group(1)
shown_ver = re.search(r'<b id="ver">([^<]*)</b>', html).group(1)
shown_mb = re.search(r'<b id="size">([^<]*)</b>', html).group(1)

fails = []
if href != meta['apk']:
    fails.append('page href %s != version.json apk %s' % (href, meta.get('apk')))
if shown_ver != meta['name']:
    fails.append('page shows version %s != version.json name %s' % (shown_ver, meta['name']))

status, headers, body = get(href)
size = len(body)
sha = hashlib.sha256(body).hexdigest()
if status != 200:
    fails.append('button href returned HTTP %s' % status)
if size != local_size:
    fails.append('served %s bytes, local APK is %s' % (size, local_size))
if sha != local_hash:
    fails.append('served sha256 %s != local %s' % (sha, local_hash))
if 'Mawaqit-%s.apk' % meta['name'] not in href:
    fails.append('asset name in the URL does not carry version %s' % meta['name'])
if '%.1f' % (size / 1048576.0) != shown_mb:
    fails.append('page prints %s MB, served file is %.1f MB' % (shown_mb, size / 1048576.0))

print('page      : %s' % ('live ' + LIVE if use_live else 'local index.html'))
print('href      : %s' % href)
print('version   : page %s, version.json %s' % (shown_ver, meta['name']))
print('served    : %s bytes, sha256 %s' % (size, sha[:16]))
print('local apk : %s bytes, sha256 %s' % (local_size, local_hash[:16]))
print('size label: %s MB' % shown_mb)
if fails:
    print('FAIL')
    for f in fails:
        print('  - ' + f)
    sys.exit(1)
print('PASS: the button serves exactly the file the page describes')
