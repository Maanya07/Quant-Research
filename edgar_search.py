import json, re, ssl, time, urllib.parse, urllib.request
try:
    import certifi; CTX = ssl.create_default_context(cafile=certifi.where())
except ImportError:
    CTX = None

UA = "user_name@northeastern.edu"
CIK = "0001100663"
QUERIES = [
    '"20+ Year Treasury Bond ETF"',
    '"7-10 Year Treasury Bond ETF"',
    '"1-3 Year Treasury Bond ETF"',
]
FUNDS = {"TLT": "20+ Year Treasury Bond ETF",
         "IEF": "7-10 Year Treasury Bond ETF",
         "SHY": "1-3 Year Treasury Bond ETF"}
KEYWORDS = ["valuation", "net asset value", "4:00 p.m.", "3:00 p.m.", "pricing"]

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    return urllib.request.urlopen(req, context=CTX).read()

seen = set()
for q in QUERIES:
    params = {"q": q, "dateRange": "custom", "startdt": "2020-11-01",
              "enddt": "2021-02-28", "ciks": CIK}
    data = json.loads(get("https://efts.sec.gov/LATEST/search-index?" + urllib.parse.urlencode(params)))
    hits = data.get("hits", {}).get("hits", [])
    print(f"\n=== {q}: {len(hits)} hits ===")
    for h in hits:
        adsh, fname = h["_id"].split(":", 1)
        if (adsh, fname) in seen:
            continue
        seen.add((adsh, fname))
        s = h.get("_source", {})
        link = f"https://www.sec.gov/Archives/edgar/data/{int(CIK)}/{adsh.replace('-', '')}/{fname}"
        time.sleep(1)
        text = re.sub(r"<[^>]+>", " ", get(link).decode("utf-8", "replace"))
        funds = [t for t, name in FUNDS.items() if name in text]
        if not funds:
            continue
        is_supp = "supplement dated" in text.lower()[:5000]
        kinds = [k for k in KEYWORDS if k in text.lower()]
        print(f"{s.get('file_date')} {s.get('form'):7} {'SUPPLEMENT' if is_supp else 'full doc  '} "
              f"funds={','.join(funds)} size={len(text)//1000}k keywords={kinds}\n   {link}")