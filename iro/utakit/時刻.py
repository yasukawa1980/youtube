"""音声認識（文字ごとの時刻）を歌詞に当てて、36行の歌い始め・歌い終わりを出す。使い方: 時刻.py 2"""
import sys,os,re,json
from difflib import SequenceMatcher
R=os.path.dirname(os.path.abspath(__file__))+'/../'
def 歌詞(n):return [l.rstrip('\n').split('\t') for l in open(f'{R}IROのうた0{n}/歌詞.tsv') if '\t' in l]
def 認識(n):
    o=[]
    for l in open(f'{R}IROのうた0{n}/音声認識.txt'):
        m=re.match(r'([\d.]+)-([\d.]+) (.*)',l)
        if m:
            for c in m[3]:
                if c not in ' 。、':o.append((float(m[1]),float(m[2]),c))
    return o
def 当てる(n):
    L=歌詞(n);A=認識(n);同={'私':'わたし','君':'きみ','身':'実','班':'犯','花':'鼻','後':'跡'}
    正=lambda s:s.replace('わたし','私').replace('きみ','君').replace(' ','')
    s='';ix=[]
    for i,l in enumerate(L):
        for c in 正(l[1]):s+=c;ix.append(i)
    r=''.join(c for _,_,c in A);o=[[None,None,0,len(正(l[1]))] for l in L]
    for a,b,k in SequenceMatcher(None,s,r,autojunk=False).get_matching_blocks():
        for j in range(k):
            q=o[ix[a+j]];t=A[b+j]
            if q[0] is None:q[0]=t[0];q.append(a+j-ix.index(ix[a+j]))
            q[1]=t[1];q[2]+=1
    return L,o,A
if __name__=='__main__':
    for n in map(int,sys.argv[1:]):
        L,o,A=当てる(n);print('==',n)
        for l,q in zip(L,o):print(l[0],q[0],q[1],f'{q[2]}/{q[3]}','先頭ずれ',q[4] if len(q)>4 else '-',l[1])
