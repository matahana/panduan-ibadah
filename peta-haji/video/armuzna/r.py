import json,math,subprocess,sys,numpy as np
from PIL import Image,ImageDraw,ImageFont
M=json.load(open('m.json'));DUR=M[-1][2];FPS=30;W,H=720,1280
BG='#F5F3E7';CARD='#FDFBF2';INK='#101008';OR='#D86028';GR='#1F6B3A';RD='#C8283A';YL='#FFD23F';GY='#6d6a58'
FC={}
def F(s,b=True):
    k=(s,b)
    if k not in FC:FC[k]=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-%s.ttf'%('Bold' if b else 'Medium'),s)
    return FC[k]
def ease(x): x=min(1,max(0,x)); return 1-(1-x)**3
def txt(d,xy,s,size,fill=INK,a='mm',b=True,maxw=None):
    while maxw and d.textlength(s,font=F(size,b))>maxw: size-=1
    d.text(xy,s,font=F(size,b),fill=fill,anchor=a)
def card(d,x,y,w,h,fill=CARD,sh=8):
    d.rounded_rectangle([x+sh,y+sh,x+w+sh,y+h+sh],20,fill=INK);d.rounded_rectangle([x,y,x+w,y+h],20,fill=fill,outline=INK,width=4)
def wrap(d,s,font,w):
    out=[''];
    for wd in s.split():
        t=(out[-1]+' '+wd).strip()
        if d.textlength(t,font=font)<=w:out[-1]=t
        else:out.append(wd)
    return out
