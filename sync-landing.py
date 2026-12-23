#!/usr/bin/env python3
"""Refresh the landing page's no-JavaScript fallback numbers from the files it serves.

Run before every push that changes the APK:
    python3 site/sync-landing.py
It reads version.json (the same file the page and the app read) and the byte size of
Mawaqit.apk, and rewrites the two fallback values in index.html. The page's own script
overrides both at load, so this only matters when JavaScript is off or the fetch fails,
but a stale fallback is still a lie to a stranger reading the source.
"""
import json, os, re, sys

here = os.path.dirname(os.path.abspath(__file__))
page = os.path.join(here, 'index.html')
vj = os.path.join(here, 'version.json')
apk = os.path.join(here, 'Mawaqit.apk')

if not os.path.exists(apk):
    sys.exit('Mawaqit.apk is not in %s' % here)
version = json.load(open(vj, encoding='utf-8'))['name']
mb = '%.1f' % (os.path.getsize(apk) / 1048576.0)

s = open(page, encoding='utf-8').read()
s2, n1 = re.subn(r'(<b id="ver">)[^<]*(</b>)', r'\g<1>%s\g<2>' % version, s)
s3, n2 = re.subn(r'(<b id="size">)[^<]*(</b>)', r'\g<1>%s\g<2>' % mb, s2)
if n1 != 1 or n2 != 1:
    sys.exit('expected one ver and one size element, got %d and %d' % (n1, n2))
open(page, 'w', encoding='utf-8').write(s3)
print('landing fallback -> version %s, size %s MB' % (version, mb))
