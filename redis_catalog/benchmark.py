import requests, time, statistics
BASE = 'http://127.0.0.1:5000'
misses, hits = [], []
with requests.Session() as s:
    for _ in range(20):
        s.post(BASE+'/cache/invalidate', timeout=10).raise_for_status()
        for expected, samples in [('MISS', misses), ('HIT', hits)]:
            start = time.perf_counter()
            r = s.get(BASE+'/products', timeout=10)
            elapsed = (time.perf_counter()-start)*1000
            r.raise_for_status()
            assert r.headers.get('X-Cache') == expected, r.headers
            samples.append(elapsed)
    m, h = statistics.mean(misses), statistics.mean(hits)
    print(f'Mean MISS: {m:.3f} ms\nMean HIT: {h:.3f} ms\nLatency reduction: {(m-h)/m*100:.2f}%')
