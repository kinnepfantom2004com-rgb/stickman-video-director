import os
import math
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


W, H, FPS, TARGET_FPS = 1920, 1080, 24, 60
ROOT = Path(__file__).resolve().parent
TMP = ROOT / "render"
TMP.mkdir(parents=True, exist_ok=True)

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

ASSET_ROOT = ROOT.parents[1] / "skills" / "directing-stickman-videos" / "assets" / "b8" / "olympian-pantheon-v1"


def reference_character(name, panel=0):
    path = ASSET_ROOT / name
    image = Image.open(path).convert("RGBA")
    if name == "zeus-action-sheet.jpg":
        w = image.width // 3
        image = image.crop((w * panel, 0, w * (panel + 1), image.height))
    if name == "hades-palace-sheet.jpg":
        w = image.width // 2
        image = image.crop((w * panel, 0, w * (panel + 1), image.height))
    if name in ("zeus-action-sheet.jpg","hades-palace-sheet.jpg"):
        px = image.load()
        for y in range(image.height):
            for x in range(image.width):
                r,g,b,a = px[x,y]
                if r > 238 and g > 238 and b > 238:
                    px[x,y]=(r,g,b,0)
        return image
    w = image.width // 2
    return image.crop((w * panel, 0, w * (panel + 1), image.height))

SCENES = [
    ("Акт I. Тайна, которую нельзя было раскрывать", "Задолго до появления первых цивилизаций существовали те, кого люди впоследствии назвали богами.", "Alex спускается в древний храм.", "Alex: Что это за место?", "temple"),
    ("Медальон с тремя глазами", "При прикосновении храм начинает дрожать.", "Alex: Он теплый. Как будто живой.", "Неизвестный голос: Наконец-то ты вернулся.", "medallion"),
    ("Голос богов", "Огромный глаз появляется на каменной стене.", "Alex: Кто ты?", "Голос: Тот, чье имя люди боялись произносить.", "eye"),
    ("Видение Олимпа", "Зевс поднял руку, и молнии раскололи небо.", "Alex: Это Олимп? Значит, легенды правдивы?", "Афина: Легенды — лишь обрывки правды.", "olympus"),
    ("Предупреждение Афины", "Перед Алексом появляется Афина.", "Афина: Ты пробудил то, что должно было оставаться забытым.", "Alex: Как мне это остановить?", "athena"),
    ("Бог обмана", "Из темноты выходит Локи.", "Локи: Ты слишком доверчив, Алекс.", "Алекс: Назови своё имя.", "loki"),
    ("Сделка", "Локи предлагает Алексу раскрыть тайну.", "Локи: Афина рассказала тебе только половину.", "Алекс: Не должен. Но у тебя нет выбора.", "deal"),
    ("Египетская тайна", "На горизонте появляется Анубис.", "Алекс: Почему египетские боги тоже здесь?", "Локи: Потому что все они боялись одного существа.", "egypt"),
    ("Древо миров", "Иггдрасиль охватывает бесчисленные миры.", "Локи: Греки называли его Хаосом.", "Алекс: И что с ним случилось?", "tree"),
    ("Война богов", "Боги сражаются с огромной тенью.", "Локи: Мы победили. Но цена оказалась ужасной.", "Алекс: Кого вы уничтожили?", "war"),
    ("Запечатанный бог", "Алекс и Локи подходят к гигантским воротам.", "Алекс: Значит, он всё ещё жив?", "Локи: Он никогда не умирал.", "gate"),
    ("Знак избранного", "Золотой символ появляется на руке Алекса.", "Алекс: Что происходит со мной?", "Локи: Ты не случайно нашёл медальон.", "mark"),
    ("Второе предупреждение", "Образ Афины начинает разрушаться.", "Афина: Алекс! Не слушай его!", "Локи: Он хочет занять место Первого бога.", "warning"),
    ("Настоящая цель", "Алекс отступает от Локи.", "Алекс: Ты использовал меня!", "Локи: Я лишь привёл тебя туда, куда ты всегда должен был прийти.", "confront"),
    ("Пробуждение", "Врата раскалываются.", "Первый бог: Кто осмелился разбудить меня?", "Локи: Тот, кто вернулся за своим троном.", "awakening"),
    ("Неожиданное признание", "Алекс оказывается между Локи и Первым богом.", "Первый бог: Ты привёл ко мне моего сына.", "Алекс: Что?", "son"),
    ("Истина о происхождении", "Первый бог раскрывает тайну Алекса.", "Первый бог: Ты — последняя часть моей силы.", "Алекс: Значит, вся моя жизнь была ложью?", "truth"),
    ("Предательство Локи", "Локи атакует Алекса.", "Локи: Я тысячи лет ждал этого момента!", "Алекс: Ты хотел стать Первым богом!", "betrayal"),
    ("Пробуждение наследника", "Всё вокруг замирает.", "Алекс: Я положу конец вашей войне.", "Первый бог: Тогда кем же ты станешь?", "heir"),
    ("Последняя загадка", "Алекс смотрит прямо в камеру.", "Неизвестный голос: Ты всё ещё думаешь, что это твоя первая жизнь?", "Рассказчик: А что, если древние боги никогда не исчезали?", "ending"),
]


