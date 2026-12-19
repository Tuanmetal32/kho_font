#!/usr/bin/env python3
"""Tim font TCVN3/VNI/VPS/VietWare... tren nhieu nguon, tai ve thu muc tam, loc trung voi kho. Chay: python3 -I timfont.py WORKDIR"""
import sys,os,re,json,time,subprocess,hashlib,csv,urllib.parse,urllib.request,shutil,collections
W=os.path.abspath(sys.argv[1]); os.makedirs(W,exist_ok=True)
RAW=f'{W}/raw'; EXT=f'{W}/ext'; os.makedirs(RAW,exist_ok=True); os.makedirs(EXT,exist_ok=True)
LOG=open(f'{W}/log.txt','a',buffering=1)
def log(*a): print(time.strftime('%H:%M:%S'),*a,file=LOG)
LEG=re.compile(r'(^|[\s._\-/])(vn|vni|vps|vietware|svn|vk|bk|vscii|viscii|tcvn|abc|vnt|vnarial|vntime)',re.I)
FONTEXT=('.ttf','.otf'); ARC=('.zip','.rar','.7z','.tar.gz','.tgz')
def sh(c,t=300):
    try: return subprocess.run(c,capture_output=True,text=True,timeout=t).stdout
    except Exception as e: log('ERR',c[:3],e); return ''
def dl(url,dst,cap=150e6):
    if os.path.exists(dst) and os.path.getsize(dst)>0: return True
    os.makedirs(os.path.dirname(dst),exist_ok=True)
    try:
        r=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=60)
        n=int(r.headers.get('Content-Length') or 0)
        if n>cap: log('skip big',url,n); return False
        with open(dst,'wb') as f: shutil.copyfileobj(r,f)
        return True
    except Exception as e: log('dl fail',url[:100],e); return False
# ---------- 1. GitHub
GQ=['tcvn3','tcvn','vntime','vni-fonts','vnifonts','vps-fonts','vietware','vnfonts','vn-fonts','vietnamese-fonts','vietfonts','font-tcvn3','tcvn3-fonts','unikey','vietkey','winvnkey','viscii','vnarial','font-viet','fontviet','bofont','vnfont','vietnamfonts','vietnamese-font','ttf-vietnamese','vietnam-font','legacy-fonts-vietnamese','abc-font','vnthuphap','svn-fonts']
repos={}
for q in GQ:
    out=sh(['gh','search','repos',q,'--limit','30','--json','fullName,size,description'])
    try:
        for r in json.loads(out or '[]'):
            if r['size']>150: repos[r['fullName']]=r
    except Exception: pass
    log('gh query',q,len(repos)); time.sleep(8)
cand_urls=[]  # (src,url,dst)
for rn in sorted(repos):
    t=sh(['gh','api',f'repos/{rn}/git/trees/HEAD?recursive=1','--jq','.tree[]|select(.type=="blob")|"\\(.size)\\t\\(.path)"'])
    fonts=[];arcs=[]
    for l in t.splitlines():
        try: sz,p=l.split('\t',1)
        except ValueError: continue
        lp=p.lower()
        if lp.endswith(FONTEXT) and int(sz)<30e6: fonts.append(p)
        elif lp.endswith(ARC) and int(sz)<100e6: arcs.append(p)
    log('repo',rn,len(fonts),'fonts',len(arcs),'arcs')
    legacy_repo=bool(LEG.search(rn)) or bool(LEG.search(repos[rn].get('description') or ''))
    if len(fonts)>400 and not legacy_repo: continue
    for p in fonts+arcs:
        cand_urls.append(('gh_'+rn.replace('/','_'),f'https://raw.githubusercontent.com/{rn}/HEAD/'+urllib.parse.quote(p),f'{RAW}/gh_{rn.replace("/","_")}/{p}'))
    time.sleep(1)
# ---------- 2. archive.org
AQ=['tcvn3 fonts','vni fonts vietnamese','vietnamese fonts tcvn','vntime font','bo font viet','font tieng viet vni tcvn3','vietnamese fonts collection','vps fonts vietnamese','vietware fonts','abc fonts vietnamese']
seen=set()
for q in AQ:
    u='https://archive.org/advancedsearch.php?'+urllib.parse.urlencode({'q':q,'fl[]':'identifier','rows':'15','output':'json'})
    try: ids=[d['identifier'] for d in json.load(urllib.request.urlopen(u,timeout=60))['response']['docs']]
    except Exception as e: log('ia fail',q,e); continue
    for i in ids:
        if i in seen: continue
        seen.add(i)
        try: md=json.load(urllib.request.urlopen(f'https://archive.org/metadata/{i}',timeout=60))
        except Exception: continue
        title=str(md.get('metadata',{}).get('title',''))
        for f in md.get('files',[]):
            n=f['name']; ln=n.lower(); sz=int(f.get('size') or 0)
            if sz>150e6 or sz==0: continue
            if ln.endswith(FONTEXT) or (ln.endswith(ARC) and (LEG.search(n) or LEG.search(title) or 'font' in (ln+title.lower()))):
                cand_urls.append(('ia_'+i,f'https://archive.org/download/{i}/'+urllib.parse.quote(n),f'{RAW}/ia_{i}/{n}'))
    log('ia',q,len(seen)); time.sleep(2)
