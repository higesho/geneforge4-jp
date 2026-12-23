"""訳を組み立てて build_tree と out/ を作り、game_test* に置く。"""
import os,shutil,subprocess,sys,json,glob
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); sys.path.insert(0,'work')
sys.stdout.reconfigure(encoding='utf-8')
O='../_backup_original'; B='build_tree'; T='out'
os.makedirs(B+'/Data/Scripts',exist_ok=True); os.makedirs(T,exist_ok=True)
def run(*a):
    r=subprocess.run([sys.executable,'-I',*a],capture_output=True); s=(r.stdout+r.stderr).decode('utf-8','replace').strip().split('\n'); print('\n'.join(s[-6:]))
    if r.returncode: print('!! 終了コード',r.returncode,a[0])
run('tools/build_scripts.py',O+'/Data/Scripts','trans',B+'/Data/Scripts')
for f in glob.glob(B+'/Data/Scripts/*.txt'):  # 数字の後ろに続く閉じかっこだけの文字列（「（難易度： 9).」になる）
    b=open(f,'rb').read(); c=b.replace(b',").")',',"）。")'.encode('euc_jp')).replace(b',")")',',"）")'.encode('euc_jp'))
    if b!=c: open(f,'wb').write(c); print('閉じかっこ',os.path.basename(f))
d=bytearray(open(O+'/Data/GF4ScenData.dat','rb').read()); z=dict(l.split('=') for l in open('work/zones.txt',encoding='utf-8').read().split('\n') if l)
G={x['en']:x['ja'] for x in json.load(open('trans/glossary.json',encoding='utf-8'))}; n=m=0; L=json.load(open('trans/gloss_in/labels_ja.json',encoding='utf-8'))
for k in range(83):
    o=0xa00+k*0xcb78; e=d[o:o+20].split(b'\0')[0].decode('cp1252'); j=z.get(e) or G.get(e)
    b=j.encode('euc_jp') if j else b''
    if not j or len(b)>19: print('地名NG',e,j); continue
    d[o:o+20]=b.ljust(20,b'\0'); n+=1
    for i in range(16):  # 地図のラベル（40 バイトの欄）
        p=o+51648+40*i; t=bytes(d[p:p+40]).split(b'\0')[0]
        if not t or any(c<32 or c>126 for c in t): break
        b=L.get(t.decode(),'').encode('euc_jp')
        if not b or len(b)>27: print('ラベルNG',t); continue
        d[p:p+40]=b.ljust(40,b'\0'); m+=1
open(B+'/Data/GF4ScenData.dat','wb').write(d); print('地名',n,'ラベル',m)
if os.path.isdir('img_out'):
    for f in glob.glob('img_out/*.BMP'): shutil.copy(f,B+'/Data/')
import struct
for f in glob.glob(B+'/Data/*.[bB][mM][pP]'):  # ゲームは 8 ビットの BMP しか読めない（違うと読み込みで落ちる）
    a,b=[struct.unpack_from('<iiHHI',open(x,'rb').read(34),18) for x in (f,O+'/Data/'+os.path.basename(f))]
    if a!=b: sys.exit(f'!! 画像の形式が元と違う {f} {a} {b}')
run('tools/make_patch.py',O,B,T+'/jp_patch.bin')
shutil.copy('exe_strings.tsv',T+'/geneforge4_jp_exe.tsv')
run('tools/strtab_tool.py','build','trans_str',T+'/geneforge4_jp_strtab.tsv')
import dialogs; dialogs.make(T+'/geneforge4_jp_dialogs.tsv')
for g in glob.glob('game_test*/geneforge4_jp'):
    for f in os.listdir(T): shutil.copy(T+'/'+f,g)
    print('配置',g)