def font(size, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT, size)


def wrap(text, draw, fnt, max_width):
    words = text.split()
    lines, line = [], ""
    for word in words:
        test = word if not line else line + " " + word
        if draw.textbbox((0, 0), test, font=fnt)[2] <= max_width:
            line = test
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def caption(draw, text, y=830):
    fnt = font(44, True)
    lines = wrap(text, draw, fnt, 1680)
    line_h = 58
    top = y - (len(lines) - 1) * line_h / 2
    for i, line in enumerate(lines):
        box = draw.textbbox((0, 0), line, font=fnt)
        w = box[2] - box[0]
        x = (W - w) // 2
        yy = int(top + i * line_h)
        draw.rounded_rectangle((x - 26, yy - 12, x + w + 26, yy + 48), radius=18, fill=(10, 14, 24, 224))
        draw.text((x, yy), line, font=fnt, fill=(248, 244, 232), stroke_width=2, stroke_fill=(18, 18, 28))


def gradient(draw, top, bottom):
    for y in range(H):
        t = y / (H - 1)
        c = tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3))
        draw.line((0, y, W, y), fill=c)


def alex(draw, x, y, scale=1.0, gold=False):
    outline=(12,18,34)
    navy=(21,31,67)
    navy_hi=(38,72,120)
    turquoise=(43,190,203)
    skin=(246,196,158)
    orange=(244,116,45)
    orange_hi=(255,158,72)
    gold_c=(255,208,70)
    s=scale
    # legs and shoes
    draw.polygon([(int(x-72*s),int(y+72*s)),(int(x-22*s),int(y+72*s)),(int(x-35*s),int(y+230*s)),(int(x-92*s),int(y+230*s))], fill=(29,35,58), outline=outline)
    draw.polygon([(int(x+22*s),int(y+72*s)),(int(x+72*s),int(y+72*s)),(int(x+92*s),int(y+230*s)),(int(x+35*s),int(y+230*s))], fill=(29,35,58), outline=outline)
    draw.rounded_rectangle((int(x-105*s),int(y+218*s),int(x-25*s),int(y+250*s)),radius=int(18*s),fill=(16,19,31),outline=outline,width=max(3,int(6*s)))
    draw.rounded_rectangle((int(x+25*s),int(y+218*s),int(x+105*s),int(y+250*s)),radius=int(18*s),fill=(16,19,31),outline=outline,width=max(3,int(6*s)))
    # hoodie, sleeves and hands
    draw.polygon([(int(x-92*s),int(y-78*s)),(int(x+92*s),int(y-78*s)),(int(x+118*s),int(y+92*s)),(int(x-118*s),int(y+92*s))],fill=orange,outline=outline)
    draw.polygon([(int(x-82*s),int(y-58*s)),(int(x-118*s),int(y+92*s)),(int(x-178*s),int(y+168*s)),(int(x-122*s),int(y+190*s)),(int(x-48*s),int(y+82*s))],fill=orange_hi,outline=outline)
    draw.polygon([(int(x+82*s),int(y-58*s)),(int(x+118*s),int(y+92*s)),(int(x+178*s),int(y+168*s)),(int(x+122*s),int(y+190*s)),(int(x+48*s),int(y+82*s))],fill=orange,outline=outline)
    draw.ellipse((int(x-190*s),int(y+158*s),int(x-120*s),int(y+228*s)),fill=skin,outline=outline,width=max(3,int(6*s)))
    draw.ellipse((int(x+120*s),int(y+158*s),int(x+190*s),int(y+228*s)),fill=skin,outline=outline,width=max(3,int(6*s)))
    # face
    draw.polygon([(int(x-82*s),int(y-210*s)),(int(x+82*s),int(y-210*s)),(int(x+68*s),int(y-105*s)),(int(x+42*s),int(y-62*s)),(int(x-42*s),int(y-62*s)),(int(x-68*s),int(y-105*s))],fill=skin,outline=outline)
    # messy navy hair
    draw.polygon([(int(x-88*s),int(y-205*s)),(int(x-56*s),int(y-278*s)),(int(x-10*s),int(y-238*s)),(int(x+20*s),int(y-282*s)),(int(x+48*s),int(y-246*s)),(int(x+92*s),int(y-270*s)),(int(x+84*s),int(y-176*s)),(int(x+48*s),int(y-210*s)),(int(x+12*s),int(y-188*s)),(int(x-30*s),int(y-218*s)),(int(x-58*s),int(y-188*s))],fill=navy,outline=outline)
    draw.polygon([(int(x-58*s),int(y-238*s)),(int(x-20*s),int(y-270*s)),(int(x+10*s),int(y-230*s))],fill=navy_hi)
    draw.polygon([(int(x+30*s),int(y-260*s)),(int(x+78*s),int(y-245*s)),(int(x+54*s),int(y-205*s))],fill=turquoise)
    # eyes and expression
    eye=gold_c if gold else (35,68,112)
    draw.ellipse((int(x-52*s),int(y-158*s),int(x-16*s),int(y-122*s)),fill=(255,255,250),outline=outline,width=max(2,int(4*s)))
    draw.ellipse((int(x+16*s),int(y-158*s),int(x+52*s),int(y-122*s)),fill=(255,255,250),outline=outline,width=max(2,int(4*s)))
    draw.ellipse((int(x-40*s),int(y-146*s),int(x-24*s),int(y-130*s)),fill=eye)
    draw.ellipse((int(x+24*s),int(y-146*s),int(x+40*s),int(y-130*s)),fill=eye)
    draw.polygon([(int(x-5*s),int(y-118*s)),(int(x+5*s),int(y-118*s)),(int(x+12*s),int(y-98*s)),(int(x-12*s),int(y-98*s))],fill=(218,145,120))
    draw.arc((int(x-32*s),int(y-96*s),int(x+32*s),int(y-62*s)),0,180,fill=(116,49,50),width=max(2,int(4*s)))
    # hood details
    draw.line((int(x-32*s),int(y-45*s),int(x-10*s),int(y+20*s)),fill=(205,78,32),width=max(3,int(5*s)))
    draw.line((int(x+32*s),int(y-45*s),int(x+10*s),int(y+20*s)),fill=(205,78,32),width=max(3,int(5*s)))


