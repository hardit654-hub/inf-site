import itertools, math
SALT="inf-kr"
def h(s):
    x=0x811c9dc5
    for c in s:
        x^=ord(c); x=(x*0x01000193)&0xffffffff
    return format(x,'x')
EDGES=[("B","H"),("B","A"),("A","H"),("A","E"),("H","F"),("F","G"),("F","D"),("D","C"),("G","C"),("E","G"),("E","C")]
L="ABCDEFGH"
def solve1(w,q):
    # w: {(i,j):d} 1..8 ; q: [("B","H"),("A","E")]
    adj={frozenset(k) for k in w}
    ans=set()
    for p in itertools.permutations(range(1,9)):
        m=dict(zip(L,p))
        if {frozenset((m[a],m[b])) for a,b in EDGES}==adj:
            ans.add(sum(w[tuple(sorted((m[a],m[b])))] for a,b in q))
    return ans
def solve4(known,n_unk=3,maxlen=7):
    # known: list of codes; min total length of n_unk new codewords s.t. prefix-free all
    def ok(c,S): return all(not(c.startswith(s) or s.startswith(c)) for s in S)
    words=[format(i,'0%db'%l) for l in range(1,maxlen+1) for i in range(2**l)]
    cand=[c for c in words if ok(c,known)]
    best=[10**9]
    def rec(start,chosen,tot):
        if len(chosen)==n_unk:
            best[0]=min(best[0],tot);return
        for idx in range(start,len(cand)):
            c=cand[idx]
            if tot+len(c)>=best[0]: continue
            if ok(c,chosen): rec(idx+1,chosen+[c],tot+len(c))
    # sort cand by length
    cand.sort(key=len)
    rec(0,[],0)
    return best[0]
def solve11_serial(alpha,n,mb):
    i=math.ceil(math.log2(alpha+10)); N=int(n.replace(' ',''))
    b=1
    while N*b<=mb*2**20: b+=1
    # min L with ceil(i*L/8)==b ... (min length giving b bytes)
    Lm=1
    while math.ceil(i*Lm/8)<b: Lm+=1
    return Lm
def mt(num):
    t=list(bin(num)[2:]); tape=['']+t+['']  # '' = λ
    pos=0; q=0
    P={(0,''):('',1,1),
       (1,''):('',-1,2),(1,'0'):('0',1,1),(1,'1'):('1',1,1),
       (2,'0'):('',-1,3),(2,'1'):('',-1,3),
       (3,''):None,(3,'0'):('',0,'S'),(3,'1'):('1',0,'S')}
    # q3 λ: empty cell — по таблице ничего нет
    while True:
        s=tape[pos] if 0<=pos<len(tape) else ''
        cmd=P.get((q,s))
        if cmd is None: break
        w,d,nq=cmd
        if 0<=pos<len(tape): tape[pos]=w
        pos+=d
        if nq=='S': break
        q=nq
    r=''.join(tape)
    return int(r,2) if r else None
if __name__=="__main__":
    V={1:{"t1":{"1-5":9,"1-6":15,"1-7":25,"2-3":21,"2-4":24,"2-8":6,"3-7":18,"3-8":17,"4-7":13,"5-6":27,"5-8":11},"t4":["11","1000","010","1001","011"],"t11":(62,"5 895 222",23),"t12":1097},
       2:{"t1":{"1-5":9,"1-6":16,"1-7":23,"2-3":21,"2-4":22,"2-8":6,"3-7":18,"3-8":19,"4-7":13,"5-6":27,"5-8":14},"t4":["00","010","011","100","1010"],"t11":(58,"4 895 222",26),"t12":1161}}
    KEY={"1":{"1":"488fac22","4":"d4cf907a","11":"24a338e6","12":"d242fe59"},"2":{"1":"7cb6071a","4":"ba57c46d","11":"cd52136c","12":"fff15900"}}
    for v,d in V.items():
        w={tuple(map(int,k.split('-'))):x for k,x in d["t1"].items()}
        a1=solve1(w,[("B","H"),("A","E")]); a4=solve4(d["t4"]); a11=solve11_serial(*d["t11"]); a12=mt(d["t12"])
        print(v,a1,a4,a11,a12)
        for n,a in ((1,list(a1)[0] if len(a1)==1 else None),(4,a4),(11,a11),(12,a12)):
            print(' ',n,a,h(f"{SALT}|{v}|{n}|{a}")==KEY[str(v)][str(n)])
