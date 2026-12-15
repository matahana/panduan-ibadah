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
LO='#FBE7DC';GRY='#b9b4a0'
def pop(lt,d): return ease((lt-d)/.35)
def chip(d,x,y,s,size=22,fill=YL,ink=INK):
    w=d.textlength(s,font=F(size))+24;d.rounded_rectangle([x-w/2,y-size*.85,x+w/2,y+size*.85],12,fill=fill,outline=INK,width=3);txt(d,(x,y),s,size,ink)
TITLE={'rincian':('WAKTU SATU UMRAH','Rata-rata resmi · Jumadil Awal 1448 H',OR),'tawaf':('WAKTU THAWAF','7 putaran · tergantung posisi',OR),
'sai':("WAKTU SA'I",'7 lintasan Safa–Marwah',GR),'waktu':('JAM LEBIH LENGANG','Data umrah · otoritas Saudi (2024)',GY),
'haji':('SAAT PUNCAK HAJI','Thawaf ifadah lebih padat',OR),'jantung':('JEMAAH JANTUNG','Rencanakan waktu & tenaga',RD)}
INFO={'rincian':[('TOTAL 124 MENIT',INK),('Rata-rata umrah, bukan haji',OR),('Tergantung lantai & kepadatan',GY)],
'tawaf':[('52 MENIT RATA-RATA · 60–90 DI ATAS',INK),('Sangat padat: 3–4 jam (laporan)',RD),('Sumber beragam, angka berupa kisaran',GY)],
'sai':[("50 MENIT · 7 LINTASAN",INK),('±3 km lebih, rata-rata ±7 menit/lintasan',OR),('Safa mulai · Marwah selesai',GY)],
'waktu':[('3 JENDELA LEBIH LENGANG',INK),('12.00–14.00 terik: hati-hati',OR),('Data umrah; puncak haji lebih padat',GY)],
'haji':[('PUNCAK HAJI: LEBIH PADAT',INK),('Abaikan tawaran kursi roda tidak resmi',OR),('Sumber: Kemenag via NU Online (2023)',GY)],
'jantung':[('JEDA · MINUM · KURSI RODA',INK),('Total >2 jam: atur tenaga',OR),('Tanya dokter & pembimbing ibadah',GY)]}
def T(subs,st,i): return subs[min(i,len(subs)-1)][0]-st
def arcseg(d,c,r,a0,a1,col,w=34):
    if a1>a0: d.arc([c[0]-r,c[1]-r,c[0]+r,c[1]+r],-90+a0,-90+a1,fill=col,width=w)
def hook(d,t):
    txt(d,(356,170),'THAWAF + SA’I',34,OR);txt(d,(356,246),'BERAPA MENIT?',58)
    c=(356,560);R=170;card(d,c[0]-230,c[1]-230,460,460,CARD,8)
    segs=[(12,GRY),(52,OR),(10,GRY),(50,GR)];tot=124;p=ease((t-.9)/4.5);a=0;acc=0
    for m,col in segs:
        s=a;e=a+360*m/tot
        arcseg(d,c,R,s,min(e,360*p),col)
        a=e
    d.ellipse([c[0]-R+22,c[1]-R+22,c[0]+R-22,c[1]+R-22],fill=CARD)
    mins=int(124*p);txt(d,(356,540),f'{mins}',72);txt(d,(356,606),'MENIT',28,GY)
    card(d,126,820,468,86,YL);txt(d,(360,863),'RATA-RATA RESMI UMRAH',30,maxw=440)
def rincian(d,t,lt,st,subs):
    card(d,24,262,664,540)
    segs=[(12,GRY,'jalan ke area thawaf'),(52,OR,'THAWAF'),(10,GRY,"pindah ke lorong sa'i"),(50,GR,"SA'I")]
    X0=52;SC=600/124;x=X0;cum=0;shown=0
    d.rounded_rectangle([X0-4,396,X0+604,466],14,fill='#ece8d4',outline=INK,width=3)
    for i,(m,col,lab) in enumerate(segs):
        t0=T(subs,st,i)+.2;p=ease((lt-t0)/1.0)
        w=m*SC*p
        if w>0: d.rectangle([x,402,x+w,460],fill=col)
        shown+=m*p
        if p>0:
            y=520+i*58;d.rounded_rectangle([60,y,100,y+36],8,fill=col,outline=INK,width=3)
            txt(d,(116,y+18),f'{m} menit',26,a='lm');txt(d,(256,y+18),lab,22,GY if col==GRY else col,a='lm',b=False if col==GRY else True,maxw=410)
        x+=m*SC
    txt(d,(356,326),f'{int(round(shown))}',84);txt(d,(356,386-0),'',10)
    txt(d,(500,334),'MENIT',28,GY,a='lm')
    if lt>=T(subs,st,4)+.3: chip(d,356,744,'2 jam 4 menit · rata-rata umrah',24)
    txt(d,(356,790),'Sumber: Otoritas Dua Masjid Suci (via Himpuh, Madaninews, IslamOmroep)',15,GY,b=False)
