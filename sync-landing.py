#!/usr/bin/env python3
"""Publish the exact download URL, then make the landing page describe the file it serves.

Run before every push that changes the APK:
    python3 site/sync-landing.py   (or bash site/publish-release.sh, which calls it)

1. Reads version.json, builds the GitHub Release asset URL for the current version.
2. HEADs it. It must be reachable and its content-length must equal the APK in this folder,
   or this script stops rather than pointing the button at a different or missing file.
3. Writes that exact URL into version.json and version.js as an "apk" field. code, name and
   url are left exactly as they are: installed apps read them for the update check.
4. Writes the button href and the no-JavaScript fallback numbers into index.html.

The page never assembles the asset path itself; it uses the apk field, so a release named
differently cannot give a dead button that still looks fine.
"""
import json, os, re, sys, urllib.request

here = os.path.dirname(os.path.abspath(__file__))
page = os.path.join(here, 'index.html')
vj = os.path.join(here, 'version.json')
vjs = os.path.join(here, 'version.js')
apk = os.path.join(here, 'Mawaqit.apk')
REPO = 'ahmedelking200539-ctrl/mawaqit'

if not os.path.exists(apk):
    sys.exit('Mawaqit.apk is not in %s' % here)

meta = json.load(open(vj, encoding='utf-8'))
version = meta['name']
local = os.path.getsize(apk)
url = 'https://github.com/%s/releases/download/v%s/Mawaqit-%s.apk' % (REPO, version, version)

req = urllib.request.Request(url, method='HEAD', headers={'User-Agent': 'mawaqit-site-sync'})
try:
    with urllib.request.urlopen(req, timeout=60) as r:
        served = int(r.headers.get('content-length') or 0)
        status = r.status
except Exception as e:
    sys.exit('release asset %s is not reachable (%s). Publish the release first:\n'
             '    bash site/publish-release.sh' % (url, e))
if status != 200 or served != local:
    sys.exit('release asset length %s does not match the APK here (%s): refusing to point the '
             'button at a different file than the one we tested' % (served, local))

# 1. the exact URL travels in the data, not in the page's imagination
meta['apk'] = url
order = ['code', 'name', 'url', 'apk']
out = {k: meta[k] for k in order if k in meta}
for k in meta:
    out.setdefault(k, meta[k])
open(vj, 'w', encoding='utf-8').write(json.dumps(out) + '\n')
open(vjs, 'w', encoding='utf-8').write('window.__MQ_LATEST = ' + json.dumps(out) + ';\n')

# 2. the page's own numbers
mb = '%.1f' % (served / 1048576.0)
s = open(page, encoding='utf-8').read()
s, n1 = re.subn(r'(<b id="ver">)[^<]*(</b>)', r'\g<1>%s\g<2>' % version, s)
s, n2 = re.subn(r'(<b id="size">)[^<]*(</b>)', r'\g<1>%s\g<2>' % mb, s)
s, n3 = re.subn(r'(<a class="dl" href=")[^"]*(")', r'\g<1>%s\g<2>' % url, s)
if (n1, n2, n3) != (1, 1, 1):
    sys.exit('expected one ver, one size and one button href, got %s' % ((n1, n2, n3),))
open(page, 'w', encoding='utf-8').write(s)
print('landing -> version %s, %s MB' % (version, mb))
print('version.json/version.js apk -> %s' % url)