# ---------- 3. SourceForge (trang file cac du an bo go/font)
for proj in ['winvnkey','unikey','vietkey','vntex','vietunicode','vnfonts','vietfonts','vietpad']:
    try: html=urllib.request.urlopen(urllib.request.Request(f'https://sourceforge.net/projects/{proj}/files/',headers={'User-Agent':'Mozilla/5.0'}),timeout=60).read().decode('utf8','ignore')
    except Exception as e: log('sf fail',proj); continue
    for m in set(re.findall(r'href="(/projects/%s/files/[^"]+?\.(?:zip|rar|7z|tar\.gz))/download"'%proj,html)):
        if re.search(r'font|vn|tcvn|vni',m,re.I): cand_urls.append(('sf_'+proj,'https://sourceforge.net'+m+'/download',f'{RAW}/sf_{proj}/'+os.path.basename(m)))
    log('sf',proj)
# ---------- 4. tai
log('candidates',len(cand_urls)); json.dump(cand_urls,open(f'{W}/cand_urls.json','w'))
got=0
for s,u,d in cand_urls:
    if dl(u,d): got+=1
    if got%50==0: log('downloaded',got)
# ---------- 5. giai nen
for root,_,fs in os.walk(RAW):
    for f in fs:
        p=os.path.join(root,f); lp=f.lower()
        if lp.endswith(ARC):
            o=EXT+'/'+os.path.relpath(p,RAW).replace('/','__')
            if not os.path.exists(o): os.makedirs(o); sh(['7z','x','-y','-bd',f'-o{o}',p],600)
# ---------- 6. quet + loc trung
from fontTools.ttLib import TTFont
idx=list(csv.DictReader(open(sys.argv[2],encoding='utf-8-sig'))) if len(sys.argv)>2 else []
known_sha={r['sha256'] for r in idx}; known_name={r['ten_font'].lower() for r in idx}
files=[]
for base in (RAW,EXT):
    for root,_,fs in os.walk(base):
        for f in fs:
            if f.lower().endswith(FONTEXT): files.append(os.path.join(root,f))
def gh(t):
    h=hashlib.sha256()
    for k in ('glyf','CFF ','hmtx'):
        if k in t: h.update(t.getTableData(k))
    h.update(repr(sorted((t.getBestCmap() or {}).items())).encode()); return h.hexdigest()
rows=[];seen_sha={};seen_gh={}
for p in files:
    b=open(p,'rb').read(); sha=hashlib.sha256(b).hexdigest()
    r=dict(path=os.path.relpath(p,W),sha=sha,size=len(b))
    try:
        t=TTFont(p,lazy=True); n=t['name']; cm=t.getBestCmap() or {}
        r.update(full=n.getDebugName(4) or '',family=n.getDebugName(1) or '',glyphs=len(t.getGlyphOrder()))
        viet=sum(1 for c in (0x1EA1,0x1EA3,0x1EC7,0x1EE9,0x1EF1,0x01B0,0x01A1) if c in cm)
        r['unicode_viet']=viet>=5
        r['legacy']=(not r['unicode_viet']) and bool(LEG.search(r['full']+' '+r['family']+' '+os.path.basename(p)) or LEG.search(p))
        g=gh(t)
    except Exception as e: r.update(full='',family='',glyphs=0,unicode_viet=False,legacy=False,err=str(e)[:50]); g=None
    if sha in known_sha: st='trung-kho(sha)'
    elif sha in seen_sha: st='trung-ung-vien(sha)'
    elif g and g in seen_gh: st='trung-glyph'
    elif r['full'].lower() in known_name: st='trung-ten-kho'
    else: st='MOI'
    seen_sha.setdefault(sha,p)
    if g: seen_gh.setdefault(g,p)
    r['status']=st; rows.append(r)
json.dump(rows,open(f'{W}/report.json','w'),ensure_ascii=False,indent=0)
c=collections.Counter((r['status'],'legacy' if r['legacy'] else ('unicode' if r['unicode_viet'] else 'khac')) for r in rows)
log('XONG',len(rows),dict(c))
open(f'{W}/DONE','w').write(str(dict(c)))