def tawaf(d,t,lt,st,subs):
    card(d,24,262,664,540)
    AX0=254;PX=406/240
    rows=[('PELATARAN','rata-rata resmi',52,52,OR,'52 mnt',0),('LANTAI ATAS','jalan kaki',60,90,OR,'60–90 mnt',1),('SANGAT PADAT','lantai atas',180,240,RD,'3–4 jam',2),('SKUTER','±7 mnt/putaran',50,50,GR,'±50 mnt',3)]
    for k in range(0,241,60):
        x=AX0+k*PX;d.line([(x,290),(x,730)],fill='#dcd7c2',width=2);txt(d,(x,750),'0' if k==0 else f'{k//60} jam',17,GY,b=False)
    for n,sub,a,b,col,lab,si in rows:
        y=316+si*108;p=ease((lt-T(subs,st,si)-.1)/.9)
        if p<=0:continue
        txt(d,(44,y+14),n,21,a='lm');txt(d,(44,y+44),sub,16,GY,a='lm',b=False)
        w=a*PX*p;d.rounded_rectangle([AX0,y,AX0+max(w,4),y+56],10,fill=col,outline=INK,width=3)
        if b>a:
            w2=(b-a)*PX*p;d.rounded_rectangle([AX0+a*PX,y,AX0+a*PX+w2,y+56],10,fill='#f0b79a' if col==OR else '#e9a2a8',outline=INK,width=3)
        if p>.95: txt(d,(AX0+b*PX+10,y+28),lab,24,a='lm') if b*PX+AX0<560 else txt(d,(AX0+b*PX-6,y+28),lab,22,INK,a='rm')
    txt(d,(356,788),'Terang = kisaran atas · sumber: Otoritas Saudi, catatan jemaah, NU Online, Himpuh',15,GY,b=False)