def athena(draw, x, y, scale=1.0):
    s=scale
    outline=(15,18,31)
    silver=(208,217,225); silver_hi=(244,247,248); silver_dark=(102,120,145)
    blue=(70,190,255); skin=(238,192,168)
    gold=(255,203,82)
    # spear and cape
    draw.line((int(x+112*s),int(y-330*s),int(x+150*s),int(y+245*s)),fill=(92,109,133),width=max(5,int(10*s)))
    draw.polygon([(int(x-110*s),int(y-125*s)),(int(x-190*s),int(y+100*s)),(int(x-145*s),int(y+260*s)),(int(x+60*s),int(y+150*s)),(int(x+60*s),int(y-80*s))],fill=(44,64,104),outline=outline)
    # legs
    draw.polygon([(int(x-55*s),int(y+95*s)),(int(x-8*s),int(y+95*s)),(int(x-20*s),int(y+260*s)),(int(x-82*s),int(y+260*s))],fill=silver_dark,outline=outline)
    draw.polygon([(int(x+8*s),int(y+95*s)),(int(x+55*s),int(y+95*s)),(int(x+82*s),int(y+260*s)),(int(x+20*s),int(y+260*s))],fill=silver_dark,outline=outline)
    # armor skirt and breastplate
    draw.polygon([(int(x-82*s),int(y-95*s)),(int(x+82*s),int(y-95*s)),(int(x+118*s),int(y+118*s)),(int(x+70*s),int(y+210*s)),(int(x-70*s),int(y+210*s)),(int(x-118*s),int(y+118*s))],fill=silver,outline=outline)
    draw.polygon([(int(x-70*s),int(y-75*s)),(int(x+70*s),int(y-75*s)),(int(x+48*s),int(y+70*s)),(int(x-48*s),int(y+70*s))],fill=silver_hi,outline=outline)
    draw.ellipse((int(x-42*s),int(y-46*s),int(x+42*s),int(y+38*s)),fill=(72,91,128),outline=gold,width=max(3,int(6*s)))
    # helmet and face
    draw.ellipse((int(x-72*s),int(y-260*s),int(x+72*s),int(y-112*s)),fill=skin,outline=outline,width=max(4,int(7*s)))
    draw.polygon([(int(x-82*s),int(y-235*s)),(int(x-60*s),int(y-330*s)),(int(x+60*s),int(y-330*s)),(int(x+82*s),int(y-235*s)),(int(x+58*s),int(y-180*s)),(int(x-58*s),int(y-180*s))],fill=silver_dark,outline=outline)
    draw.polygon([(int(x-68*s),int(y-320*s)),(int(x+68*s),int(y-320*s)),(int(x+30*s),int(y-260*s)),(int(x-30*s),int(y-260*s))],fill=silver_hi,outline=outline)
    draw.polygon([(int(x-60*s),int(y-180*s)),(int(x+60*s),int(y-180*s)),(int(x+45*s),int(y-142*s)),(int(x-45*s),int(y-142*s))],fill=silver_hi)
    draw.ellipse((int(x-48*s),int(y-205*s),int(x-14*s),int(y-178*s)),fill=(255,255,248),outline=outline,width=max(2,int(4*s)))
    draw.ellipse((int(x+14*s),int(y-205*s),int(x+48*s),int(y-178*s)),fill=(255,255,248),outline=outline,width=max(2,int(4*s)))
    draw.ellipse((int(x-38*s),int(y-196*s),int(x-20*s),int(y-178*s)),fill=blue)
    draw.ellipse((int(x+20*s),int(y-196*s),int(x+38*s),int(y-178*s)),fill=blue)
    draw.arc((int(x-28*s),int(y-164*s),int(x+28*s),int(y-130*s)),0,180,fill=(120,48,65),width=max(2,int(4*s)))


