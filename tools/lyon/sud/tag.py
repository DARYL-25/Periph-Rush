# mur de béton tagué : graffitis dessinés pour le jeu
import cv2,numpy as np; from PIL import Image,ImageDraw,ImageFont,ImageFilter
A='/home/claude/periph-rush/assets/lyon/'; b=cv2.imread(A+'mur.webp')[:,:,::-1]; im=Image.fromarray(np.hstack([b,b[:,::-1],b])[:,:1280]); rg=np.random.default_rng(4); F='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
for t,x,y,s,f1,f2,ct in(('SAONE',20,215,150,(205,210,215),(120,130,140),(20,20,24)),('RHO',610,190,175,(240,120,40),(250,205,60),(30,20,60)),('KLEM',905,225,140,(90,180,205),(225,235,240),(15,30,60)),('ZOU',470,330,80,(230,70,130),(250,170,200),(20,20,20)),('69',1180,150,120,(120,190,80),(220,235,120),(20,40,20))):
    L=Image.new('RGBA',(1280,512)); xx=x
    for ch in t:
        g=Image.new('L',(320,360)); d=ImageDraw.Draw(g); d.text((60,30),ch,font=ImageFont.truetype(F,s),fill=255,stroke_width=s//11); g=g.rotate(float(rg.uniform(-13,13)),center=(140,140)).filter(ImageFilter.GaussianBlur(s/22)).point(lambda v:255 if v>120 else 0)
        o=g.filter(ImageFilter.MaxFilter(2*(s//16)+1)); oy=y-60+int(rg.uniform(-14,14)); L.paste(Image.new('RGBA',g.size,ct+(255,)),(xx-60,oy),o)
        a=np.array(g); yy=np.linspace(0,1,360)[:,None,None]; yy=np.clip((yy-.15)/.5,0,1); c=(np.array(f1)*(1-yy)+np.array(f2)*yy)*np.ones((360,320,1)); L.paste(Image.fromarray(c.astype(np.uint8)),(xx-60,oy),Image.fromarray(a)); xx+=int(s*.62)
    al=np.array(L.getchannel('A')).astype(float); al*=.86+.14*rg.random((512,1280)); L.putalpha(Image.fromarray(np.clip(al*.93,0,255).astype(np.uint8))); im.paste(L,(0,0),L)
d=ImageDraw.Draw(im)
for k in range(9):
    x,y=rg.uniform(0,1200),rg.uniform(150,420); p=[(x+i*9+rg.uniform(-7,7),y+rg.uniform(-26,26)) for i in range(9)]; d.line(p,fill=[(20,20,25),(190,40,40),(240,240,240),(40,60,150)][k%4],width=4,joint='curve')
a=np.array(im)[:,:,::-1].astype(float); g=np.repeat(np.hstack([b,b[:,::-1],b])[:,:1280].mean(2)[...,None],3,2); a*=.75+.25*g/g.mean(); cv2.imwrite(A+'tag.webp',np.clip(a,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,84]); cv2.imwrite('/tmp/s.png',a)
