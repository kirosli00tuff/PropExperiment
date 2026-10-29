import sys,json,re
codes="[quote removed: 47 words]".split()
assert len(codes)==47,len(codes)
rows=[l.rstrip('\n').split(' || ') for l in open(sys.argv[1])]
hdr=rows[0]
out={c:[] for c in codes}
for r in rows[1:]:
    if len(r)<12 or r[0] not in('CME','CBOT','NYMEX','COMEX','CBOT/CME','CME/CBOT'): continue
    for c in codes:
        if r[1]==c or r[3]==c:
            out[c].append(r)
for c in codes:
    print(c,len(out[c]),'|',' ;; '.join(' / '.join(x[:12]) for x in out[c])[:400])
json.dump(out,open(sys.argv[2],'w'))