def loki(draw, x, y, scale=1.0):
    s=scale
    outline=(10,13,20)
    skin=(223,174,150); green=(62,190,111); dark=(19,24,25); green_dark=(25,65,43)
    # long coat
    draw.polygon([(int(x-92*s),int(y-90*s)),(int(x+92*s),int(y-90*s)),(int(x+125*s),int(y+220*s)),(int(x+42*s),int(y+245*s)),(int(x-42*s),int(y+245*s)),(int(x-125*s),int(y+220*s))],fill=dark,outline=outline)
    draw.polygon([(int(x-86*s),int(y-80*s)),(int(x-24*s),int(y+20*s)),(int(x-42*s),int(y+238*s)),(int(x-125*s),int(y+220*s))],fill=green_dark,outline=outline)
    draw.polygon([(int(x+86*s),int(y-80*s)),(int(x+24*s),int(y+20*s)),(int(x+42*s),int(y+238*s)),(int(x+125*s),int(y+220*s))],fill=green_dark,outline=outline)
    # face
    draw.ellipse((int(x-72*s),int(y-250*s),int(x+72*s),int(y-108*s)),fill=skin,outline=outline,width=max(4,int(7*s)))
    # hair
    draw.polygon([(int(x-78*s),int(y-220*s)),(int(x-64*s),int(y-310*s)),(int(x-18*s),int(y-280*s)),(int(x+18*s),int(y-315*s)),(int(x+64*s),int(y-276*s)),(int(x+78*s),int(y-220*s)),(int(x+52*s),int(y-250*s)),(int(x+24*s),int(y-270*s)),(int(x-24*s),int(y-270*s)),(int(x-52*s),int(y-250*s))],fill=(18,22,23),outline=outline)
    draw.polygon([(int(x-94*s),int(y-210*s)),(int(x-58*s),int(y-280*s)),(int(x-42*s),int(y-145*s))],fill=(18,22,23),outline=outline)
    draw.polygon([(int(x+94*s),int(y-210*s)),(int(x+58*s),int(y-280*s)),(int(x+42*s),int(y-145*s))],fill=(18,22,23),outline=outline)
    # eyes and mischievous smile
    draw.ellipse((int(x-48*s),int(y-195*s),int(x-12*s),int(y-166*s)),fill=(235,255,226),outline=outline,width=max(2,int(4*s)))
    draw.ellipse((int(x+12*s),int(y-195*s),int(x+48*s),int(y-166*s)),fill=(235,255,226),outline=outline,width=max(2,int(4*s)))
    draw.ellipse((int(x-38*s),int(y-184*s),int(x-20*s),int(y-166*s)),fill=green)
    draw.ellipse((int(x+20*s),int(y-184*s),int(x+38*s),int(y-166*s)),fill=green)
    draw.arc((int(x-38*s),int(y-150*s),int(x+38*s),int(y-108*s)),0,180,fill=(104,54,58),width=max(3,int(5*s)))
    # horns/small green magic
    draw.ellipse((int(x-120*s),int(y+100*s),int(x-82*s),int(y+138*s)),fill=green)
    for k in range(3):
        ang=k*2.1
        ex=int(x-130*s+math.cos(ang)*90*s); ey=int(y+120*s+math.sin(ang)*70*s)
        draw.line((int(x-100*s),int(y+118*s),ex,ey),fill=green,width=max(2,int(5*s)))


