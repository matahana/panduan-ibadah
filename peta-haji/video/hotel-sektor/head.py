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
