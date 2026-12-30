"""Original raster artwork for Macaque Extras and AppImage fallback icons."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import sys

S=3
N=128
WHITE='#F8F3E9'; INK='#233039'; GOLD='#FFD483'; BLUE='#91D7F0'; GREEN='#BDE2B0'; RED='#F58A88'
COLORS={
    'pdf':'#9A484B','pages':'#446E9C','pdftext':'#8D5A45','sheet':'#3C8058',
    'table':'#526F8B','md':'#596295','qr':'#356F78','bars':'#70648A',
    'tags':'#A05B48','sum':'#527688','zip':'#A27B3C','diff':'#596E7C',
    'json':'#527A61','lint':'#55678C','photo_fit':'#427E86','contact_sheet':'#706297',
    'subtitle_sync':'#356E89','text_workshop':'#986E45','file_catalog':'#4D806C','palette':'#936598',
    'trail':'#877748','speedway':'#A04743','outbreak':'#596D4F','street_brawl':'#76547D',
    'gimp':'#71584E','audacity':'#3D6C92','freecad':'#A74E47','joplin':'#416BA1',
    'musescore':'#395D8F','obsidian':'#7656A4','openshot':'#368096','shotcut':'#467B6D',
}

class Canvas:
    def __init__(self,color):
        self.im=Image.new('RGBA',(N*S,N*S))
        self.d=ImageDraw.Draw(self.im)
        self.round((9,13,119,122),20,'#17212A99')
        self.round((7,5,121,118),21,INK)
        # Soft dimensional tile with a graduated surface and a bright top edge.
        mask=Image.new('L',self.im.size)
        ImageDraw.Draw(mask).rounded_rectangle(self.box((10,8,118,115)),radius=18*S,fill=255)
        rgb=tuple(int(color[i:i+2],16) for i in (1,3,5))
        gradient=Image.new('RGBA',self.im.size)
        gd=ImageDraw.Draw(gradient)
        for y in range(N*S):
            factor=1.25-.46*y/(N*S-1)
            gd.line((0,y,N*S,y),fill=tuple(min(255,round(c*factor)) for c in rgb)+(255,))
        self.im.paste(gradient,(0,0),mask)
        self.d=ImageDraw.Draw(self.im)
        self.round((13,11,115,112),16,None,'#FFFFFF35',1)
    @staticmethod
    def box(coords):return tuple(round(a*S) for a in coords)
    def round(self,b,r,fill,outline=None,w=2):
        self.d.rounded_rectangle(self.box(b),radius=r*S,fill=fill,outline=outline,width=w*S)
    def rect(self,b,fill,outline=None,w=2):
        self.d.rectangle(self.box(b),fill=fill,outline=outline,width=w*S)
    def ellipse(self,b,fill,outline=None,w=2):
        self.d.ellipse(self.box(b),fill=fill,outline=outline,width=w*S)
    def line(self,points,color=INK,w=4):
        self.d.line([self.box(p) for p in points],fill=color,width=w*S,joint='curve')
    def poly(self,points,fill,outline=None,w=2):
        pts=[self.box(p) for p in points]
        self.d.polygon(pts,fill=fill)
        if outline:self.d.line(pts+[pts[0]],fill=outline,width=w*S,joint='curve')
    def text(self,at,value,size,fill=INK):
        try:font=ImageFont.truetype('DejaVuSans-Bold.ttf',size*S)
        except OSError:font=ImageFont.load_default()
        self.d.text(self.box(at),value,font=font,fill=fill,anchor='mm')
    def page(self,x=32,y=24,w=55,h=79,fill=WHITE,fold=True):
        if fold:
            self.poly([(x,y),(x+w-16,y),(x+w,y+16),(x+w,y+h),(x,y+h)],fill,INK,2)
            self.poly([(x+w-16,y),(x+w-16,y+16),(x+w,y+16)],'#D9E0DF',INK,2)
        else:self.round((x,y,x+w,y+h),4,fill,INK)
    def rows(self,x,y,w,n=3,gap=11,color=INK):
        for i in range(n):self.line([(x,y+i*gap),(x+w-(i%2)*10,y+i*gap)],color,3)
    def picture(self,x=27,y=30,w=74,h=57):
        self.round((x,y,x+w,y+h),5,WHITE,INK)
        self.rect((x+5,y+5,x+w-5,y+h-5),BLUE)
        self.ellipse((x+w*.65,y+h*.16,x+w*.83,y+h*.39),GOLD)
        self.poly([(x+5,y+h-5),(x+w*.35,y+h*.40),(x+w*.58,y+h*.73),(x+w*.74,y+h*.56),(x+w-5,y+h-5)],'#48816F')
    def grid(self,x=30,y=34,w=67,h=60,columns=3,rows=4):
        self.round((x,y,x+w,y+h),4,WHITE,INK)
        self.rect((x+2,y+2,x+w-2,y+14),GREEN)
        for i in range(1,columns):self.line([(x+w*i/columns,y+1),(x+w*i/columns,y+h-1)],'#648474',2)
        for j in range(1,rows):self.line([(x+1,y+h*j/rows),(x+w-1,y+h*j/rows)],'#648474',2)
    def play(self,x,y,r=15):
        self.ellipse((x-r,y-r,x+r,y+r),GOLD,INK)
        self.poly([(x-4,y-8),(x+8,y),(x-4,y+8)],INK)
    def arrow(self,start,end,color=WHITE):
        import math
        self.line([start,end],color,5)
        dx,dy=end[0]-start[0],end[1]-start[1]
        length=max(1,math.hypot(dx,dy));u,v=dx/length,dy/length
        self.poly([end,(end[0]-11*u+7*v,end[1]-11*v-7*u),(end[0]-11*u-7*v,end[1]-11*v+7*u)],color)
    def save(self,path):
        self.im.resize((N,N),Image.Resampling.LANCZOS).save(path)

def draw(key):
    c=Canvas(COLORS[key])
    if key=='pdf':
        c.page(30,28,58,73);c.page(40,21,58,73)
        c.round((29,62,99,88),5,RED,INK);c.text((64,75),'PDF',19)
        c.rows(49,42,30,2,9)
    elif key=='pages':
        c.page(23,30,57,70);c.page(47,22,57,70)
        c.ellipse((50,55,88,93),GOLD,INK);c.text((69,74),'1–3',15)
    elif key=='pdftext':
        c.page(25,20,59,82);c.rows(35,45,37,4,9)
        c.round((62,63,106,104),6,GOLD,INK);c.text((84,84),'Aa',20)
    elif key in ('sheet','table','file_catalog'):
        if key=='file_catalog':
            c.round((22,35,108,99),7,GOLD,INK);c.round((22,27,62,44),4,GOLD,INK)
            c.grid(34,40,63,58,3,4)
        else:
            c.grid(25,28,78,72,4 if key=='sheet' else 3,5 if key=='sheet' else 4)
            if key=='sheet':c.round((19,70,57,105),5,GREEN,INK);c.text((38,87),'X',24)
            else:c.round((60,75,106,105),4,BLUE,INK);c.text((83,89),'CSV',15)
    elif key=='md':
        c.page(29,23,70,80);c.text((63,52),'M↓',28);c.rows(39,72,48,2,11)
    elif key=='qr':
        c.round((25,25,103,103),8,WHITE,INK)
        for x,y in ((32,32),(72,32),(32,72)):
            c.rect((x,y,x+22,y+22),INK);c.rect((x+4,y+4,x+18,y+18),WHITE);c.rect((x+8,y+8,x+14,y+14),INK)
        for x,y in ((62,32),(62,48),(74,61),(89,61),(60,74),(91,75),(72,89),(61,94),(91,92)):
            c.rect((x,y,x+6,y+6),INK)
    elif key=='bars':
        c.round((23,30,105,96),6,WHITE,INK)
        for x,w in [(30,3),(37,5),(46,2),(51,6),(62,3),(70,5),(80,2),(86,4),(94,3)]:
            c.rect((x,39,x+w,76),INK)
        c.text((64,86),'123456',11)
    elif key=='tags':
        c.ellipse((23,24,103,104),'#2B3843',WHITE)
        c.ellipse((45,46,81,82),GOLD,INK);c.ellipse((59,59,67,67),INK)
        c.poly([(73,25),(104,31),(105,49),(84,62),(67,48)],BLUE,INK);c.ellipse((89,34,96,41),WHITE,INK)
    elif key=='sum':
        c.page(25,24,58,78);c.text((54,60),'#',38)
        c.ellipse((65,66,108,109),GREEN,INK);c.line([(76,87),(84,96),(99,79)],INK,5)
    elif key=='zip':
        c.round((24,28,103,101),10,GOLD,INK)
        c.rect((57,30,70,78),INK)
        for y in range(32,76,8):c.rect((59+(y//8%2)*4,y,66+(y//8%2)*4,y+4),WHITE)
        c.round((53,75,74,94),4,WHITE,INK);c.rect((60,80,67,88),INK)
    elif key=='diff':
        c.page(20,30,54,70);c.page(56,22,53,70);c.rows(27,45,28,3,11,RED);c.rows(63,39,31,3,11,'#46835D')
        c.ellipse((48,70,80,102),GOLD,INK);c.text((64,86),'±',23)
    elif key=='json':
        c.round((23,30,105,99),7,INK,WHITE)
        c.text((64,64),'{ }',38,GREEN)
    elif key=='lint':
        c.round((23,26,105,100),7,INK,WHITE);c.text((55,55),'Py',25,BLUE)
        c.ellipse((66,66,107,107),GREEN,INK);c.line([(75,87),(83,95),(98,78)],INK,5)
    elif key=='photo_fit':
        c.picture(30,35,68,53)
        for a,b in [((20,43),(20,22)),((20,22),(42,22)),((108,43),(108,22)),((108,22),(86,22)),((20,83),(20,105)),((20,105),(42,105)),((108,83),(108,105)),((108,105),(86,105))]:c.line([a,b],WHITE,4)
    elif key=='contact_sheet':
        c.round((18,22,110,104),7,WHITE,INK)
        for x in (25,66):
            for y in (31,64):
                c.picture(x,y,35,27)
    elif key=='subtitle_sync':
        c.round((21,34,107,86),7,INK,WHITE)
        c.rect((33,56,95,76),'#516777')
        c.text((64,66),'CC',22,WHITE)
        c.ellipse((64,75,107,115),GOLD,INK);c.line([(85,83),(85,95),(94,99)],INK,3)
    elif key=='text_workshop':
        c.page(24,21,68,83);c.text((54,48),'Aa',26);c.rows(35,70,43,2,10)
        c.poly([(75,90),(96,51),(107,57),(86,97),(73,103)],GOLD,INK);c.poly([(75,90),(86,97),(73,103)],WHITE,INK)
    elif key=='palette':
        c.ellipse((22,24,106,102),WHITE,INK);c.ellipse((77,76,93,92),INK)
        for x,y,col in [(35,44,RED),(55,36,GOLD),(76,45,GREEN),(38,65,BLUE),(56,78,'#B69ADD')]:c.ellipse((x-8,y-8,x+8,y+8),col,INK,1)
    elif key=='trail':
        c.poly([(27,67),(31,42),(47,31),(77,31),(93,42),(99,67)],WHITE,INK,3)
        c.round((23,66,105,86),3,GOLD,INK);c.line([(20,82),(109,82)],INK,5)
        for x in (39,88):c.ellipse((x-13,76,x+13,102),INK);c.ellipse((x-8,81,x+8,97),'#B89B6E');c.ellipse((x-3,86,x+3,92),INK)
        c.line([(48,33),(48,66)],'#B49775',2);c.line([(78,33),(78,66)],'#B49775',2)
    elif key=='speedway':
        c.poly([(22,71),(35,58),(43,45),(82,45),(94,58),(106,68),(106,85),(22,85)],RED,INK,3)
        c.poly([(45,50),(79,50),(89,63),(39,63)],BLUE,INK)
        c.round((20,80,108,90),2,WHITE,INK)
        for x in (42,88):c.ellipse((x-12,80,x+12,104),INK);c.ellipse((x-6,86,x+6,98),WHITE)
        c.line([(26,36),(48,36)],GOLD,5);c.line([(34,25),(63,25)],GOLD,4)
    elif key=='outbreak':
        c.ellipse((27,24,101,93),GREEN,INK);c.round((43,77,85,104),6,GREEN,INK)
        for x in (49,78):c.ellipse((x-14,48,x+14,69),INK);c.ellipse((x-5,52,x+5,62),RED)
        c.poly([(64,67),(57,78),(71,78)],INK)
        for x in (48,56,64,72,80):c.line([(x,88),(x,102)],INK,2)
        c.line([(39,33),(55,40),(46,47)],RED,3)
    elif key=='street_brawl':
        c.round((31,54,91,96),13,GOLD,INK,3);c.round((48,18,68,65),9,GOLD,INK,3)
        c.round((66,23,85,65),9,GOLD,INK,3);c.round((82,36,101,76),9,GOLD,INK,3)
        c.round((23,51,50,76),10,GOLD,INK,3);c.round((45,91,87,108),6,RED,INK)
        c.line([(51,77),(63,80),(75,76)],'#9C6D45',3)
    elif key=='gimp':
        c.picture(23,30,79,60)
        c.poly([(68,76),(96,34),(103,40),(77,82)],GOLD,INK);c.poly([(68,76),(77,82),(62,91),(58,88)],WHITE,INK)
    elif key=='audacity':
        c.line([(22,64),(35,64),(43,37),(52,85),(61,25),(70,100),(79,44),(88,77),(96,64),(107,64)],GOLD,5)
        c.line([(23,100),(105,100)],WHITE,3)
    elif key=='freecad':
        c.poly([(64,24),(104,45),(64,67),(24,45)],BLUE,INK)
        c.poly([(24,45),(64,67),(64,106),(24,84)],'#C6DBE6',INK)
        c.poly([(64,67),(104,45),(104,84),(64,106)],'#7FA8C0',INK)
        c.line([(64,24),(64,37)],WHITE,3)
    elif key=='joplin':
        c.round((29,22,99,103),6,BLUE,INK);c.rect((34,28,44,98),'#3D7090');c.round((49,31,93,95),3,WHITE,INK)
        c.rows(56,49,30,4,10);c.poly([(68,30),(80,30),(80,52),(74,46),(68,52)],GOLD,INK)
    elif key=='musescore':
        for y in range(37,86,11):c.line([(22,y),(106,y)],WHITE,2)
        c.ellipse((35,67,57,83),GOLD,INK);c.ellipse((75,55,97,71),GOLD,INK)
        c.line([(54,73),(54,31),(94,22),(94,60)],GOLD,5)
    elif key=='obsidian':
        c.poly([(62,21),(103,47),(91,98),(58,110),(26,81),(31,39)],'#B7A3E8',INK,3)
        c.poly([(62,21),(58,110),(26,81),(31,39)],'#7964B3',INK)
        c.poly([(62,21),(103,47),(78,68),(58,110)],'#D6C9F2',INK)
        c.poly([(103,47),(91,98),(58,110),(78,68)],'#66518E',INK)
    elif key in ('openshot','shotcut'):
        c.round((22,40,106,100),7,INK,WHITE)
        c.poly([(22,40),(103,24),(107,41),(26,56)],WHITE,INK)
        for x in (36,60,84):c.line([(x,38-(x-36)//6),(x+10,48-(x-36)//6)],INK,5)
        if key=='openshot':c.play(64,75,16)
        else:
            c.line([(35,69),(93,69)],BLUE,5);c.line([(35,84),(93,84)],GOLD,5)
            c.line([(70,58),(70,95)],WHITE,3)
    else:raise KeyError(key)
    return c

def generate(target):
    target=Path(target);target.mkdir(parents=True,exist_ok=True)
    for key in COLORS:draw(key).save(target/(key+'.png'))

if __name__=='__main__':
    generate(sys.argv[1])
