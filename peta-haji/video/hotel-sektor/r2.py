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
def bus(d,x,y):
    d.rounded_rectangle([x-30,y-20,x+30,y+14],8,fill=OR,outline=INK,width=3)
    for i in range(3): d.rectangle([x-22+i*16,y-13,x-11+i*16,y-2],fill=CARD)
    for c in(-17,17): d.ellipse([x+c-8,y+7,x+c+8,y+23],fill=INK)
def walker(d,x,y,ph):
    d.ellipse([x-7,y-34,x+7,y-20],fill=INK);d.line([(x,y-20),(x,y)],fill=INK,width=5)
    s=math.sin(ph*9)*11;d.line([(x,y),(x+s,y+20)],fill=INK,width=5);d.line([(x,y),(x-s,y+20)],fill=INK,width=5)
LG='#E4F1E7';LO='#FBE7DC'
def pop(lt,d):
    return ease((lt-d)/.35)
def ring(d,c,r,col,w=3,dash=True):
    n=int(2*math.pi*r/16)
    for i in range(0,n,2):
        a0,a1=2*math.pi*i/n,2*math.pi*(i+1)/n
        d.arc([c[0]-r,c[1]-r,c[0]+r,c[1]+r],math.degrees(a0),math.degrees(a1),fill=col,width=w)
def chip(d,x,y,s,size=22,fill=YL,ink=INK):
    w=d.textlength(s,font=F(size))+24;d.rounded_rectangle([x-w/2,y-size*.85,x+w/2,y+size*.85],12,fill=fill,outline=INK,width=3);txt(d,(x,y),s,size,ink)
TITLE={'madinah':('MADINAH','Markaziyah · sekitar Masjid Nabawi',GR),'makkah':('MAKKAH','177 hotel · 10 sektor · 5 wilayah',OR),
'makkah2':('MAKKAH','Wilayah & jarak ke Masjidil Haram',OR),'bus':('BUS SHALAWAT','Kenali nomor hotelmu',OR),
'mina':('MINA','Tenda zona 3 & 5 · Muaisim',RD),'y2027':('HAJI 2027','Arah penempatan (belum final)',GY),'jantung':('JEMAAH JANTUNG','Atur tenaga sesuai lokasi',RD)}
INFO={'madinah':[('5 SEKTOR · ±50–700 M',INK),('Cukup jalan kaki',GR),('Tidak ada bus shalawat di Madinah',GY)],
'makkah':[('177 HOTEL · 10 SEKTOR',INK),('Syisyah · Raudhah · Jarwal · Misfalah · Aziziyah',GY)],
'makkah2':[('±1 KM SAMPAI ±8,8 KM',OR),('*Aziziyah: sumber lain menyebut 5–7 km',GY),('Arah perkiraan, skala jarak tidak tepat',GY)],
'bus':[('HAFALKAN NOMOR & KARTU HOTEL',INK),('Puncak haji: bus shalawat berhenti sementara',OR),('Contoh nyata 2026: 705 Bilal, 1001 Hidaya Towers',GY)],
'mina':[('61 MARKAS · ZONA 3 & 5',INK),('PERGI-PULANG ±4,5–8 KM / HARI',OR),('Tergantung lokasi tenda',GY)]}
HC=(340,540);KM=55
WIL=[('MISFALAH','sektor 7–9','1,6–3,5 km',190,2.5,GR),('JARWAL','sektor 6','2–3,1 km',300,2.5,OR),('RAUDHAH','sektor 3–5','±1–4 km',15,2.6,'#7A4FB5'),
('SYISYAH','sektor 1–5','±3–4,5 km',62,3.9,'#2C6FB7'),('AZIZIYAH','sektor 10','±8,8 km*',113,4.6,RD)]
def makkah_map(d,t,lt,k,cur):
    card(d,24,262,664,540)
    for r in(1,2,3,4):
        ring(d,HC,r*KM,'#c9c4ae');txt(d,(HC[0]-r*KM*.9-4,HC[1]+r*KM*.44),f'{r} km',15,GY)
    d.rectangle([HC[0]-16,HC[1]-16,HC[0]+16,HC[1]+16],fill=INK);d.rectangle([HC[0]-16,HC[1]-9,HC[0]+16,HC[1]-5],fill=YL)
    txt(d,(HC[0],HC[1]-32),'MASJIDIL HARAM',17)
    txt(d,(356,782),'Skematik · arah perkiraan · jarak hotel ke Haram dari data 2026',16,GY,b=False)
    for i,(n,s,km,b,r,c) in enumerate(WIL):
        p=1 if k!='makkah' else pop(lt,.4+i*.55)
        if p<=0:continue
        x=HC[0]+r*KM*math.sin(math.radians(b));y=HC[1]-r*KM*math.cos(math.radians(b));R=48*p
        hi=n.lower() in cur.lower()
        if n=='AZIZIYAH':
            for j in range(3): d.line([(x-62+j*10,y-8),(x-56+j*10,y+8)],fill=RD,width=3)
        if hi:
            rr=R+10+4*math.sin(t*6);d.ellipse([x-rr,y-rr,x+rr,y+rr],outline=c,width=5)
            d.line([HC,(x-(x-HC[0])*R/math.dist(HC,(x,y)),y-(y-HC[1])*R/math.dist(HC,(x,y)))],fill=c,width=5)
        d.ellipse([x-R,y-R,x+R,y+R],fill=c if hi else CARD,outline=c,width=5)
        if p>.9:
            txt(d,(x,y-9),n,18,'white' if hi else c);txt(d,(x,y+14),km,16,'white' if hi else INK,b=False)
            txt(d,(x,y+R+16),s,16,GY,b=False)
