import re, sys, collections, json
path = sys.argv[1]
txt = open(path).read()
# split modules
mods = {}
order = []
for m in re.finditer(r'^[ \t]*module\s+(\S+)\s*\((.*?)^[ \t]*endmodule', txt, re.S|re.M):
    mods[m.group(1)] = m.group(0); order.append(m.group(1))
modnames = set(mods)
inst_re = re.compile(r'^\s*([A-Za-z_][\w$]*)\s+(\\?[\w$\\.\[\]/]+)\s*\(', re.M)
SEQ = re.compile(r'^(S?DFF\w*|DLH\w*|DLL\w*|CLKGATE\w*)$')
local = {}   # module -> Counter(celltype)  (leaf cells)
child = {}   # module -> Counter(child module)
inst_lines = {}  # module -> list of (master, inst)
kw = {'module','input','output','inout','wire','assign','endmodule','reg','supply0','supply1','tri'}
for name, body in mods.items():
    lc = collections.Counter(); cc = collections.Counter(); il=[]
    for m in inst_re.finditer(body):
        master, inst = m.group(1), m.group(2)
        if master in kw: continue
        if master in modnames: cc[master]+=1; il.append((master,inst))
        else: lc[master]+=1; il.append((master,inst))
    local[name]=lc; child[name]=cc; inst_lines[name]=il
# find top
referenced = set(c for cc in child.values() for c in cc)
tops = [m for m in order if m not in referenced]
print("TOPS", tops)
top = 'mempool_tile_wrap' if 'mempool_tile_wrap' in mods else tops[-1]
sys.setrecursionlimit(10000)
memo = {}
def hier(m):
    if m in memo: return memo[m]
    tot = collections.Counter(local[m])
    for c,n in child[m].items():
        for k,v in hier(c).items(): tot[k]+=v*n
    memo[m]=tot; return tot
tot = hier(top)
seq = {k:v for k,v in tot.items() if SEQ.match(k)}
print("TOP USED", top)
print("hier flat seq cells:", seq, "sum DFF*:", sum(v for k,v in seq.items() if k.startswith(('DFF','SDFF'))))
print("hier fakeram:", {k:v for k,v in tot.items() if k.startswith('fakeram')})
print("total leaf cells (flat):", sum(tot.values()))
# per-instance path listing of fakeram
paths=[]
def walk(m, prefix):
    for master,inst in inst_lines[m]:
        if master.startswith('fakeram'):
            paths.append((prefix+inst, master, m))
        elif master in modnames:
            walk(master, prefix+inst+'/')
walk(top,'')
json.dump({'top':top,'paths':paths,'seq':seq,'flat':tot}, open('netlist_summary.json','w'), indent=1)
for p in paths: print(p)
print("top-level children:")
for c,n in child[top].items(): print("  ",c,n)
