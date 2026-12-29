# Reads current GMP from the IPO Guru API (key comes from a GitHub secret) and writes gmp.json
import json, os, sys, urllib.request, datetime
key = os.environ.get('IPOGURU_KEY', '').strip()
if not key:
    sys.exit('Secret IPOGURU_KEY is not set.')
req = urllib.request.Request('https://www.ipoguru.in/api/v2/gmp',
    headers={'X-API-KEY': key, 'Accept': 'application/json', 'User-Agent': 'MyShareMarketAI-personal'})
try:
    with urllib.request.urlopen(req, timeout=40) as r:
        body = json.load(r)
except urllib.error.HTTPError as e:
    sys.exit('IPO Guru replied with error %s: %s' % (e.code, e.read()[:300].decode('utf-8', 'replace')))
items = []
for d in body.get('data') or []:
    g = d.get('gmp') or {}
    try:
        p = float(g.get('price'))
    except (TypeError, ValueError):
        continue
    items.append({'n': str(d.get('name', '')), 'p': int(p) if p == int(p) else p})
if not items:
    rows = body.get('data')
    print('Reply fields:', sorted(body.keys()), 'plan:', body.get('plan'), 'count:', body.get('count'), 'data type:', type(rows).__name__)
    if isinstance(rows, list) and rows:
        print('First row:', json.dumps(rows[0])[:700])
    elif isinstance(rows, dict):
        print('Data fields:', sorted(rows.keys())[:20])
    sys.exit('No GMP rows received; gmp.json left as it was.')
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5, minutes=30)))
json.dump({'updated': now.strftime('%d %b, %H:%M'), 'source': 'ipoguru.in', 'items': items},
          open('gmp.json', 'w'), ensure_ascii=False)
print('GMP rows:', len(items))