def primordial(draw, x, y, scale=1.0):
    s=scale
    r=int(240*s)
    # colossal aura
    for k in range(8,0,-1):
        rr=r*k//8
        col=(18+k*2,14+k*2,26+k*2,255)
        draw.ellipse((x-rr*2,y-rr*2,x+rr*2,y+rr*2),fill=col)
    # crowned silhouette
    draw.polygon([(int(x-320*s),int(y+320*s)),(int(x-230*s),int(y-80*s)),(int(x-110*s),int(y-220*s)),(int(x-70*s),int(y-420*s)),(int(x-10*s),int(y-260*s)),(int(x+70*s),int(y-420*s)),(int(x+110*s),int(y-220*s)),(int(x+230*s),int(y-80*s)),(int(x+320*s),int(y+320*s))],fill=(7,8,16),outline=(255,190,56))
    # golden cracks
    cracks=[((-180,-100,-20,-220),(20,20)),((-110,-20,20,-160),(40,40)),((120,-40,200,-190),(20,40)),((160,120,260,-40),(30,20)),((-200,100,-300,-20),(10,30))]
    for pts,_ in cracks:
        ax,ay,bx,by=pts
        draw.line((int(x+ax*s),int(y+ay*s),int(x+bx*s),int(y+by*s)),fill=(255,190,54),width=max(4,int(10*s)))
        mx=(ax+bx)//2; my=(ay+by)//2
        draw.line((int(x+mx*s),int(y+my*s),int(x+(mx+35)*s),int(y+(my-45)*s)),fill=(255,190,54),width=max(3,int(7*s)))
    # enormous glowing eyes
    draw.ellipse((int(x-210*s),int(y-95*s),int(x-60*s),int(y-25*s)),fill=(255,211,70),outline=(255,238,150),width=max(4,int(8*s)))
    draw.ellipse((int(x+60*s),int(y-95*s),int(x+210*s),int(y-25*s)),fill=(255,211,70),outline=(255,238,150),width=max(4,int(8*s)))