# peta (skematik, posisi dari koordinat perkiraan)
def P(lon,lat): return (95+(lon-39.826)*3350, 360+(21.4225-lat)*4600)
MK=P(39.826,21.4225); MN=P(39.886,21.416); MZ=P(39.928,21.390); AR=P(39.982,21.356)
NODE={'MK':(MK,'MAKKAH','Masjidil Haram'),'MN':(MN,'MINA','Jamarat & tenda'),'MZ':(MZ,'MUZDALIFAH','mabit'),'AR':(AR,'ARAFAH','wukuf')}
LAB={'MK':(-30,-84,'la'),'MN':(-10,-84,'la'),'MZ':(34,-30,'la'),'AR':(-30,26,'ma')}
def seg(d,a,b,col,w,p=1,dash=False):
    ex=(a[0]+(b[0]-a[0])*p,a[1]+(b[1]-a[1])*p)
    if dash:
        n=int(math.dist(a,b)//18)+1
        for i in range(n):
            u,v=i/n,(i+.55)/n
            if u>p:break
            d.line([(a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u),(a[0]+(b[0]-a[0])*min(v,p),a[1]+(b[1]-a[1])*min(v,p))],fill=col,width=w)
    else:d.line([a,ex],fill=col,width=w)
    return ex
def km(d,a,b,s,dx,dy,col=INK):
    x,y=(a[0]+b[0])/2+dx,(a[1]+b[1])/2+dy;w=d.textlength(s,font=F(24))+24
    d.rounded_rectangle([x-w/2,y-22,x+w/2,y+22],12,fill=YL,outline=INK,width=3);txt(d,(x,y),s,24)
def bus(d,x,y):
    d.rounded_rectangle([x-30,y-20,x+30,y+14],8,fill=OR,outline=INK,width=3)
    for i in range(3): d.rectangle([x-22+i*16,y-13,x-11+i*16,y-2],fill=CARD)
    for c in(-17,17): d.ellipse([x+c-8,y+7,x+c+8,y+23],fill=INK)
def walker(d,x,y,ph):
    d.ellipse([x-7,y-34,x+7,y-20],fill=INK);d.line([(x,y-20),(x,y)],fill=INK,width=5)
    s=math.sin(ph*9)*11;d.line([(x,y),(x+s,y+20)],fill=INK,width=5);d.line([(x,y),(x-s,y+20)],fill=INK,width=5)
def mapa(d,t,lt,dur,k,active,routes):
    card(d,24,262,664,540)
    txt(d,(356,782),'Peta skematik · jarak jalan perkiraan, antarsumber berbeda',17,GY,b=False)
    for a,b in(('MK','MN'),('MN','MZ'),('MZ','AR')): seg(d,NODE[a][0],NODE[b][0],'#b9b4a0',6,dash=True)
    if k=='peta':
        # dua busur jarak dari Masjidil Haram
        p=ease((lt-.8)/1.6); seg(d,MK,MN,OR,9,p)
        if p>=1: km(d,MK,MN,'±8 km',0,44)
        q=ease((lt-3.4)/1.8)
        if q>0:
            pts=[(MK[0]+(AR[0]-MK[0])*u, MK[1]+(AR[1]-MK[1])*u+math.sin(math.pi*u)*120) for u in np.linspace(0,q,40)]
            d.line(pts,fill=GR,width=8,joint='curve')
        if q>=1: km(d,MK,AR,'±20 km',-70,115)
    for i,(a,b,label,off,mode,delay,span) in enumerate(routes):
        p=ease((lt-delay)/span)
        if p<=0:continue
        A,B=NODE[a][0],NODE[b][0];e=seg(d,A,B,OR,9,p)
        if label: km(d,A,B,label,*off)
        if mode=='bus' and p<1: bus(d,e[0],e[1]-6)
    for key,(pt,n,sub) in NODE.items():
        x,y=pt;on=key in active
        if on:
            r=24+6*math.sin(t*5);d.ellipse([x-r,y-r,x+r,y+r],outline=OR,width=5)
        d.ellipse([x-14,y-14,x+14,y+14],fill=OR if on else CARD,outline=INK,width=4)
        dx,dy,an=LAB[key];txt(d,(x+dx,y+dy),n,27,a=an);txt(d,(x+dx,y+dy+34),sub,17,GY,a=an,b=False)
DAY={'d8':('8','TARWIYAH','Menuju Arafah'),'d9':('9','WUKUF','Rukun haji di Arafah'),'d9m':('9','MALAM MUZDALIFAH','Setelah magrib'),
'd10':('10','IDULADHA','Mina · lontar Aqabah'),'d11':('11–12','HARI TASYRIK','Lontar tiga jumrah'),'d12':('12–13','NAFAR','Kembali ke Makkah'),'d14':('14','DI MAKKAH','Armuzna selesai')}
INFO={'d8':[('NAIK BUS ±20 KM',INK),('Sunnah tarwiyah: bermalam di Mina dulu',GY)],
'd9':[('PUNCAK: WUKUF',INK),('Banyak diam, beban utamanya PANAS',OR),('Minum sesuai anjuran dokter',GR)],
'd9m':[('±7 KM · MABIT',INK),('MURUR: lansia & risti melintas tanpa turun',GR),('Rujukan: QS Al-Baqarah 198',GY)],
'd10':[('±5 KM KE MINA',INK),('Lontar Aqabah lalu tahalul',INK),('Thawaf ifadah boleh menyusul',GY)],
'd11':[('4,5–9 KM / HARI',OR),('Pergi-pulang tenda - Jamarat, jalan kaki',INK),('Tergantung lokasi tenda',GY)],
'd12':[('12: NAFAR AWAL, sebelum magrib',INK),('13: NAFAR TSANI, lontar lalu pulang',INK),('Rujukan: QS Al-Baqarah 203',GY)],
'd14':[('Istirahat & pulihkan tenaga',GR),('Ifadah (bila belum): kerjakan tenang',INK),('Wada’: saat akan tinggalkan Makkah',INK)]}
R={'d8':[('MK','AR','±20 km',(-60,95),'bus',.8,4)],'d9':[],'d9m':[('AR','MZ','±7 km',(55,-18),'bus',.5,3.5)],
'd10':[('MZ','MN','±5 km',(40,-30),'bus',.8,3)],'d11':[],'d12':[('MN','MK','±8 km',(0,46),'bus',.8,3.5)],'d14':[],'peta':[]}
ACT={'d8':['MK','AR'],'d9':['AR'],'d9m':['MZ'],'d10':['MN'],'d11':['MN'],'d12':['MK'],'d14':['MK'],'peta':['MK','MN','AR','MZ']}
def frame(t):
    im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
    k,st,en,subs=next((m for m in M if m[1]<=t<m[2]),M[0] if t<1 else M[-1]);lt=t-st;sl=int(40*(1-ease(lt/.4)))
    if k!='end':
        txt(d,(28,34),'dr. Laode M. Matahana, Sp.JP',19,a='lm')
        d.rectangle([28,56,692,64],fill='#ddd8c4');d.rectangle([28,56,28+664*t/DUR,64],fill=OR)
    if k in DAY:
        n,title,sub=DAY[k];card(d,24,88+sl,664,140)
        d.rounded_rectangle([40,104+sl,214,212+sl],16,fill=OR)
        txt(d,(127,142+sl),n,54 if len(n)<3 else 44,'white');txt(d,(127,190+sl),'DZULHIJJAH',17,'white')
        txt(d,(236,138+sl),title,36,a='lm',maxw=436);txt(d,(236,186+sl),sub,24,GY,a='lm',b=False,maxw=436)
    if k=='peta':
        card(d,24,88+sl,664,140);txt(d,(356,134+sl),'SEBERAPA JAUH?',42);txt(d,(356,190+sl),'dari Masjidil Haram',24,GY,b=False)
    if k in DAY or k=='peta':
        mapa(d,t,lt,en-st,k,ACT[k],R[k])
        if k=='d11':
            for i in range(3):
                u=(lt*.28+i/3)%1;walker(d,110+200*abs(2*u-1),MN[1]+170,t+i)
            txt(d,(220,MN[1]+225),'jalan kaki pergi-pulang',19,GY)
    if k in INFO:
        card(d,24,828,664,196)
        L=INFO[k];step=170/len(L)
        for i,(s,c) in enumerate(L):
            if lt>.4+i*1.3: txt(d,(356,842+step*(i+.5)),s,36 if i==0 and len(L[0][0])<22 else 26,c,maxw=620)
    if k=='hook':
        txt(d,(356,190),'PUNCAK HAJI',30,OR);txt(d,(356,262),'SEBERAPA JAUH',58);txt(d,(356,336),'JEMAAH BERGERAK?',50)
        for i,(n,c) in enumerate([('ARAFAH',GR),('MUZDALIFAH',INK),('MINA',OR)]):
            if t>.1+i*.5:
                y=430+i*120;card(d,110,y,500,90);txt(d,(360,y+45),n,40,c)
        card(d,150,830,420,90,YL);txt(d,(360,875),'8–14 DZULHIJJAH',40)
    if k=='bahaya':
        txt(d,(356,160),'TANDA BAHAYA',54,RD)
        for i,s in enumerate(['NYERI DADA','SESAK','BERDEBAR','MAU PINGSAN']):
            if lt>i*.6: card(d,100,230+i*104,520,78,'#FBE3E3');txt(d,(360,269+i*104),s,38,RD)
        if lt>3.5:
            card(d,50,670,620,170);txt(d,(360,718),'BERHENTI · CARI TEDUH',36,GR);txt(d,(360,786),'PANGGIL PETUGAS',44)
        if lt>7.5: txt(d,(360,900),'Jangan paksakan melontar: tanya soal badal',27,maxw=640)
    if k=='cta':
        txt(d,(356,170),'MEMBANTU?',52)
        for i,(s,c,tm) in enumerate([('LIKE',OR,0),('TULIS PERTANYAANMU',INK,1),('IKUTI',GR,2),('BAGIKAN KE CALON JEMAAH',OR,2)]):
            if lt>=(subs[tm][0]-st)+(1 if i==3 else 0):
                y=260+i*128;card(d,70,y,540,92,c);txt(d,(340,y+46),s,34,'white',maxw=500)
    if k=='end':
        txt(d,(340,120),'Suka videonya?',46);txt(d,(340,180),'Like • Komentar • Bagikan',32,OR)
        txt(d,(340,238),'Ada pertanyaan soal Armuzna? Tulis di komentar.',23,b=False)
        txt(d,(340,290),'Ikuti agar tidak ketinggalan.',28);txt(d,(340,328),'Follow dan serap semua ilmunya.',23,b=False)
        card(d,40,370,590,300)
        for i,(s,sz) in enumerate([('dr. Laode Muhammadin Matahana, Sp.JP',27),('Pemeriksaan lanjutan:',21),('Poli Jantung RS Bahteramas Prov. Sultra',23),('Poli Jantung RS Muna Barat',23),('Apotik Shanum Farma',23)]):
            txt(d,(335,410+i*55),s,sz,maxw=560,b=i<2)
        for i,s in enumerate(['Edukasi umum, bukan pengganti pemeriksaan dokter.','Jarak adalah perkiraan; jadwal mengikuti PPIH dan syarikah.','Fiqih: ikuti pembimbing ibadah.','Sumber: Kemenag/PPIH, Kemenhaj, NU Online,','detikHikmah, Metro TV (2022–2026).']):
            txt(d,(340,716+i*38),s,20,GY,b=False,maxw=600)
    for a,b,s in subs:
        if a<=t<b and k!='cta':
            font=F(26,False);L=wrap(d,s.replace('Zulhijah','Dzulhijjah').replace('tawaf','thawaf').replace('Tawaf','Thawaf').replace('nafar sani','nafar tsani'),font,630)
            h=len(L)*36+22;y=1052
            card(d,24,y,664,h,sh=5)
            for i,l in enumerate(L): txt(d,(356,y+29+i*36),l,26,b=False)
    return im
if len(sys.argv)>1:
    ims=[frame(float(x)).resize((360,640)) for x in sys.argv[1:]]
    s=Image.new('RGB',(360*5,640*((len(ims)+4)//5)),'white')
    for i,m in enumerate(ims):s.paste(m,(360*(i%5),640*(i//5)))
    s.save('s.png');sys.exit()
# audio: narasi + pad lembut
SR=48000;n=np.fromfile('n.f32',np.float32);N=int(DUR*SR);n=np.pad(n,(0,max(0,N-len(n))))[:N]
tt=np.arange(N)/SR;pad=sum(np.sin(2*np.pi*f*tt) for f in(130.8,196,261.6,329.6))*(.5+.5*np.sin(2*np.pi*tt/9)**2)
env=np.convolve(np.abs(n[::480]),np.ones(60)/60,'same');env=np.interp(tt,tt[::480],env)
pad*=.012*(1-np.clip(env*8,0,.6));pad*=np.clip(tt/1,0,1)*np.clip((DUR-tt)/2,0,1)
(n+pad).astype(np.float32).tofile('mix.f32')
p=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -f f32le -ar {SR} -ac 1 -i mix.f32 -af loudnorm=I=-14:TP=-2 -ar 48000 -c:v libx264 -crf 21 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart -shortest perjalanan-armuzna-8-14-dzulhijjah.mp4".split(),stdin=subprocess.PIPE)
for i in range(int(DUR*FPS)): p.stdin.write(frame(i/FPS).tobytes())
p.stdin.close();p.wait()
