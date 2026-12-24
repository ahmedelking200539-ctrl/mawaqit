#!/usr/bin/env python3
"""Point the landing page at the file the button actually serves, and make its two numbers true.

Run before every push that changes the APK:
    python3 site/sync-landing.py

The button serves the GitHub Release asset for the current version, because GitHub counts
those downloads server-side. This script reads version.json, builds that asset URL, and
checks it with a HEAD: it must exist and its length must equal the APK in this folder, or
the script stops. Then it writes the button href and the no-JavaScript fallback numbers.

A browser cannot read a cross-origin asset's length, so the size is measured here, at
publish time, from the exact URL the button serves - never from the Pages copy.
"""
import json, os, re, sys, urllib.request

here = os.path.dirname(os.path.abspath(__file__))
page = os.path.join(here, 'index.html')
vj = os.path.join(here, 'version.json')
apk = os.path.join(here, 'Mawaqit.apk')
REPO = 'ahmedelking200539-ctrl/mawaqit'

if not os.path.exists(apk):
    sys.exit('Mawaqit.apk is not in %s' % here)

version = json.load(open(vj, encoding='utf-8'))['name']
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

mb = '%.1f' % (served / 1048576.0)
s = open(page, encoding='utf-8').read()
s, n1 = re.subn(r'(<b id="ver">)[^<]*(</b>)', r'\g<1>%s\g<2>' % version, s)
s, n2 = re.subn(r'(<b id="size">)[^<]*(</b>)', r'\g<1>%s\g<2>' % mb, s)
s, n3 = re.subn(r'(<a class="dl" href=")[^"]*(")', r'\g<1>%s\g<2>' % url, s)
if (n1, n2, n3) != (1, 1, 1):
    sys.exit('expected one ver, one size and one button href, got %s' % ((n1, n2, n3),))
open(page, 'w', encoding='utf-8').write(s)
print('landing -> version %s, %s MB, button %s' % (version, mb, url))
