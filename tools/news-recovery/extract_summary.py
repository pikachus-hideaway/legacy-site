import re,glob,html,sys,os,datetime
os.chdir(sys.argv[1])
D=r'[A-Z][a-z]{2,9}\.? ?\d{1,2}(?:st|nd|rd|th)?, ?\d{4}'
H=re.compile(r'((?:Pokemon News|Holiday Notice|Update|News):\s*(.{0,120}?)\s*/?\s*('+D+r'))')
FIX={'Feburary':'February','Janurary':'January','Sept':'September','Augest':'August'}
def k(d):
    for a,b in FIX.items(): d=re.sub(r'\b'+a+r'\b',b,d)
    d=re.sub(r'(\d)(st|nd|rd|th)',r'\1',d).replace('.','')
    d=re.sub(r' ?, ?',', ',d)
    try: return datetime.datetime.strptime(d,'%B %d, %Y')
    except ValueError: return None
out=['# Wayback news recovery - summary','','Source: CDX for freewebs.com/pikap0w3r2/ (www. variant identical, 563 rows). webs.com/pikap0w3r2/ returned no rows; pikahideaway.pi.funpic.org/ CDX returned HTTP 503 on every retry (0s/5s/15s/45s).','Downloaded every distinct-digest 200 text/html capture of the site root, index.htm and index2.htm. No indexnews*/News* page was ever captured with status 200 (only 2015 404s and 2019 410s).','']
alld={}; bad=[]
for f in sorted(glob.glob('*_*.htm')):
    t=open(f,encoding='latin-1').read()
    txt=html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?is)<(script|style).*?</\1>','',t)))
    txt=re.sub(r'\s+',' ',txt)
    ts=f[:14]; cap=f'{ts[:4]}-{ts[4:6]}-{ts[6:8]}'
    posts=[]
    for m in H.finditer(txt):
        dt=k(m.group(3))
        if not dt: bad.append((f,m.group(1))); continue
        posts.append((dt,m.group(3),m.group(2).strip(' /')))
    nsig=len(re.findall(r'Update by:|Updated by:',txt))
    out.append(f'## {f}  (captured {cap})')
    if not posts: out.append('- no news posts (splash/frame/closing page)')
    for dt,d,tt in posts:
        out.append(f'- {dt:%Y-%m-%d} ({d}) - {tt}'); alld.setdefault(dt,set()).add(tt)
    if nsig and nsig!=len(posts): out.append(f'- note: {nsig} "Update(d) by" signatures vs {len(posts)} dated headlines')
    out.append('')
out.append('## All distinct post dates')
for dt in sorted(alld): out.append(f'- {dt:%Y-%m-%d} - '+' | '.join(sorted(alld[dt])))
if bad: out+=['','## Unparsed headlines']+[f'- {f}: {b}' for f,b in bad]
open('SUMMARY.md','w',encoding='utf-8').write('\n'.join(out)+'\n')
