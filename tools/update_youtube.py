#!/usr/bin/env python3
"""Refresh YouTube subscriber counts in src/site.html via the YouTube Data API v3.

Usage:  YT_API_KEY=... python3 tools/update_youtube.py
Every ['YouTube', N, 'https://www.youtube.com/@handle'] entry gets N replaced by the
channel's current (publicly rounded) subscriber count. Channels that can't be found,
hide their count, or would drop by more than half are left unchanged and reported.
"""
import json, os, re, sys, urllib.parse, urllib.request

KEY = os.environ.get('YT_API_KEY')
if not KEY:
    sys.exit('YT_API_KEY is not set')
P = os.path.join(os.path.dirname(__file__), '..', 'src', 'site.html')
src = open(P, encoding='utf-8').read()
pat = re.compile(r"\['YouTube',(\d+),'(https://www\.youtube\.com/(?:@|c/)([^'/?]+))'")

def subs(handle):
    q = urllib.parse.urlencode({'part': 'statistics', 'forHandle': handle, 'key': KEY})
    with urllib.request.urlopen('https://www.googleapis.com/youtube/v3/channels?' + q, timeout=20) as r:
        d = json.load(r)
    it = d.get('items') or []
    if not it:
        return None
    st = it[0]['statistics']
    if st.get('hiddenSubscriberCount'):
        return None
    return int(st['subscriberCount'])

cache, report, changed = {}, [], 0
def repl(m):
    global changed
    old, url, handle = int(m.group(1)), m.group(2), urllib.parse.unquote(m.group(3))
    if handle not in cache:
        try:
            cache[handle] = subs(handle)
        except Exception as e:
            cache[handle] = None
            report.append(f'ERROR  {handle}: {e}')
    new = cache[handle]
    if new is None:
        report.append(f'skip   {handle}: not found / hidden (kept {old})')
        return m.group(0)
    if new < old * 0.5:
        report.append(f'skip   {handle}: {old} -> {new} looks wrong (kept {old})')
        return m.group(0)
    if new != old:
        changed += 1
        report.append(f'update {handle}: {old} -> {new}')
    return f"['YouTube',{new},'{url}'"

out = pat.sub(repl, src)
open(P, 'w', encoding='utf-8').write(out)
print('\n'.join(report) or 'nothing to report')
print(f'{changed} channel(s) updated')