def draw_scene(i, frame):
    title, _, line2, line3, kind = SCENES[i]
    im = Image.new("RGBA", (W, H), (8,10,18,255))
    d = ImageDraw.Draw(im)

    palettes = {
        "temple": ((12,18,38),(48,26,18),(68,148,190)),
        "medallion": ((18,12,10),(80,42,18),(255,184,55)),
        "eye": ((10,12,24),(45,20,30),(255,198,61)),
        "olympus": ((25,38,78),(80,58,102),(255,210,94)),
        "athena": ((20,32,57),(51,54,92),(92,181,255)),
        "loki": ((8,24,18),(24,48,34),(84,205,120)),
        "deal": ((12,16,24),(46,30,26),(92,214,139)),
        "egypt": ((73,35,22),(137,69,42),(255,155,76)),
        "tree": ((8,20,28),(24,62,54),(119,223,156)),
        "war": ((18,14,28),(84,28,35),(255,176,68)),
        "gate": ((8,13,28),(34,32,48),(255,199,66)),
        "mark": ((20,18,29),(67,43,32),(255,205,76)),
        "warning": ((12,21,45),(36,46,86),(90,178,255)),
        "confront": ((9,14,20),(38,30,36),(89,197,120)),
        "awakening": ((8,9,18),(32,26,40),(255,198,70)),
        "son": ((12,12,24),(52,40,34),(255,206,72)),
        "truth": ((12,16,38),(54,44,67),(255,210,92)),
        "betrayal": ((8,16,22),(35,41,44),(95,220,125)),
        "heir": ((24,18,32),(74,43,54),(255,208,78)),
        "ending": ((5,7,12),(15,17,25),(255,205,72)),
    }
    top,bottom,accent=palettes[kind]
    gradient(d, top, bottom)

    # Optical texture and atmospheric depth
    for gy in range(0,H,18):
        d.line((0,gy,W,gy),fill=(255,255,255,4),width=1)
    for j in range(260):
        gx=(j*119+i*43)%W
        gy=(j*71+j*j*7+i*29)%H
        d.point((gx,gy),fill=(255,245,205,38))

    t=frame/FPS
    phase=(t/15)*math.tau
    for j in range(45):
        x=(j*137 + i*91 + int(t*38*(j%3+1)))%W
        y=(j*83 + int(math.sin(t*1.5+j)*22))%H
        r=2+(j%4)
        d.ellipse((x-r,y-r,x+r,y+r), fill=accent+(150,))

    # scene architecture
    if kind in ("temple","gate","awakening","mark","ending","confront","warning","deal","eye"):
        d.rectangle((0,720,W,H), fill=(8,10,18,190))
        for px in range(180,1760,360):
            d.rectangle((px,300,px+70,760), fill=(48,52,66,255), outline=(112,118,132,255), width=8)
            d.rectangle((px-30,280,px+100,330), fill=(64,68,82,255))

    if kind=="medallion":
        cx,cy=960,540
        r=135
        d.ellipse((cx-r,cy-r,cx+r,cy+r), fill=(214,155,44), outline=(255,229,126), width=10)
        d.ellipse((cx-95,cy-95,cx+95,cy+95), outline=(85,48,18), width=8)
        for a in range(0,360,120):
            rad=math.radians(a+t*12)
            ex=int(cx+55*math.cos(rad)); ey=int(cy+55*math.sin(rad))
            d.ellipse((ex-18,ey-18,ex+18,ey+18), fill=(255,223,92), outline=(42,24,10), width=6)

    if kind=="eye":
        cx,cy=960,420
        d.ellipse((cx-310,cy-150,cx+310,cy+150), fill=(38,25,10), outline=(255,194,68), width=12)
        d.ellipse((cx-70,cy-70,cx+70,cy+70), fill=(255,207,72), outline=(31,20,8), width=8)
        d.ellipse((cx-28,cy-28,cx+28,cy+28), fill=(5,8,12))

    if kind=="olympus":
        plate=ROOT/"assets"/"olympus-1.jpg"
        if plate.exists():
            bg=Image.open(plate).convert("RGBA").resize((W,H),Image.Resampling.LANCZOS)
            im=Image.alpha_composite(im,bg)
            d=ImageDraw.Draw(im)
        d.polygon([(0,620),(300,430),(520,600),(760,380),(980,580),(1220,350),(1450,540),(1920,360),(1920,1080),(0,1080)], fill=(46,55,94,255))
        for px in range(650,1270,120):
            d.rectangle((px,380,px+45,610), fill=(206,201,185,255))
        zeus=reference_character("zeus-action-sheet.jpg",2).resize((620,207),Image.Resampling.LANCZOS)
        im.alpha_composite(zeus,(650,270))

    if kind=="egypt":
        d.polygon([(220,760),(520,240),(820,760)], fill=(168,117,73,255))
        d.polygon([(1050,760),(1400,330),(1750,760)], fill=(184,126,78,255))

    if kind=="tree":
        trunk=ImageDraw.Draw(im)
        trunk.polygon([(850,1080),(910,1080),(940,530),(980,530),(1010,1080),(1070,1080)], fill=(69,43,31,255))
        for a in range(0,360,30):
            rad=math.radians(a+t*5)
            ex=int(960+430*math.cos(rad)); ey=int(470+260*math.sin(rad))
            d.line((960,470,ex,ey), fill=(74,54,38,255), width=18)
            d.ellipse((ex-24,ey-24,ex+24,ey+24), fill=(78,153,110,255))

    if kind=="war":
        plate=ROOT/"assets"/"olympus-3.jpg"
        if plate.exists():
            bg=Image.open(plate).convert("RGBA").resize((W,H),Image.Resampling.LANCZOS)
            im=Image.alpha_composite(bg,im)
            d=ImageDraw.Draw(im)
        loki(d,1450,760,0.65)
        primordial(d,960,560,0.75)
        alex(d,500,780,0.55)
        zeus=reference_character("zeus-action-sheet.jpg",1).resize((520,174),Image.Resampling.LANCZOS)
        im.alpha_composite(zeus,(700,350))

    # foreground characters
    if kind in ("temple","medallion","eye","loki","deal","gate","mark","confront","betrayal","heir","ending","son","truth","athena","warning"):
        alex(d,470,820,0.75,gold=("mark" in kind or "heir" in kind or "ending" in kind or "son" in kind or "truth" in kind))
    if kind in ("gate","loki","deal","egypt","tree","war","warning","confront","betrayal","son","truth","heir"):
        loki(d,1450,800,0.72)
        if kind in ("loki","deal","confront","betrayal","war","warning"):
            hades=reference_character("hades-palace-sheet.jpg",0).resize((760,380),Image.Resampling.LANCZOS)
            glow=Image.new("RGBA",(760,380),(30,170,92,28))
            glow.alpha_composite(hades,(0,0))
            im.alpha_composite(glow,(980,560))
            d=ImageDraw.Draw(im)
    if kind in ("athena","olympus","warning"):
        athena(d,1380,820,0.74)
    if kind in ("awakening","son","truth","betrayal","heir","ending"):
        plate=ROOT/"assets"/"olympus-2.jpg"
        if plate.exists() and kind!="ending":
            bg=Image.open(plate).convert("RGBA").resize((W,H),Image.Resampling.LANCZOS)
            dark=Image.new("RGBA",(W,H),(5,7,15,170))
            bg=Image.alpha_composite(bg,dark)
            im=Image.alpha_composite(bg,im)
            d=ImageDraw.Draw(im)
        primordial(d,960,520,0.65)

    # title and current line
    d.rectangle((80,70,1840,190), fill=(8,12,22,205), outline=(255,201,84,255), width=3)
    d.text((120,96), title, font=font(52,True), fill=(255,235,180), stroke_width=2, stroke_fill=(15,18,28))

    caption(d, line2)
    caption(d, line3, 960)

    act_no=i+1
    d.text((80,1002), f"{act_no:02d} / 20", font=font(30,True), fill=(255,255,255), stroke_width=1, stroke_fill=(12,12,18))

    # Cinematic vignette and restrained title-safe frame
    vignette=Image.new("RGBA",(W,H),(0,0,0,0))
    vd=ImageDraw.Draw(vignette)
    for edge in range(180):
        alpha=int(92*(1-edge/180))
        vd.rectangle((edge,0,edge,H),fill=(0,0,0,alpha//3))
        vd.rectangle((W-edge-1,0,W-edge,H),fill=(0,0,0,alpha//3))
        if edge<100:
            vd.rectangle((0,edge,W,edge),fill=(0,0,0,alpha//4))
            vd.rectangle((0,H-edge-1,W,H-edge),fill=(0,0,0,alpha//4))
    im=Image.alpha_composite(im,vignette)
    d=ImageDraw.Draw(im)
    d.rectangle((18,18,W-18,H-18),outline=(255,220,150,80),width=2)

    return im


def synthesize_audio(i):
    title, narration, line2, line3, kind = SCENES[i]
    if i in (0,):
        text = "Рассказчик: " + narration + " " + line2 + " " + line3
    else:
        text = " ".join((narration, line2, line3))
    out = TMP / f"scene_{i+1:02d}.wav"
    clean = text.replace("—"," ").replace("…","")
    subprocess.run(["espeak-ng","-v","ru","-s","145","-p","38","-w",str(out),clean], check=True)
    return out


def render_scene(i):
    wav=synthesize_audio(i)
    video=TMP/f"scene_{i+1:02d}.mp4"
    cmd=["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgba","-s",f"{W}x{H}",
         "-r",str(FPS),"-i","-","-i",str(wav),"-t","15","-r",str(TARGET_FPS),
         "-vf",f"fps={TARGET_FPS}","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",
         "-af","apad=pad_dur=15,loudnorm=I=-16:LRA=11:TP=-1.5","-c:a","aac","-b:a","192k",
         "-t","15","-shortest",str(video)]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    for frame in range(FPS*15):
        im=draw_scene(i,frame)
        p.stdin.write(im.tobytes())
    p.stdin.close()
    if p.wait()!=0:
        raise RuntimeError(f"ffmpeg failed for scene {i+1}")
    return video


def main():
    videos=[]
    for i in range(len(SCENES)):
        print(f"Rendering scene {i+1}/20", flush=True)
        videos.append(render_scene(i))
    concat=TMP/"concat.txt"
    concat.write_text("\n".join(f"file '{v}'" for v in videos),encoding="utf-8")
    final=ROOT/"alex-primordial-god.mp4"
    subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",str(concat),
                    "-map","0:v","-map","0:a","-c:v","copy","-c:a","aac","-b:a","192k","-t","300",
                    str(final)],check=True)
    print(final)


if __name__=="__main__":
    main()
