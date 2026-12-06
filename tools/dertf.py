import re,sys,os,glob,shutil
src,dst=sys.argv[1],sys.argv[2]
os.makedirs(dst,exist_ok=True)
def dertf(s):
    s=re.sub(r'\{\\fonttbl(\{[^{}]*\}|[^{}])*\}','',s)
    s=re.sub(r'\{\\\*\\generator[^{}]*\}','',s)
    s=re.sub(r'(\\[a-z]+-?\d*)\r?\n',r'\1 ',s); s=s.replace('\r','').replace('\n','')
    s=re.sub(r'^\{\\rtf1','',s); s=re.sub(r'\}[\s\x00]*$','',s)
    out=[];i=0
    sym={'par':'\n','line':'\n','tab':'\t','rquote':'’','lquote':'‘','ldblquote':'“','rdblquote':'”','bullet':'•','emdash':'—','endash':'–'}
    tok=re.compile(r"\\'([0-9a-fA-F]{2})|\\([{}\\])|\\([a-z]+)(-?\d+)? ?|([^\\]+)|(\\.)")
    for m in tok.finditer(s):
        if m.group(1): out.append(bytes([int(m.group(1),16)]).decode('cp1252',errors='replace'))
        elif m.group(2): out.append(m.group(2))
        elif m.group(3): out.append(sym.get(m.group(3),''))
        elif m.group(5): out.append(m.group(5))
    return ''.join(out)
for f in glob.glob(os.path.join(src,'*')):
    b=open(f,'rb').read(); s=b.decode('cp1252',errors='replace')
    n=os.path.basename(f)
    if s.startswith('{\\rtf'): s=dertf(s)
    open(os.path.join(dst,n),'w',encoding='utf-8').write(s)