def madinah_map(d,t,lt):
    card(d,24,262,664,540);c=(356,528)
    ring(d,c,215,'#c9c4ae');txt(d,(c[0]+160,c[1]-160),'±700 m',17,GY)
    ring(d,c,95,'#c9c4ae');txt(d,(c[0]+76,c[1]-76),'±50 m',15,GY)
    d.rounded_rectangle([c[0]-66,c[1]-44,c[0]+66,c[1]+44],14,fill=GR,outline=INK,width=4)
    d.ellipse([c[0]-14,c[1]-36,c[0]+14,c[1]-8],fill='#7BC48E',outline=INK,width=2)
    txt(d,(c[0],c[1]+8),'MASJID',19,'white');txt(d,(c[0],c[1]+30),'NABAWI',19,'white')
    for i,(n,s,dx,dy) in enumerate([('SYAMALIYAH','utara',0,-160),('GHARBIYAH','barat',-210,0),('JANUBIYAH','selatan',0,165)]):
        p=pop(lt,.8+i*.5)
        if p<=0:continue
        x,y=c[0]+dx,c[1]+dy;w=(170 if dx else 200)*p;h=62*p
        d.rounded_rectangle([x-w/2,y-h/2,x+w/2,y+h/2],16,fill=LG,outline=GR,width=4)
        if p>.9: txt(d,(x,y-10),n,21,GR);txt(d,(x,y+16),s,16,GY,b=False)
    u=(lt*.25)%1;walker(d,c[0]+26,c[1]+140-80*u,t)
    txt(d,(356,782),'Skematik · data musim 2026 (Daker Madinah)',16,GY,b=False)
def bus_scene(d,t,lt,st,subs):
    card(d,24,262,664,540)
    for i,(num,sec,nama,y) in enumerate([('705','7','SEKTOR 7 · MISFALAH',300),('1001','10','SEKTOR 10 · AZIZIYAH',480)]):
        p=pop(lt,1.2+i*1.4)
        if p<=0:continue
        x0=60-(1-p)*80;card(d,x0,y,330,140,CARD,6)
        n=len(sec);wf=F(72);wa=d.textlength(num[:n],font=wf);wb=d.textlength(num[n:],font=wf);xs=x0+165-(wa+wb)/2
        d.rounded_rectangle([xs-6,y+22,xs+wa+6,y+118],12,fill=OR)
        d.text((xs,y+70),num[:n],font=wf,fill='white',anchor='lm');d.text((xs+wa,y+70),num[n:],font=wf,fill=INK,anchor='lm')
        d.line([(x0+340,y+70),(x0+380,y+70)],fill=INK,width=5);d.polygon([(x0+380,y+60),(x0+396,y+70),(x0+380,y+80)],fill=INK)
        txt(d,(x0+408,y+56),nama.split(' · ')[0],24,OR,a='lm');txt(d,(x0+408,y+88),nama.split(' · ')[1],22,a='lm',b=False)
    bx=60+((lt*120)%640);bus(d,bx,708)
    d.line([(40,732),(672,732)],fill='#c9c4ae',width=4)
    if lt>subs[1][0]-st+3.5:
        card(d,90,640,530,70,YL,5);txt(d,(355,675),'PUNCAK HAJI: BUS BERHENTI',30)
