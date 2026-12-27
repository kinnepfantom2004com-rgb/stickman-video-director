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


def face_motion(draw, cx, cy, scale, eye_color, emotion, talking, t, width=62):
    s = scale
    emotion = {
        "curious":"surprised","uneasy":"worried","skeptical":"sly","wonder":"surprised",
        "wise":"neutral","stern":"determined","urgent":"worried","alarmed":"afraid",
        "wary":"worried","reflective":"neutral","grim":"angry","triumphant":"happy",
        "shocked":"surprised","hurt":"worried","mysterious":"sly","fierce":"angry",
        "furious":"angry","commanding":"determined",
    }.get(emotion,emotion)
    blink = (t + 0.3) % 3.4 < 0.12
    eye_y = int(cy)
    eye_dx = int(width * 0.43)
    eye_w = max(3, int(12 * s))
    eye_h = max(2, int(14 * s))
    ink = (22, 21, 29)
    if blink:
        draw.arc((cx-eye_dx-eye_w,eye_y-eye_h//2,cx-eye_dx+eye_w,eye_y+eye_h),185,355,fill=ink,width=max(2,int(4*s)))
        draw.arc((cx+eye_dx-eye_w,eye_y-eye_h//2,cx+eye_dx+eye_w,eye_y+eye_h),185,355,fill=ink,width=max(2,int(4*s)))
    else:
        for ex in (cx-eye_dx,cx+eye_dx):
            draw.ellipse((ex-eye_w,eye_y-eye_h,ex+eye_w,eye_y+eye_h),fill=(255,255,248),outline=ink,width=max(2,int(3*s)))
            iris=max(2,int(6*s))
            draw.ellipse((ex-iris,eye_y-iris,ex+iris,eye_y+iris),fill=eye_color)
            draw.ellipse((ex-iris//2,eye_y-iris//2,ex+iris//2,eye_y+iris//2),fill=(13,18,26))
            draw.ellipse((ex-iris//2,eye_y-iris,ex,eye_y-iris//2),fill=(255,255,255))
    brow_y = eye_y - int(19*s)
    brow_w = max(2,int(5*s))
    if emotion in ("angry","determined"):
        draw.line((cx-eye_dx-eye_w,brow_y-int(5*s),cx-eye_dx+eye_w,brow_y+int(2*s)),fill=ink,width=brow_w)
        draw.line((cx+eye_dx-eye_w,brow_y+int(2*s),cx+eye_dx+eye_w,brow_y-int(5*s)),fill=ink,width=brow_w)
    elif emotion in ("worried","surprised","afraid"):
        draw.arc((cx-eye_dx-eye_w,brow_y-int(10*s),cx-eye_dx+eye_w,brow_y+int(5*s)),190,340,fill=ink,width=brow_w)
        draw.arc((cx+eye_dx-eye_w,brow_y-int(10*s),cx+eye_dx+eye_w,brow_y+int(5*s)),200,350,fill=ink,width=brow_w)
    elif emotion == "sly":
        draw.line((cx-eye_dx-eye_w,brow_y+int(1*s),cx-eye_dx+eye_w,brow_y-int(3*s)),fill=ink,width=brow_w)
        draw.line((cx+eye_dx-eye_w,brow_y-int(4*s),cx+eye_dx+eye_w,brow_y+int(3*s)),fill=ink,width=brow_w)
    else:
        draw.line((cx-eye_dx-eye_w,brow_y,cx-eye_dx+eye_w,brow_y-int(2*s)),fill=ink,width=brow_w)
        draw.line((cx+eye_dx-eye_w,brow_y-int(2*s),cx+eye_dx+eye_w,brow_y),fill=ink,width=brow_w)
    mouth_y = eye_y + int(29*s)
    mouth_w = max(5,int(13*s))
    mouth_h = int((5 + 9*abs(math.sin(t*10.5))) * s) if talking else int(5*s)
    if emotion in ("worried","afraid"):
        draw.arc((cx-mouth_w,mouth_y-mouth_h,cx+mouth_w,mouth_y+mouth_h*2),190,350,fill=(107,48,53),width=max(2,int(3*s)))
    elif emotion in ("happy","sly"):
        draw.arc((cx-mouth_w,mouth_y-mouth_h,cx+mouth_w,mouth_y+mouth_h*2),10,170,fill=(107,48,53),width=max(2,int(3*s)))
    elif talking:
        draw.ellipse((cx-mouth_w,mouth_y-mouth_h,cx+mouth_w,mouth_y+mouth_h),fill=(87,35,48),outline=(57,27,34),width=max(1,int(2*s)))
        if mouth_h > 9*s:
            draw.line((cx-mouth_w//2,mouth_y,cx+mouth_w//2,mouth_y),fill=(255,228,212),width=max(1,int(2*s)))
    else:
        draw.line((cx-mouth_w,mouth_y,cx+mouth_w,mouth_y),fill=(107,48,53),width=max(2,int(3*s)))


def alex(draw, x, y, scale=1.0, gold=False, t=0.0, emotion="neutral", talking=False, walking=False):
    outline=(12,18,34)
    navy=(21,31,67)
    navy_hi=(38,72,120)
    turquoise=(43,190,203)
    skin=(246,196,158)
    orange=(244,116,45)
    orange_hi=(255,158,72)
    gold_c=(255,208,70)
    s=scale
    y = int(y + math.sin(t*math.tau*0.7)*5*s)
    arm_sway = math.sin(t*math.tau*0.8)*7*s
    stride = math.sin(t*8)*14*s if walking else 0
    # legs and shoes
    draw.polygon([(int(x-72*s),int(y+72*s)),(int(x-22*s),int(y+72*s)),(int(x-35*s-stride),int(y+230*s)),(int(x-92*s-stride),int(y+230*s))], fill=(29,35,58), outline=outline)
    draw.polygon([(int(x+22*s),int(y+72*s)),(int(x+72*s),int(y+72*s)),(int(x+92*s)+int(stride),int(y+230*s)),(int(x+35*s)+int(stride),int(y+230*s))], fill=(29,35,58), outline=outline)
    draw.rounded_rectangle((int(x-105*s-stride),int(y+218*s),int(x-25*s-stride),int(y+250*s)),radius=int(18*s),fill=(16,19,31),outline=outline,width=max(3,int(6*s)))
    draw.rounded_rectangle((int(x+25*s+stride),int(y+218*s),int(x+105*s+stride),int(y+250*s)),radius=int(18*s),fill=(16,19,31),outline=outline,width=max(3,int(6*s)))
    # hoodie, sleeves and hands
    draw.polygon([(int(x-92*s),int(y-78*s)),(int(x+92*s),int(y-78*s)),(int(x+118*s),int(y+92*s)),(int(x-118*s),int(y+92*s))],fill=orange,outline=outline)
    draw.polygon([(int(x-82*s),int(y-58*s)),(int(x-118*s),int(y+92*s)),(int(x-178*s),int(y+168*s+arm_sway)),(int(x-122*s),int(y+190*s+arm_sway)),(int(x-48*s),int(y+82*s))],fill=orange_hi,outline=outline)
    draw.polygon([(int(x+82*s),int(y-58*s)),(int(x+118*s),int(y+92*s)),(int(x+178*s),int(y+168*s-arm_sway)),(int(x+122*s),int(y+190*s-arm_sway)),(int(x+48*s),int(y+82*s))],fill=orange,outline=outline)
    draw.ellipse((int(x-190*s),int(y+158*s+arm_sway),int(x-120*s),int(y+228*s+arm_sway)),fill=skin,outline=outline,width=max(3,int(6*s)))
    draw.ellipse((int(x+120*s),int(y+158*s-arm_sway),int(x+190*s),int(y+228*s-arm_sway)),fill=skin,outline=outline,width=max(3,int(6*s)))
    # face
    draw.polygon([(int(x-82*s),int(y-210*s)),(int(x+82*s),int(y-210*s)),(int(x+68*s),int(y-105*s)),(int(x+42*s),int(y-62*s)),(int(x-42*s),int(y-62*s)),(int(x-68*s),int(y-105*s))],fill=skin,outline=outline)
    # messy navy hair
    draw.polygon([(int(x-88*s),int(y-205*s)),(int(x-56*s),int(y-278*s)),(int(x-10*s),int(y-238*s)),(int(x+20*s),int(y-282*s)),(int(x+48*s),int(y-246*s)),(int(x+92*s),int(y-270*s)),(int(x+84*s),int(y-176*s)),(int(x+48*s),int(y-210*s)),(int(x+12*s),int(y-188*s)),(int(x-30*s),int(y-218*s)),(int(x-58*s),int(y-188*s))],fill=navy,outline=outline)
    draw.polygon([(int(x-58*s),int(y-238*s)),(int(x-20*s),int(y-270*s)),(int(x+10*s),int(y-230*s))],fill=navy_hi)
    draw.polygon([(int(x+30*s),int(y-260*s)),(int(x+78*s),int(y-245*s)),(int(x+54*s),int(y-205*s))],fill=turquoise)
    # eyes and expression
    eye=gold_c if gold else (35,105,154)
    face_motion(draw,x,y-140*s,s,eye,emotion,talking,t,width=42)
    draw.polygon([(int(x-5*s),int(y-118*s)),(int(x+5*s),int(y-118*s)),(int(x+12*s),int(y-98*s)),(int(x-12*s),int(y-98*s))],fill=(218,145,120))
    # hood details
    draw.line((int(x-32*s),int(y-45*s),int(x-10*s),int(y+20*s)),fill=(205,78,32),width=max(3,int(5*s)))
    draw.line((int(x+32*s),int(y-45*s),int(x+10*s),int(y+20*s)),fill=(205,78,32),width=max(3,int(5*s)))


def athena(draw, x, y, scale=1.0, t=0.0, emotion="determined", talking=False):
    s=scale
    y = int(y + math.sin(t*math.tau*0.55 + 1)*4*s)
    spear_sway = math.sin(t*math.tau*0.4)*7*s
    outline=(15,18,31)
    silver=(208,217,225); silver_hi=(244,247,248); silver_dark=(102,120,145)
    blue=(70,190,255); skin=(238,192,168)
    gold=(255,203,82)
    # spear and cape
    draw.line((int(x+112*s+spear_sway),int(y-330*s),int(x+150*s+spear_sway),int(y+245*s)),fill=(92,109,133),width=max(5,int(10*s)))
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
    face_motion(draw,x,y-192*s,s,blue,emotion,talking,t,width=42)


def loki(draw, x, y, scale=1.0, t=0.0, emotion="sly", talking=False):
    s=scale
    y = int(y + math.sin(t*math.tau*0.62 + 2)*5*s)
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
    face_motion(draw,x,y-180*s,s,green,emotion,talking,t,width=42)
    # horns/small green magic
    draw.ellipse((int(x-120*s),int(y+100*s),int(x-82*s),int(y+138*s)),fill=green)
    for k in range(3):
        ang=k*2.1+t*1.1
        ex=int(x-130*s+math.cos(ang)*90*s); ey=int(y+120*s+math.sin(ang)*70*s)
        draw.line((int(x-100*s),int(y+118*s),ex,ey),fill=green,width=max(2,int(5*s)))


def anubis(draw, x, y, scale=1.0, t=0.0, emotion="stern", talking=False):
    s=scale
    bob=math.sin(t*math.tau*0.48+0.8)*4*s
    y=int(y+bob)
    ink=(12,13,22)
    obsidian=(25,32,49)
    blue=(80,118,163)
    gold=(241,190,75)
    # silhouette, long ears and jackal muzzle
    draw.polygon([(int(x-76*s),int(y-176*s)),(int(x-122*s),int(y-390*s)),(int(x-26*s),int(y-282*s)),(int(x+50*s),int(y-290*s)),(int(x+130*s),int(y-405*s)),(int(x+100*s),int(y-176*s))],fill=obsidian,outline=ink)
    draw.ellipse((int(x-84*s),int(y-260*s),int(x+84*s),int(y-95*s)),fill=(30,39,58),outline=ink,width=max(4,int(8*s)))
    draw.polygon([(int(x-47*s),int(y-184*s)),(int(x+47*s),int(y-184*s)),(int(x+34*s),int(y-112*s)),(int(x),int(y-74*s)),(int(x-34*s),int(y-112*s))],fill=(20,27,42),outline=ink)
    draw.ellipse((int(x-30*s),int(y-135*s),int(x+30*s),int(y-86*s)),fill=(37,44,58),outline=ink,width=max(2,int(4*s)))
    draw.ellipse((int(x-8*s),int(y-111*s),int(x+8*s),int(y-96*s)),fill=ink)
    # eye sockets and glowing amber eyes
    eye_y=int(y-218*s)
    blink=(t+0.9)%3.6<0.12
    for ex in (int(x-39*s),int(x+39*s)):
        draw.ellipse((ex-int(20*s),eye_y-int(13*s),ex+int(20*s),eye_y+int(13*s)),fill=(9,12,20),outline=(8,10,16),width=max(2,int(4*s)))
        glow=int(13*s+2*s*math.sin(t*8))
        eye_h=max(2,int(2*s)) if blink else glow//2
        draw.ellipse((ex-glow,eye_y-eye_h,ex+glow,eye_y+eye_h),fill=gold)
        draw.ellipse((ex-int(4*s),eye_y-int(8*s),ex+int(4*s),eye_y+int(8*s)),fill=(11,12,17))
    brow=(int(5*s),int(7*s))
    brow_shift=int(9*s*math.sin(t*0.7)) if emotion in ("stern","fierce") else 0
    draw.line((int(x-62*s),int(y-242*s-brow_shift),int(x-14*s),int(y-228*s)),fill=ink,width=max(3,brow[0]))
    draw.line((int(x+14*s),int(y-228*s),int(x+62*s),int(y-242*s-brow_shift)),fill=ink,width=max(3,brow[0]))
    jaw_open=int((5+17*abs(math.sin(t*10))) * s) if talking else 3*s
    draw.ellipse((int(x-17*s),int(y-114*s-jaw_open/2),int(x+17*s),int(y-91*s+jaw_open/2)),
                 fill=(22,17,22) if talking and jaw_open>8*s else (35,39,48),
                 outline=(8,10,16),width=max(2,int(3*s)))
    # gold nemes headdress, collar and kilt
    draw.polygon([(int(x-94*s),int(y-254*s)),(int(x-64*s),int(y-318*s)),(int(x+64*s),int(y-318*s)),(int(x+94*s),int(y-254*s)),(int(x+140*s),int(y+34*s)),(int(x+78*s),int(y-15*s)),(int(x+55*s),int(y-178*s)),(int(x-55*s),int(y-178*s)),(int(x-78*s),int(y-15*s)),(int(x-140*s),int(y+34*s))],fill=(31,55,82),outline=ink)
    draw.polygon([(int(x-62*s),int(y-316*s)),(int(x+62*s),int(y-316*s)),(int(x+43*s),int(y-276*s)),(int(x-43*s),int(y-276*s))],fill=gold,outline=ink)
    draw.polygon([(int(x-100*s),int(y-20*s)),(int(x+100*s),int(y-20*s)),(int(x+160*s),int(y+230*s)),(int(x-160*s),int(y+230*s))],fill=obsidian,outline=ink)
    draw.polygon([(int(x-104*s),int(y-10*s)),(int(x+104*s),int(y-10*s)),(int(x+130*s),int(y+48*s)),(int(x-130*s),int(y+48*s))],fill=gold,outline=ink)
    for j in range(5):
        yy=int(y+78*s+j*27*s)
        draw.line((int(x-110*s+j*7*s),yy,int(x+110*s-j*7*s),yy),fill=blue,width=max(2,int(3*s)))
    # slow ear/headdress flutter and small light motes
    sway=math.sin(t*2.7)*7*s
    draw.line((int(x-133*s),int(y-245*s),int(x-148*s+sway),int(y+45*s)),fill=(92,127,164),width=max(3,int(6*s)))
    draw.line((int(x+133*s),int(y-245*s),int(x+148*s-sway),int(y+45*s)),fill=(92,127,164),width=max(3,int(6*s)))
    for k in range(3):
        px=int(x+(k-1)*88*s+math.sin(t*2+k)*6*s)
        py=int(y-20*s+math.cos(t*2+k)*10*s)
        draw.ellipse((px-3,py-3,px+3,py+3),fill=(255,218,122))


def zeus(draw, x, y, scale=1.0, t=0.0, emotion="commanding", talking=False):
    s=scale
    bob=math.sin(t*math.tau*0.4+1)*4*s
    y=int(y+bob)
    ink=(24,21,28)
    hair=(196,190,177)
    shade=(104,112,130)
    white=(238,231,211)
    gold=(235,183,68)
    # legs and himation
    draw.line((int(x-42*s),int(y+188*s),int(x-70*s),int(y+330*s)),fill=ink,width=max(4,int(9*s)))
    draw.line((int(x+42*s),int(y+188*s),int(x+75*s),int(y+330*s)),fill=ink,width=max(4,int(9*s)))
    draw.polygon([(int(x-106*s),int(y-70*s)),(int(x+106*s),int(y-70*s)),(int(x+138*s),int(y+190*s)),(int(x-130*s),int(y+190*s))],fill=white,outline=ink)
    draw.polygon([(int(x-88*s),int(y-58*s)),(int(x+42*s),int(y-20*s)),(int(x+110*s),int(y+184*s)),(int(x+40*s),int(y+158*s))],fill=(125,143,169),outline=ink)
    for k in range(4):
        draw.line((int(x-70*s+k*20*s),int(y+15*s),int(x-28*s+k*31*s),int(y+154*s)),fill=(187,179,164),width=max(2,int(3*s)))
    # raised lightning arm
    arm_wave=math.sin(t*2.6)*12*s
    draw.line([(int(x+82*s),int(y-50*s)),(int(x+154*s),int(y-108*s+arm_wave)),(int(x+172*s),int(y-222*s+arm_wave))],fill=ink,width=max(5,int(13*s)))
    draw.ellipse((int(x+153*s),int(y-242*s+arm_wave),int(x+190*s),int(y-205*s+arm_wave)),fill=(249,226,194),outline=ink,width=max(2,int(4*s)))
    bolt_x=int(x+177*s); bolt_y=int(y-290*s+arm_wave)
    bolt=[(bolt_x+14*s,bolt_y-36*s),(bolt_x-15*s,bolt_y+1*s),(bolt_x+4*s,bolt_y+1*s),(bolt_x-16*s,bolt_y+43*s),(bolt_x+25*s,bolt_y-8*s),(bolt_x+5*s,bolt_y-8*s)]
    draw.polygon(bolt,fill=(255,220,82),outline=(255,249,190))
    if math.sin(t*9)>0.88:
        draw.line((int(x+185*s),int(y-253*s+arm_wave),int(x+226*s),int(y-280*s+arm_wave)),fill=(194,227,255),width=max(2,int(4*s)))
    # face, curly locks, beard
    draw.ellipse((int(x-88*s),int(y-300*s),int(x+88*s),int(y-105*s)),fill=(239,203,171),outline=ink,width=max(4,int(8*s)))
    for j in range(11):
        a=math.tau*j/11
        cx=int(x+math.cos(a)*76*s); cy=int(y-252*s+math.sin(a)*55*s)
        draw.ellipse((cx-28*s,cy-28*s,cx+28*s,cy+28*s),fill=hair,outline=ink,width=max(2,int(4*s)))
        draw.arc((cx-20*s,cy-17*s,cx+20*s,cy+17*s),190,325,fill=(232,222,204),width=max(2,int(3*s)))
    # laurel circlet and beard
    draw.arc((int(x-78*s),int(y-300*s),int(x+78*s),int(y-212*s)),190,350,fill=gold,width=max(4,int(9*s)))
    for side in (-1,1):
        for k in range(4):
            cx=int(x+side*(45+10*(k%2))*s)
            cy=int(y-130*s+k*21*s)
            draw.ellipse((cx-26*s,cy-22*s,cx+26*s,cy+24*s),fill=hair,outline=ink,width=max(2,int(4*s)))
            draw.arc((cx-20*s,cy-15*s,cx+22*s,cy+18*s),210,330,fill=(232,222,204),width=max(2,int(3*s)))
    draw.polygon([(int(x-50*s),int(y-145*s)),(int(x+50*s),int(y-145*s)),(int(x+40*s),int(y-60*s)),(int(x),int(y-18*s)),(int(x-40*s),int(y-60*s))],fill=hair,outline=ink)
    face_motion(draw,x,y-205*s,s,(53,63,79),emotion,talking,t,width=47)


def primordial(draw, x, y, scale=1.0, t=0.0, talking=False):
    s=scale
    y = int(y + math.sin(t*math.tau*0.25)*3*s)
    pulse=1+0.035*math.sin(t*math.tau*0.8)
    r=int(240*s*pulse)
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
        shimmer=int(180+55*(0.5+0.5*math.sin(t*5+ax)))
        draw.line((int(x+ax*s),int(y+ay*s),int(x+bx*s),int(y+by*s)),fill=(255,shimmer,54),width=max(4,int(10*s)))
        mx=(ax+bx)//2; my=(ay+by)//2
        draw.line((int(x+mx*s),int(y+my*s),int(x+(mx+35)*s),int(y+(my-45)*s)),fill=(255,190,54),width=max(3,int(7*s)))
    # enormous glowing eyes
    eye_blink=(t+1.1)%4.1<0.14
    eye_h=9*s if eye_blink else 35*s
    for ex in (x-135*s,x+135*s):
        draw.ellipse((int(ex-75*s),int(y-60*s-eye_h),int(ex+75*s),int(y-60*s+eye_h)),fill=(255,211,70),outline=(255,238,150),width=max(4,int(8*s)))
        pupil_w=max(3,int(9*s+4*s*(0.5+0.5*math.sin(t*3))))
        draw.ellipse((int(ex-pupil_w),int(y-60*s-eye_h//2),int(ex+pupil_w),int(y-60*s+eye_h//2)),fill=(31,17,12))
    if talking:
        mouth_h=int((6+22*abs(math.sin(t*9)))*s)
        draw.ellipse((int(x-38*s),int(y+48*s-mouth_h),int(x+38*s),int(y+48*s+mouth_h)),fill=(255,185,55),outline=(255,229,130),width=max(2,int(5*s)))


def speaker_role(label):
    normalized=label.lower()
    if "alex" in normalized or "алекс" in normalized:
        return "alex"
    if "афина" in normalized:
        return "athena"
    if "локи" in normalized:
        return "loki"
    if "анубис" in normalized:
        return "anubis"
    if "зевс" in normalized:
        return "zeus"
    if "первый бог" in normalized or "голос" in normalized:
        return "primordial"
    return None


def speaker_active(role, t, line2, line3):
    if speaker_role(line2) == role and 4.0 <= t < 8.5:
        return True
    if speaker_role(line3) == role and 8.5 <= t < 13.4:
        return True
    return False


def scene_emotion(role, kind):
    emotions={
        "alex": {
            "temple":"curious","medallion":"surprised","eye":"afraid","olympus":"surprised",
            "athena":"worried","loki":"uneasy","deal":"skeptical","egypt":"curious",
            "tree":"wonder","war":"afraid","gate":"afraid","mark":"surprised",
            "warning":"alarmed","confront":"angry","awakening":"afraid","son":"shocked",
            "truth":"hurt","betrayal":"angry","heir":"determined","ending":"mysterious",
        },
        "athena": {"athena":"stern","olympus":"wise","warning":"urgent","war":"fierce"},
        "loki": {"loki":"sly","deal":"sly","egypt":"wary","tree":"reflective","war":"grim",
                 "gate":"sly","warning":"smug","confront":"sly","awakening":"triumphant",
                 "son":"shocked","truth":"angry","betrayal":"furious","heir":"angry"},
        "anubis": {"egypt":"stern","war":"fierce"},
        "zeus": {"olympus":"commanding","war":"furious"},
    }
    return emotions.get(role,{}).get(kind,"neutral")


def anubis_mood(kind):
    return scene_emotion("anubis",kind)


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

    # Sparse texture and atmospheric depth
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
        d.polygon([(0,620),(300,430),(520,600),(760,380),(980,580),(1220,350),(1450,540),(1920,360),(1920,1080),(0,1080)], fill=(46,55,94,255))
        for px in range(650,1270,120):
            d.rectangle((px,380,px+45,610), fill=(206,201,185,255))
        # distant palace silhouette and lightning
        d.rectangle((620,380,1300,620),fill=(114,117,143),outline=(241,217,160),width=8)
        for px in range(650,1280,105):
            d.polygon([(px,380),(px+24,330),(px+48,380)],fill=(216,201,169))
        if math.sin(t*7)>0.88:
            bolt=[(1110,40),(1040,245),(1100,230),(990,435),(1154,196),(1090,210)]
            d.polygon(bolt,fill=(227,238,255))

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
        for k in range(6):
            sx=(240+k*285+int(t*125*(1 if k%2 else -1)))%W
            sy=250+(k%3)*115
            d.line((sx,sy,sx+120,sy-70),fill=(255,185,74,210),width=8)

    # foreground characters
    if kind in ("gate","loki","deal","egypt","tree","war","warning","confront","betrayal","son","truth","heir"):
        loki_x=1450
        if kind=="loki":
            loki_x=int(1640-190*min(t/5,1))
        if kind=="egypt":
            loki_x=1000
        loki(d,loki_x,800,0.72,t,scene_emotion("loki",kind),speaker_active("loki",t,line2,line3))
    if kind in ("athena","olympus","warning","war"):
        athena_x=1440 if kind!="war" else 1210
        athena(d,athena_x,810,0.68,t,scene_emotion("athena",kind),speaker_active("athena",t,line2,line3))
    if kind in ("olympus","war"):
        zeus(d,880,690,0.68,t,scene_emotion("zeus",kind),speaker_active("zeus",t,line2,line3))
    if kind in ("egypt","war"):
        anubis_x=int(1600-130*min(t/3,1)) if kind=="egypt" else 500
        anubis(d,anubis_x,790,0.66,t,scene_emotion("anubis",kind),speaker_active("anubis",t,line2,line3))
    if kind in ("awakening","son","truth","betrayal","heir","ending"):
        god_t=t if kind=="awakening" else 15+t
        primordial(d,960,510,0.65,god_t,speaker_active("primordial",t,line2,line3))
    if kind in ("temple","medallion","eye","loki","deal","gate","mark","confront","betrayal","heir","ending","son","truth","athena","warning","olympus","egypt","tree","war","awakening"):
        alex_x=470+min(90,t*10) if kind=="temple" else 470
        alex(d,alex_x,820,0.75,gold=("mark" in kind or "heir" in kind or "ending" in kind or "son" in kind or "truth" in kind),
             t=t,emotion=scene_emotion("alex",kind),talking=speaker_active("alex",t,line2,line3),walking=kind=="temple" and t<8)

    # title and current line
    d.rectangle((80,70,1840,190), fill=(8,12,22,205), outline=(255,201,84,255), width=3)
    d.text((120,96), title, font=font(52,True), fill=(255,235,180), stroke_width=2, stroke_fill=(15,18,28))

    caption(d, line2)
    caption(d, line3, 960)

    act_no=i+1
    d.text((80,1002), f"{act_no:02d} / 20", font=font(30,True), fill=(255,255,255), stroke_width=1, stroke_fill=(12,12,18))

    # Restrained title-safe frame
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
