from PIL import Image, ImageDraw, ImageFont
F='/tmp/gh/videos/fonts/LilitaOne-Regular.ttf'
def title(img, lines, y, color='#fde047', rot=-3):
    layer=Image.new('RGBA', img.size, (0,0,0,0)); d=ImageDraw.Draw(layer)
    for text,size in lines:
        f=ImageFont.truetype(F,size)
        while d.textlength(text,font=f)>980: size-=4; f=ImageFont.truetype(F,size)
        d.text((540,y),text,font=f,fill=color,anchor='mm',stroke_width=max(8,size//9),stroke_fill='#1f1235')
        y+=int(size*1.05)
    layer=layer.rotate(rot,resample=Image.BICUBIC,center=(540,y-100))
    img.alpha_composite(layer)
def make(src,out,lines,y):
    im=Image.open(src).convert('RGBA'); title(im,lines,y); im.convert('RGB').save(out,quality=92)
#make('/tmp/vid/stills4/c_k2.png','/tmp/vid/covers/b4_k2_leftovers_v2.jpg',[('WHO ATE MY',150),('LEFTOVERS?',170),('(the evidence)',80)],380)
#make('/tmp/vid/stills4/c_k5.png','/tmp/vid/covers/b4_k5_five_more_minutes.jpg',[('"5 MORE',160),('MINUTES..."',160),('(3 hours later)',80)],380)