def mina_scene(d,t,lt):
    card(d,24,262,664,540)
    for f in range(3): d.rectangle([56,330+f*80,206,394+f*80],fill='#e9e4cf' if f else OR,outline=INK,width=4)
    txt(d,(131,362),'LANTAI 3',20,'white');txt(d,(131,600),'JAMARAT',26)
    for z,(y0,lab,ly) in enumerate([(300,'ZONA 3',452),(600,'ZONA 5',578)]):
        p=pop(lt,.6+z*.6)
        if p<=0:continue
        for i in range(4):
            for j in range(3):
                x=490+i*46;y=y0+16+j*42
                d.polygon([(x,y+30*p),(x+20,y+30*p-26*p),(x+40,y+30*p)],fill=CARD,outline=INK,width=3)
        if p>.9: chip(d,582,ly,lab,22,LO)
    path=[(480,500),(240,500),(206,362)]
    d.line(path,fill=OR,width=8,joint='curve')
    for i,x in enumerate((290,355,420)):
        d.rounded_rectangle([x-24,480,x+24,520],10,fill=INK);txt(d,(x,500),'T%d'%(i+1),15,'white')
    txt(d,(355,537),'3 terowongan Muaisim',17,GY,b=False)
    if lt>4: chip(d,355,592,'±3–3,5 km sekali jalan',22)
    L=[math.dist(path[i],path[i+1]) for i in range(len(path)-1)];T=sum(L)
    for w in range(3):
        u=((lt*.12+w/3)%1);u=1-abs(2*u-1);s=u*T
        for i,l in enumerate(L):
            if s<=l or i==len(L)-1:
                a,b=path[i],path[i+1];q=min(1,s/l);walker(d,a[0]+(b[0]-a[0])*q,a[1]+(b[1]-a[1])*q-6,t+w);break
            s-=l
    txt(d,(356,782),'Skematik, tidak sesuai skala · simulasi MCH & PPIH 2026',16,GY,b=False)
def rows(d,lt,R,y0=290,h=104,gap=118,start=.3,step=1.6):
    for i,(s,c,fill) in enumerate(R):
        p=pop(lt,start+i*step)
        if p<=0:continue
        x=40-(1-p)*60;card(d,x,y0+i*gap,632,h,fill,6)
        d.ellipse([x+18,y0+i*gap+h/2-22,x+62,y0+i*gap+h/2+22],fill=c);txt(d,(x+40,y0+i*gap+h/2),str(i+1),24,'white')
        Lw=wrap(d,s,F(26),530)
        for j,l in enumerate(Lw): txt(d,(x+82,y0+i*gap+h/2+(j-(len(Lw)-1)/2)*32),l,26,a='lm')
