import random, json, re, math, itertools
from solve import *
random.seed(2026)
LETTERS="ABCDEFGH"
# ---------- задание 1 ----------
def gen1(qpair):
    while True:
        perm=list(range(1,9)); random.shuffle(perm)   # буква -> номер
        m=dict(zip(LETTERS,perm))
        w={}
        for a,b in EDGES:
            w[tuple(sorted((m[a],m[b])))]=random.choice(range(5,31))
        ws=list(w.values())
        if len(set(ws))<9: continue
        a=solve1(w,qpair)
        if len(a)==1: return w,m,list(a)[0]
Q=[[("C","G"),("A","E")],[("B","A"),("F","D")],[("E","C"),("H","F")],[("A","H"),("E","G")]]
def qtext(q): return " и ".join(f"из пункта {a} в пункт {b}" for a,b in q)
# ---------- задание 4 ----------
def solve4w(known,n=3,maxlen=7):
    def ok(c,S): return all(not(c.startswith(s) or s.startswith(c)) for s in S)
    cand=sorted([format(i,'0%db'%l) for l in range(1,maxlen+1) for i in range(2**l) if ok(format(i,'0%db'%l),known)],key=lambda c:(len(c),c))
    best=[10**9,None]
    def rec(st,ch,tot):
        if len(ch)==n:
            if tot<best[0]: best[0]=tot;best[1]=list(ch)
            return
        for i in range(st,len(cand)):
            c=cand[i]
            if tot+len(c)>=best[0]: break
            if ok(c,ch): rec(i+1,ch+[c],tot+len(c))
    rec(0,[],0); return best
def gen4():
    while True:
        k=[]
        while len(k)<5:
            l=random.choice([2,3,3,4,4]); c=format(random.randrange(2**l),'0%db'%l)
            if all(not(c.startswith(s) or s.startswith(c)) for s in k): k.append(c)
        # проверим, что остальным трём буквам хватает места и задача нетривиальна
        t,w=solve4w(k)
        if 9<=t<=12 and len(set(map(len,k)))>=3: return k,t,w
# ---------- задание 11 ----------
def bits(M): return max(1,math.ceil(math.log2(M)))
def p_length(M,D,K,S):
    i=bits(M); R=S//K; assert R*K==S; P=R-D
    Lm=8*P//i; assert math.ceil(i*Lm/8)==P and math.ceil(i*(Lm+1)/8)>P
    return i,R,P,Lm
def p_alpha(L,D,K,S):
    R=S//K; assert R*K==S; P=R-D
    i=8*P//L; assert math.ceil(i*L/8)==P and math.ceil((i+1)*L/8)>P
    return R,P,i,2**i
T11=[
 dict(kind="len",M=62,D=12,K=40,S=1200,alpha="26 строчных и 26 заглавных латинских букв и 10 цифр"),
 dict(kind="alpha",L=10,D=9,K=60,S=960),
 dict(kind="len",M=76,D=8,K=50,S=1900,alpha="33 строчных и 33 заглавных русских буквы и 10 цифр"),
 dict(kind="alpha",L=12,D=14,K=40,S=1000),
]
COMMON=("Пароли кодируются посимвольно: все символы кодируются одинаковым и минимально возможным числом бит, "
        "а каждый пароль в базе занимает одинаковое и минимально возможное целое число байт. ")
def text11(t):
    if t["kind"]=="len":
        return (f"При регистрации в информационной системе каждый пользователь придумывает пароль одинаковой длины. "
         f"В пароле могут использоваться только следующие символы: {t['alpha']}. {COMMON}"
         f"Кроме пароля, для каждого пользователя в базе хранятся дополнительные сведения — {t['D']} байт на пользователя. "
         f"Для хранения данных о {t['K']} пользователях потребовалось {t['S']} байт. "
         f"Какую наибольшую длину (количество символов) может иметь пароль? В ответе запишите целое число.")
    return (f"При регистрации в информационной системе каждый пользователь придумывает пароль, состоящий ровно из {t['L']} символов. "
         f"Символы пароля берутся из некоторого алфавита, одного и того же для всех пользователей. {COMMON}"
         f"Кроме пароля, для каждого пользователя в базе хранятся дополнительные сведения — {t['D']} байт на пользователя. "
         f"Для хранения данных о {t['K']} пользователях потребовалось {t['S']} байт. "
         f"Какое наибольшее количество символов может содержаться в алфавите? В ответе запишите целое число.")
# ---------- задание 12 ----------
NUMS12=[1213,1366,1500,1627]
# ---------- сборка ----------
VARS={}
for v in range(1,5):
    w,m,a1=gen1(Q[v-1])
    k,a4,words=gen4()
    t=T11[v-1]
    if t["kind"]=="len": i,R,P,a11=p_length(t["M"],t["D"],t["K"],t["S"])
    else: R,P,i,a11=p_alpha(t["L"],t["D"],t["K"],t["S"])
    n12=NUMS12[v-1]; a12=mt(n12)
    letters4=["Г","Д","Е","Ж","З"]
    random.shuffle(letters4)  # порядок букв в таблице — алфавитный
    letters4=["Г","Д","Е","Ж","З"]
    VARS[v]=dict(w=w,m=m,a1=a1,q=Q[v-1],k=k,a4=a4,words=words,t11=t,a11=a11,i11=i,R=R,P=P,n12=n12,a12=a12)
    print(v,a1,a4,k,words,a11,n12,bin(n12)[2:],a12)
json.dump({str(v):{**{k:x for k,x in d.items() if k not in('w','m','q','t11')},'w':{f"{a}-{b}":x for (a,b),x in d['w'].items()},'m':d['m'],'q':d['q'],'t11':d['t11']} for v,d in VARS.items()},open('vars.json','w'),ensure_ascii=False)
