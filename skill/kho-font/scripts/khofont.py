#!/usr/bin/env python3
"""Kho font: tim / lay font TCVN3, VNI tren NAS. Dung: khofont.py search <tu khoa> | list [bo] | get <tu khoa> [--out DIR] [--bo BO] | all <bo> [--out DIR] | verify"""
import csv,os,sys,subprocess,unicodedata,argparse
HERE=os.path.dirname(os.path.abspath(__file__)); IDX=os.path.join(HERE,'..','index.csv')
VOL='khofont_nas'  # docker volume NFS 192.168.1.199:/volume1/docker ; kho = /volume1/docker/kho-font
def norm(s): return unicodedata.normalize('NFD',s).encode('ascii','ignore').decode().lower().replace(' ','').replace('.','').replace('-','')
def rows(): return list(csv.DictReader(open(IDX,encoding='utf-8-sig')))
def find(k,bo=None):
    k=norm(k); return [r for r in rows() if (not bo or r['bo']==bo) and k in norm(r['ten_font']+r['file'])]
def pr(rs):
    for r in rs: print(f"{r['bo']:12} {r['ten_font']:38} {r['file']}")
    print(len(rs),'font')
def ensure_vol():
    if subprocess.run(['docker','volume','inspect',VOL],capture_output=True).returncode:
        subprocess.check_call(['docker','volume','create','--driver','local','--opt','type=nfs','--opt','o=addr=192.168.1.199,rw,nfsvers=4.1,soft,timeo=150,retrans=3','--opt','device=:/volume1/docker',VOL],stdout=subprocess.DEVNULL)
def copy(files,out):
    ensure_vol(); out=os.path.abspath(out); os.makedirs(out,exist_ok=True)
    cmd='cd /n/kho-font && for f in "$@"; do mkdir -p /o/$(dirname "$f"); cp -- "$f" "/o/$f"; done'
    subprocess.check_call(['docker','run','--rm','-u',f'{os.getuid()}:{os.getgid()}','-v',f'{VOL}:/n:ro','-v',f'{out}:/o','alpine','sh','-c',cmd,'sh']+files)
    print('Da chep',len(files),'file vao',out)
def main():
    a=argparse.ArgumentParser(); a.add_argument('cmd'); a.add_argument('q',nargs='?'); a.add_argument('--out',default='./font-tcvn'); a.add_argument('--bo')
    a=a.parse_args()
    if a.cmd=='search': pr(find(a.q or '',a.bo))
    elif a.cmd=='list': pr([r for r in rows() if not a.q or r['bo']==a.q])
    elif a.cmd=='get':
        rs=find(a.q,a.bo); pr(rs); copy([f"{r['bo']}/{r['file']}" for r in rs],a.out) if rs else sys.exit('Khong thay')
    elif a.cmd=='all': copy([f"{r['bo']}/{r['file']}" for r in rows() if r['bo']==a.q],a.out)
    elif a.cmd=='verify':
        ensure_vol(); subprocess.check_call(['docker','run','--rm','-v',f'{VOL}:/n:ro','alpine','sh','-c','cd /n/kho-font && sha256sum -c SHA256SUMS | grep -vc OK; true'])
main()
