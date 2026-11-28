# Draws assets/looks-sheet.png (the 10 looks from looks.md) for the Skill Atlas card.
from PIL import Image, ImageDraw, ImageFont
F='/System/Library/Fonts/Supplemental/'
b=lambda s: ImageFont.truetype(F+'Arial Bold.ttf',s); r=lambda s: ImageFont.truetype(F+'Arial.ttf',s)
looks=[
("3D animated film","default","Stories with people, family, emotion",(236,140,90)),
("Glossy 3D product render","","Explainers, cutaways, mechanisms",(120,160,210)),
("Claymation","tested on Wan","Warm, funny, nostalgic",(214,120,96)),
("Watercolor","","Gentle, emotional, wellbeing, gifts",(130,180,190)),
("Paper cut-out","","Storybook, kids and family, simple steps",(230,190,110)),
("Wool / felt","","Cosy, home, winter, kids",(190,150,200)),
("Anime / comic","","Young audiences, energetic hooks",(240,110,130)),
("Editorial collage","","News-style hooks, myths vs facts",(90,90,90)),
("Motion graphics","","Step-by-step, comparisons, how-to",(80,170,140)),
("Photoreal phone footage","","Creator remakes, product in hand",(150,130,110)),
]
cw,ch,gx,gy,x0,y0=720,148,40,24,60,170
W=1600; H=y0+5*ch+4*gy+60
im=Image.new('RGB',(W,H),(250,248,244)); d=ImageDraw.Draw(im)
d.text((60,44),"Trendjack Animator · 10 looks",font=b(46),fill=(30,30,30))
d.text((60,104),"One look per ad, written into every image and clip prompt. Any other style can be described the same way.",font=r(24),fill=(110,110,110))
for i,(n,tag,best,c) in enumerate(looks):
    col,row=i%2,i//2; x=x0+col*(cw+gx); y=y0+row*(ch+gy)
    d.rounded_rectangle([x,y,x+cw,y+ch],18,fill=(255,255,255),outline=(225,222,215),width=2)
    d.rounded_rectangle([x,y,x+16,y+ch],8,fill=c); d.rectangle([x+8,y,x+16,y+ch],fill=c)
    d.text((x+44,y+30),n,font=b(34),fill=(30,30,30))
    if tag:
        tw=d.textlength(tag,font=b(20)); d.rounded_rectangle([x+cw-tw-60,y+30,x+cw-28,y+66],16,fill=c)
        d.text((x+cw-tw-44,y+36),tag,font=b(20),fill=(255,255,255))
    d.text((x+44,y+88),"Best for: "+best,font=r(24),fill=(90,90,90))
im.save(__file__.replace('make_looks_sheet.py','looks-sheet.png')); print(im.size)