def frame(t):
    im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
    k,st,en,subs=next((m for m in M if m[1]<=t<m[2]),M[0] if t<1 else M[-1]);lt=t-st;sl=int(40*(1-ease(lt/.4)))
    cur=next((s for a,b,s in subs if a<=t<b),'')
    if k!='end':
        txt(d,(28,34),'dr. Laode M. Matahana, Sp.JP',19,a='lm')
        d.rectangle([28,56,692,64],fill='#ddd8c4');d.rectangle([28,56,28+664*t/DUR,64],fill=OR)
    if k in TITLE:
        n,sub,c=TITLE[k];card(d,24,88+sl,664,140);d.rounded_rectangle([40,104+sl,60,212+sl],8,fill=c)
        txt(d,(84,138+sl),n,40,a='lm');txt(d,(84,186+sl),sub,24,GY,a='lm',b=False,maxw=580)
    if k=='madinah': madinah_map(d,t,lt)
    if k in('makkah','makkah2'): makkah_map(d,t,lt,k,cur)
    if k=='bus': bus_scene(d,t,lt,st,subs)
    if k=='mina': mina_scene(d,t,lt)
    if k=='y2027':
        rows(d,lt,[('MAKKAH: Jarwal · Misfalah · Syisyah · Raudhah',OR,CARD),('Maksimal 30 menit ke Masjidil Haram',OR,CARD),('MADINAH: tetap Markaziyah',GR,CARD),('Tenda Arafah & Mina: belum final',GY,YL)],start=.6,step=2.2)
    if k=='jantung':
        rows(d,lt,[('Simpan kartu & nomor hotel',OR,CARD),('Jalan di jam lebih sejuk, bawa air',GR,CARD),('Di Mina: jalan bersama pendamping',GR,CARD),('Nyeri dada / sesak: berhenti, panggil petugas',RD,'#FBE3E3')],start=1.5,step=2.5)
    if k in INFO:
        card(d,24,828,664,196);L=INFO[k];step=170/len(L)
        for i,(s,c) in enumerate(L):
            if lt>.4+i*1.3: txt(d,(356,842+step*(i+.5)),s,32 if i==0 else 24,c,maxw=620)
    if k=='hook':
        txt(d,(356,170),'HAJI INDONESIA',30,OR);txt(d,(356,240),'MENGINAP DI MANA,',52);txt(d,(356,306),'SEBERAPA JAUH?',52)
        for i,(n,dist,c) in enumerate([('MADINAH','50–700 m ke Nabawi',GR),('MAKKAH','±1–8,8 km ke Haram',OR),('MINA','tenda–Jamarat ±3,5 km',RD)]):
            p=pop(t,.1+i*.45)
            if p<=0:continue
            y=390+i*132;x=90-(1-p)*70;card(d,x,y,540,106);d.rounded_rectangle([x+16,y+16,x+32,y+90],6,fill=c)
            txt(d,(x+52,y+36),n,34,c,a='lm');txt(d,(x+52,y+76),dist,24,a='lm',b=False)
        card(d,190,820,340,80,YL);txt(d,(360,860),'DATA MUSIM 2026',32)
    if k=='cta':
        txt(d,(356,170),'MEMBANTU?',52)
        for i,(s,c,tm) in enumerate([('LIKE',OR,0),('TULIS DI KOMENTAR',INK,1),('IKUTI',GR,2),('BAGIKAN KE CALON JEMAAH',OR,2)]):
            if lt>=(subs[tm][0]-st)+(1 if i==3 else 0):
                y=260+i*128;card(d,70,y,540,92,c);txt(d,(340,y+46),s,34,'white',maxw=500)
        if lt>subs[1][0]-st+.3: card(d,70,790,540,80,YL,5);txt(d,(340,830),'Hotelmu di sektor mana?',30)
    if k=='end':
        txt(d,(340,120),'Suka videonya?',46);txt(d,(340,180),'Like • Komentar • Bagikan',32,OR)
        txt(d,(340,238),'Ada pertanyaan soal penginapan haji? Tulis di komentar.',22,b=False,maxw=600)
        txt(d,(340,290),'Ikuti agar tidak ketinggalan.',28);txt(d,(340,328),'Follow dan serap semua ilmunya.',23,b=False)
        card(d,40,370,590,300)
        for i,(s,sz) in enumerate([('dr. Laode Muhammadin Matahana, Sp.JP',27),('Pemeriksaan lanjutan:',21),('Poli Jantung RS Bahteramas Prov. Sultra',23),('Poli Jantung RS Muna Barat',23),('Apotik Shanum Farma',23)]):
            txt(d,(335,410+i*55),s,sz,maxw=560,b=i<2)
        for i,s in enumerate(['Edukasi umum, bukan pengganti pemeriksaan dokter.','Data musim 2026; penempatan 2027 belum final.','Jarak perkiraan, berbeda antarsumber.','Sumber: Kemenhaj/PPIH via Antara, Kompas, JawaPos,','TIMES Indonesia, Kontan, beritajatim, kumparan.']):
            txt(d,(340,716+i*38),s,20,GY,b=False,maxw=600)
    if cur and k!='cta':
        font=F(26,False);L=wrap(d,cur,font,630);h=len(L)*36+22;y=1052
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
p=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -f f32le -ar {SR} -ac 1 -i mix.f32 -af loudnorm=I=-14:TP=-2 -ar 48000 -c:v libx264 -crf 21 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart -shortest lokasi-hotel-sektor-tenda-jemaah-haji-indonesia.mp4".split(),stdin=subprocess.PIPE)
for i in range(int(DUR*FPS)): p.stdin.write(frame(i/FPS).tobytes())
p.stdin.close();p.wait()
