import re,sys
def sub(path, pairs):
    s=open(path,encoding='utf-8').read()
    for a,b in pairs:
        if a not in s: print("NOT FOUND in",path,":",a[:70]); continue
        s=s.replace(a,b)
    open(path,'w',encoding='utf-8').write(s)
