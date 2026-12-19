#!/usr/bin/env python3
"""Tai dinh ky font Unicode tieng Viet MIEN PHI + dung thuong mai duoc (OFL / Apache / UFL) tu github.com/google/fonts.
Chi lay SANS_SERIF, SERIF, MONOSPACE co subset 'vietnamese' (hop van ban + ban ve ky thuat).
Dich: NAS /volume1/docker/kho-font-unicode (qua docker volume khofont_nas). Chi them/cap nhat, khong xoa.
Chay: python3 tai-font-unicode.py [--force]   Xong luon xoa thu muc tam."""
import os,re,sys,csv,json,shutil,subprocess,hashlib,time,tempfile
HERE=os.path.dirname(os.path.abspath(__file__)); LOG=os.path.join(HERE,'log.txt')
FORCE='--force' in sys.argv
def log(*a):
    m=time.strftime('%Y-%m-%d %H:%M:%S ')+' '.join(map(str,a)); print(m,flush=True); open(LOG,'a').write(m+'\n')
def run(c,**k): return subprocess.run(c,capture_output=True,text=True,**k)
VOL='khofont_nas'; DEST='kho-font-unicode'
def vol():
    if run(['docker','volume','inspect',VOL]).returncode:
        subprocess.check_call(['docker','volume','create','--driver','local','--opt','type=nfs','--opt','o=addr=192.168.1.199,rw,nfsvers=4.1,soft,timeo=150,retrans=3','--opt','device=:/volume1/docker',VOL],stdout=subprocess.DEVNULL)
def nas(cmd,mounts=()):
    a=['docker','run','--rm','-v',f'{VOL}:/n']+[x for m in mounts for x in ('-v',m)]+['alpine','sh','-c',cmd]; return run(a)
