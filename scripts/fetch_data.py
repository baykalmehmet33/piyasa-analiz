"""Yahoo Finance'ten günlük OHLC verisini çekip site/data.json dosyasına yazar."""
import json, time, urllib.request, urllib.parse, datetime, sys

SYMBOLS = {
    "NDX": "^NDX", "SPX": "^GSPC", "DJI": "^DJI", "XAU": "GC=F",
    "US10Y": "^TNX", "DXY": "DX-Y.NYB", "BRENT": "BZ=F",
}
# Seans öncesi/sonrası göstergesi için vadeli kontratlar
FUTURES = {"NDX": "NQ=F", "SPX": "ES=F", "DJI": "YM=F"}
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"


def fetch(sym, params=None):
    q = urllib.parse.urlencode(params or {"period1": 1104537600, "period2": int(time.time()), "interval": "1d", "includeAdjustedClose": "false"})
    last = None
    for host in ("query1", "query2"):
        for attempt in range(3):
            try:
                url = f"https://{host}.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(sym)}?{q}"
                req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
                with urllib.request.urlopen(req, timeout=30) as r:
                    return json.load(r)["chart"]["result"][0]
            except Exception as e:  # noqa
                last = e
                time.sleep(2 + attempt * 3)
    raise RuntimeError(f"{sym}: {last}")


def rows(res):
    q = res["indicators"]["quote"][0]
    off = res["meta"].get("gmtoffset", 0)
    out = {}
    for i, ts in enumerate(res["timestamp"]):
        c = q["close"][i]
        if c is None:
            continue
        d = datetime.datetime.utcfromtimestamp(ts + off).strftime("%Y-%m-%d")
        o, h, l = (q[k][i] if q[k][i] is not None else c for k in ("open", "high", "low"))
        h, l = max(h, o, c), min(l, o, c)
        out[d] = [d, round(o, 4), round(h, 4), round(l, 4), round(c, 4)]
    return sorted(out.values())


TR_OFFSET = 3 * 3600  # grafik saatleri TSİ gösterilsin


def intraday(sym, interval, rng):
    res = fetch(sym, {"range": rng, "interval": interval, "includePrePost": "false"})
    q = res["indicators"]["quote"][0]
    out = {}
    for i, ts in enumerate(res["timestamp"]):
        c = q["close"][i]
        if c is None:
            continue
        o, h, l = (q[k][i] if q[k][i] is not None else c for k in ("open", "high", "low"))
        h, l = max(h, o, c), min(l, o, c)
        t = ts + TR_OFFSET
        out[t] = [t, round(o, 4), round(h, 4), round(l, 4), round(c, 4)]
    rows_ = [out[k] for k in sorted(out)]
    # Yahoo seans kapanışında tek fiyatlık (O=H=L=C) ek bir bar ekliyor; at
    while len(rows_) > 1 and rows_[-1][1] == rows_[-1][2] == rows_[-1][3] == rows_[-1][4]:
        rows_.pop()
    return rows_


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "site/data.json"
    try:
        old = json.load(open(path))["data"]
    except Exception:
        old = {}
    data, failed = {}, []
    for k, s in SYMBOLS.items():
        try:
            data[k] = rows(fetch(s))
            print(k, len(data[k]), data[k][-1])
        except Exception as e:
            print("HATA", k, e)
            failed.append(k)
            if k in old:
                data[k] = old[k]
    futures = {}
    for k, s in FUTURES.items():
        try:
            m = fetch(s, {"range": "1d", "interval": "5m"})["meta"]
            price, prev = m.get("regularMarketPrice"), m.get("chartPreviousClose") or m.get("previousClose")
            if price and prev:
                futures[k] = {"sym": s, "price": round(price, 2), "prev": round(prev, 2), "time": m.get("regularMarketTime")}
                print("vadeli", k, futures[k])
        except Exception as e:
            print("HATA vadeli", k, e)
    if not data:
        sys.exit("Hiç veri alınamadı")
    for fname, interval, rng in (("data_h.json", "60m", "730d"), ("data_15m.json", "15m", "60d")):
        ipath = path.replace("data.json", fname)
        try:
            iold = json.load(open(ipath))["data"]
        except Exception:
            iold = {}
        idata = {}
        for k, s in SYMBOLS.items():
            try:
                idata[k] = intraday(s, interval, rng)
                print(interval, k, len(idata[k]), idata[k][-1])
            except Exception as e:
                print("HATA", interval, k, e)
                if k in iold:
                    idata[k] = iold[k]
        if idata:
            json.dump({"fetched": datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"), "tz": "Europe/Istanbul",
                       "interval": interval, "data": idata}, open(ipath, "w"), separators=(",", ":"))
    json.dump({"source": "Yahoo Finance", "fetched": datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
               "failed": failed, "futures": futures, "data": data}, open(path, "w"), separators=(",", ":"))


if __name__ == "__main__":
    main()