def sai(d,t,lt,st,subs):
    card(d,24,262,664,540);XA,XB,Y=120,600,560
    LAP=2.4;t0=T(subs,st,0)+.3;el=max(0,lt-t0);lap=min(7,int(el//LAP)+1);fin=el>=7*LAP
    txt(d,(356,330),f'LINTASAN {lap if not fin else 7}/7',48)
    for i in range(7):
        done=fin or i<lap-1;d.rounded_rectangle([96+i*78,392,96+i*78+66,428],8,fill=GR if done else CARD,outline=INK,width=3)
        txt(d,(129+i*78,410),str(i+1),20,'white' if done else GY)
    d.polygon([(XA-70,Y+30),(XA-10,Y-70),(XA+50,Y+30)],fill='#e9e4cf',outline=INK);d.polygon([(XB-50,Y+30),(XB+10,Y-70),(XB+70,Y+30)],fill='#e9e4cf',outline=INK)
    txt(d,(XA-10,Y+62),'SAFA',26);txt(d,(XB+10,Y+62),'MARWAH',26)
    for xx in range(XA,XB,26): d.line([(xx,Y+30),(xx+14,Y+30)],fill=INK,width=4)
    if el>0 and not fin:
        u=(el%LAP)/LAP;u=ease(u) if False else u;pos=u if (lap%2==1) else 1-u
        walker(d,XA+(XB-XA)*pos,Y,t)
    elif fin: walker(d,XB,Y,0)
    if lt>=T(subs,st,1)+.2: chip(d,356,490,'±400–450 m per lintasan',22)
    if lt>=T(subs,st,2)+.2:
        mn=int(round(50*min(1,(lap-1+(0 if fin else (el%LAP)/LAP))/7))) if not fin else 50
        chip(d,356,690,f'≈ {mn} / 50 menit',26,fill=LG if False else YL)
    if lt>=T(subs,st,3)+.1: chip(d,356,748,'60% jemaah: lantai 2',22,LO)
    txt(d,(356,788),'Skematik · waktu dipercepat · sumber: Otoritas Saudi, Madain Project',15,GY,b=False)
def waktu(d,t,lt,st,subs):
    card(d,24,262,664,540);X0,W=44,624;PXH=W/24;Y=470
    d.rounded_rectangle([X0,Y,X0+W,Y+70],12,fill='#ece8d4',outline=INK,width=3)
    for h in range(0,25,4): d.line([(X0+h*PXH,Y+70),(X0+h*PXH,Y+84)],fill=INK,width=3);txt(d,(X0+h*PXH,Y+106),f'{h:02d}',18,GY,b=False)
    wins=[(6,8,'06–08',.2),(12,14,'12–14',2.2),(2,4,'02–04',4.2)];base=T(subs,st,1)
    for a,b,lab,off in wins:
        p=ease((lt-base-off)/.6)
        if p>0:
            d.rectangle([X0+a*PXH,Y+3,X0+a*PXH+(b-a)*PXH*p,Y+67],fill=GR)
            if p>.9: chip(d,X0+(a+b)/2*PXH,Y-34,lab,20,CARD)
    if lt>=T(subs,st,2)+.2:
        x0,x1=X0+11*PXH,X0+15*PXH
        for i in range(0,int(x1-x0),12): d.line([(x0+i,Y+70),(x0+i+10,Y)],fill=OR,width=4)
        c=(X0+13*PXH,Y-96);d.ellipse([c[0]-26,c[1]-26,c[0]+26,c[1]+26],fill=YL,outline=INK,width=4)
        for k in range(8):
            a=math.radians(k*45+t*20);d.line([(c[0]+34*math.cos(a),c[1]+34*math.sin(a)),(c[0]+48*math.cos(a),c[1]+48*math.sin(a))],fill=INK,width=4)
        chip(d,X0+13*PXH,Y+150,'TERIK',22,LO)
    txt(d,(200,300),'JAM DALAM SEHARI',24,GY)
    txt(d,(356,788),'Data umrah (detikHikmah via Gulf News, 2024) · bukan jadwal resmi haji',15,GY,b=False)
def rows(d,lt,R,times,y0=300,h=124,gap=140):
    for i,(s,c,fill) in enumerate(R):
        p=pop(lt,times[i])
        if p<=0:continue
        x=40-(1-p)*60;card(d,x,y0+i*gap,632,h,fill,6)
        d.ellipse([x+18,y0+i*gap+h/2-22,x+62,y0+i*gap+h/2+22],fill=c);txt(d,(x+40,y0+i*gap+h/2),str(i+1),24,'white')
        Lw=wrap(d,s,F(25),530)
        for j,l in enumerate(Lw): txt(d,(x+82,y0+i*gap+h/2+(j-(len(Lw)-1)/2)*31),l,25,a='lm')
def frame(t):
    im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
    k,st,en,subs=next((m for m in M if m[1]<=t<m[2]),M[0] if t<1 else M[-1]);lt=t-st;sl=int(40*(1-ease(lt/.4)))
    cur=next((s for a,b,s in subs if a<=t<b),'')
    if k!='end':
        txt(d,(28,34),'dr. Laode M. Matahana, Sp.JP',19,a='lm')
        d.rectangle([28,56,692,64],fill='#ddd8c4');d.rectangle([28,56,28+664*t/DUR,64],fill=OR)
    if k in TITLE:
        n,sub,c=TITLE[k];card(d,24,88+sl,664,140);d.rounded_rectangle([40,104+sl,60,212+sl],8,fill=c)
        txt(d,(84,138+sl),n,38,a='lm',maxw=590);txt(d,(84,186+sl),sub,24,GY,a='lm',b=False,maxw=590)
    if k=='hook': hook(d,t)
    if k=='rincian': rincian(d,t,lt,st,subs)
    if k=='tawaf': tawaf(d,t,lt,st,subs)
    if k=='sai': sai(d,t,lt,st,subs)
    if k=='waktu': waktu(d,t,lt,st,subs)
    if k=='haji': rows(d,lt,[('THAWAF IFADAH di puncak haji: lebih padat dari umrah',OR,CARD),('Waktu bisa lebih lama dari angka umrah (perkiraan)',GY,YL),('Lansia, risti, disabilitas: layanan resmi kursi roda atau skuter',GR,CARD)],[T(subs,st,0)+.3,T(subs,st,0)+5,T(subs,st,1)+.2])
    if k=='jantung': rows(d,lt,[('Bisa >2 jam: rencanakan jeda duduk & minum sesuai anjuran dokter',OR,CARD),('Penyakit jantung / PPOK: kursi roda disarankan',RD,'#FBE3E3'),("Sa'i berkendara sah bila ada uzur: tanya pembimbing ibadah",GR,CARD)],[T(subs,st,0)+.3,T(subs,st,1)+.2,T(subs,st,2)+.2])
    if k=='bahaya':
        txt(d,(356,160),'TANDA BAHAYA',54,RD)
        for i,s in enumerate(['NYERI DADA','SESAK','BERDEBAR','MAU PINGSAN']):
            if lt>.3+i*.6: card(d,100,230+i*104,520,78,'#FBE3E3');txt(d,(360,269+i*104),s,38,RD)
        if lt>3.4: card(d,50,670,620,170);txt(d,(360,718),'BERHENTI · DUDUK',36,GR);txt(d,(360,786),'PANGGIL PETUGAS',44)
        if lt>T(subs,st,1): txt(d,(360,900),'Jangan paksakan putaran berikutnya',28,maxw=640)
    if k in INFO:
        card(d,24,828,664,196);L=INFO[k];step=170/len(L)
        for i,(s,c) in enumerate(L):
            if lt>.4+i*1.3: txt(d,(356,842+step*(i+.5)),s,32 if i==0 else 24,c,maxw=620)
    if k=='cta':
        txt(d,(356,170),'MEMBANTU?',52)
        for i,(s,c,tm) in enumerate([('LIKE',OR,0),('TULIS DI KOMENTAR',INK,1),('IKUTI',GR,2),('BAGIKAN KE CALON JEMAAH',OR,2)]):
            if lt>=(subs[tm][0]-st)+(1.5 if i==3 else 0):
                y=260+i*128;card(d,70,y,540,92,c);txt(d,(340,y+46),s,34,'white',maxw=500)
        if lt>subs[1][0]-st+.3: card(d,70,790,540,80,YL,5);txt(d,(340,830),'Rencanakan waktu & tenaga',28)
    if k=='end':
        txt(d,(340,120),'Suka videonya?',46);txt(d,(340,180),'Like • Komentar • Bagikan',32,OR)
        txt(d,(340,238),'Ada pertanyaan soal thawaf dan sa’i? Tulis di komentar.',22,b=False,maxw=600)
        txt(d,(340,290),'Ikuti agar tidak ketinggalan.',28);txt(d,(340,328),'Follow dan serap semua ilmunya.',23,b=False)
        card(d,40,370,590,300)
        for i,(s,sz) in enumerate([('dr. Laode Muhammadin Matahana, Sp.JP',27),('Pemeriksaan lanjutan:',21),('Poli Jantung RS Bahteramas Prov. Sultra',23),('Poli Jantung RS Muna Barat',23),('Apotik Shanum Farma',23)]):
            txt(d,(335,410+i*55),s,sz,maxw=560,b=i<2)
        for i,s in enumerate(['Edukasi umum, bukan pengganti pemeriksaan dokter.','Waktu = rata-rata umrah; berbeda tiap lantai dan kepadatan.','Fiqih: ikuti pembimbing ibadah.','Sumber: Otoritas Dua Masjid Suci via Himpuh/Madaninews;','NU Online; detikHikmah; Madain Project; catatan jemaah.']):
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
p=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -f f32le -ar {SR} -ac 1 -i mix.f32 -af loudnorm=I=-14:TP=-2 -ar 48000 -c:v libx264 -crf 21 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart -shortest waktu-thawaf-sai-jemaah-haji-umrah.mp4".split(),stdin=subprocess.PIPE)
for i in range(int(DUR*FPS)): p.stdin.write(frame(i/FPS).tobytes())
p.stdin.close();p.wait()
