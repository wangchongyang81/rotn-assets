import sys
p, mode = sys.argv[1], sys.argv[2]
short, long_ = {'p':('P: ','positive:'), 'n':('N: ','negative:')}[mode]
out, f = [], False
for ln in open(p).read().split('\n'):
    if ln.startswith(short):
        out=[ln[len(short):].strip()]; break
    if ln.startswith(long_):
        f=True; rest=ln[len(long_):].strip()
        if rest: out.append(rest)
        continue
    if f:
        if ln.startswith(('positive:','negative:','P: ','N: ')): break
        if ln.strip(): out.append(ln.strip())
seen, keep = set(), []
for x in out:
    x=x.rstrip(',').strip()
    if x and x not in seen: seen.add(x); keep.append(x)
print(', '.join(keep))