BANVE_NAMES={'Roboto','Roboto Condensed','Roboto Mono','Roboto Flex','Barlow','Barlow Condensed','Barlow Semi Condensed','IBM Plex Sans','IBM Plex Sans Condensed','IBM Plex Mono','IBM Plex Serif','Saira Semi Condensed','Saira Condensed','Saira','Share Tech','Share Tech Mono','Source Sans 3','Source Code Pro','Source Serif 4','Inter','Noto Sans','Noto Sans Mono','Noto Serif','Open Sans','Arimo','Cousine','Tinos','Be Vietnam Pro','B612','B612 Mono','Oswald','Pragati Narrow','Archivo Narrow','PT Sans Narrow','Fira Sans Condensed','Fira Mono','Fira Code','JetBrains Mono','Ubuntu Mono','Overpass','Overpass Mono','Encode Sans Condensed','Sofia Sans Condensed','Lexend','Chivo Mono','Red Hat Mono','Space Mono','Anonymous Pro','Inconsolata','Libre Franklin','Sarabun','Mulish','Be Vietnam','Montserrat','Work Sans','Public Sans','Nunito Sans','Lato'}
def main():
    t0=time.time(); vol()
    head=run(['git','ls-remote','https://github.com/google/fonts','HEAD'],timeout=120).stdout.split()[0]
    st=nas(f'cat /n/{DEST}/.commit 2>/dev/null').stdout.strip()
    if st==head and not FORCE: log('Khong co thay doi (commit',head[:8],') - bo qua'); return
    tmp=tempfile.mkdtemp(prefix='kfu-',dir=os.path.expanduser('~/.cache') if os.path.isdir(os.path.expanduser('~/.cache')) else None)
    try:
        r=os.path.join(tmp,'g'); out=os.path.join(tmp,'out')
        subprocess.check_call(['git','clone','-q','--depth','1','--filter=blob:none','--no-checkout','--sparse','https://github.com/google/fonts',r],timeout=900)
        g=lambda *a: subprocess.check_call(['git','-C',r]+list(a),timeout=3000)
        g('sparse-checkout','set','--no-cone','/ofl/*/METADATA.pb','/apache/*/METADATA.pb','/ufl/*/METADATA.pb'); g('checkout','-q')
        sel=[]
        for lic in ('ofl','apache','ufl'):
            d=os.path.join(r,lic)
            if not os.path.isdir(d): continue
            for fam in sorted(os.listdir(d)):
                p=os.path.join(d,fam,'METADATA.pb')
                if not os.path.exists(p): continue
                s=open(p,encoding='utf8').read()
                name=(re.search(r'^name: "(.*?)"',s,re.M) or [0,fam])[1]
                cat=(re.search(r'^category: "(.*?)"',s,re.M) or [0,''])[1]
                subs=re.findall(r'^subsets: "(.*?)"',s,re.M)
                if cat in('SANS_SERIF','SERIF','MONOSPACE') and 'vietnamese' in subs: sel.append((lic,fam,name,cat))
        log('Chon',len(sel),'ho font Unicode co tieng Viet (OFL/Apache/UFL)')
        g('sparse-checkout','set','--no-cone',*[f'/{l}/{f}/' for l,f,_,_ in sel]); g('checkout','-q')
        rows=[];n=0
        for lic,fam,name,cat in sel:
            src=os.path.join(r,lic,fam)
            ttf=[f for f in os.listdir(src) if f.lower().endswith(('.ttf','.otf'))]
            if not ttf: continue
            dst=os.path.join(out,'Unicode',name.replace('/','_')); os.makedirs(dst,exist_ok=True)
            for f in ttf+[f for f in os.listdir(src) if re.match(r'(OFL|LICENSE|UFL|AUTHORS|CONTRIBUTORS).*\.txt$',f,re.I)]:
                shutil.copy(os.path.join(src,f),dst)
            ban_ve=cat=='MONOSPACE' or name in BANVE_NAMES or bool(re.search(r'condensed|narrow|\bmono\b|tech',name,re.I))
            for f in ttf:
                b=open(os.path.join(dst,f),'rb').read(); n+=1
                rows.append([name,{'ofl':'OFL','apache':'Apache-2.0','ufl':'UFL'}[lic],cat,'van-ban + ban-ve' if ban_ve else 'van-ban',f,len(b),hashlib.sha256(b).hexdigest()])
        w=csv.writer(open(os.path.join(out,'index.csv'),'w',newline='',encoding='utf-8-sig')); w.writerow(['ho_font','giay_phep','loai','phu_hop','file','bytes','sha256']); w.writerows(rows)
        open(os.path.join(out,'SHA256SUMS'),'w').write(''.join(f"{r[6]}  Unicode/{r[0].replace('/','_')}/{r[4]}\n" for r in rows))
        open(os.path.join(out,'README.md'),'w').write(f"""# Kho font Unicode tieng Viet - mien phi, dung thuong mai duoc
Cap nhat tu dong: {time.strftime('%Y-%m-%d')} (task kho-font-unicode.timer, moi Chu nhat). Nguon: github.com/google/fonts commit {head}.
Giay phep: OFL 1.1 / Apache 2.0 / Ubuntu Font Licence - cho phep dung thuong mai, nhung giu file giay phep (kem trong tung thu muc ho font).
Chi gom SANS_SERIF, SERIF, MONOSPACE co ho tro tieng Viet. Cot phu_hop: 'van-ban' (Word/PDF/web) hoac 'van-ban + ban-ve' (nen/hep/mono, ro nhu ban ve ky thuat).
{len(sel)} ho font, {n} file. Kiem tra: cd {DEST} && sha256sum -c SHA256SUMS
Luu y: font khong co Arial/Times that; Arimo/Tinos/Cousine tuong thich so do Arial/Times New Roman/Courier New.
""")
        open(os.path.join(out,'.commit'),'w').write(head)
        res=nas(f'mkdir -p /n/{DEST} && cp -ru /o/. /n/{DEST}/ && cd /n/{DEST} && sha256sum -c SHA256SUMS | grep -vc ": OK"; du -sh /n/{DEST}',[f'{out}:/o:ro'])
        log('Da chep len NAS:',len(sel),'ho,',n,'file | loi sha/dung luong:',res.stdout.replace('\n',' '),res.stderr[-200:])
    finally:
        shutil.rmtree(tmp,ignore_errors=True); log('Da xoa thu muc tam; mat',int(time.time()-t0),'giay')
main()
