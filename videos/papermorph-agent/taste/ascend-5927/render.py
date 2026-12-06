"""Render original cue-driven illustrations; retain the first episode's voice track."""
from pathlib import Path
from functools import lru_cache
import os, re, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont
from series_intro import title_frame

HERE = Path(__file__).resolve().parent
EXP = HERE.parents[1] / "exports"
OLD = EXP / "agent-01-papermorph-1.15x.mp4"
OUT = EXP / "agent-01-illustrated.mp4"
INK, PAPER, BLUE, YELLOW = "#161d21", "#ecf3f6", "#b6dcf5", "#ffe69b"
FONT = os.environ.get("CJK_FONT", "/System/Library/Fonts/Hiragino Sans GB.ttc")
@lru_cache(None)
def font(size): return ImageFont.truetype(FONT, size)
def seconds(tc):
    h,m,s = tc.replace(",", ".").split(":")
    return int(h)*3600+int(m)*60+float(s)
cues = [(int(i), seconds(a), seconds(b), msg) for i,a,b,msg in re.findall(
    r"(\d+)\n([\d:,]+) --> ([\d:,]+)\n([^\n]+)", OLD.with_suffix(".srt").read_text())]
# Don't strand the last two characters of this sentence on a separate card.
cues[40] = (*cues[40][:3], "Python 写完文件，再把写入成功的结果")
cues[41] = (*cues[41][:3], "放回消息历史。")
scenes = [
 (1,"为什么同一个模型，接上工具就能动手？",[(1,"人","我有一个任务","数一数项目文件"),(2,"模型","聊天","我可以告诉你怎么做"),(4,"工具","接上工具","让程序真的去做")]),
 (6,"给建议，和做完事，有什么不同？",[(6,"文件","任务","统计 .py 文件"),(8,"模型","只聊天","给人一条命令"),(10,"工具","接工具","执行后写入文件")]),
 (15,"最小 Agent，只看三个角色",[(16,"模型","大脑","决定下一步"),(17,"工具","手脚","执行具体动作"),(18,"环","循环","把结果送回大脑")]),
 (22,"给模型一份工具说明书",[(22,"书","说明书","名称 · 用途 · 参数"),(25,"工具","工具箱","运行 / 读取 / 写入"),(27,"模型","调用请求","名字 + 参数 ≠ 执行")]),
 (30,"第一轮：项目里有多少个 Python 文件？",[(30,"模型","模型请求","先统计 .py 文件"),(32,"工具","Python 执行","运行统计命令"),(34,"数","工具返回","示例值 42 → 消息历史")]),
 (37,"第二轮：把刚才的结果写下来",[(37,"书","模型读记录","上轮结果：42"),(39,"文件","模型请求写入","count.txt ← 42"),(41,"勾","Python 写入","返回：写入成功")]),
 (45,"第三轮：什么时候停？",[(45,"勾","读到回执","文件已写入"),(46,"模型","普通回答","没有新的工具调用"),(47,"停","返回并停止","本轮没有工具调用")]),
 (52,"下一轮为什么接得上？",[(53,"书","工作记录","用户目标"),(55,"工具","追加两件事","调用请求 + 结果"),(56,"模型","再次读取","一起交给模型")]),
 (61,"能动手，不等于什么都能做",[(61,"工具","看权限","哪些文件允许改？"),(64,"停","看上限","限制次数，不限权限"),(65,"勾","做校验","核对参数和结果")]),
 (68,"决定 → 行动 → 观察 → 再决定",[(68,"模型","决定","模型选下一步"),(70,"工具","行动","程序执行工具"),(72,"环","观察","结果回到模型")])]
def draw(i,msg):
    s=max(k for k,v in enumerate(scenes) if v[0]<=max(1,i))
    start,title,parts=scenes[s]; dark=i<=3
    fg="white" if dark else INK; bg="#192123" if dark else PAPER
    im=Image.new("RGB",(1280,720),bg); d=ImageDraw.Draw(im)
    def txt(x,y,v,size,color=None): d.text((x,y),v,font=font(size),fill=color or fg,anchor="mm")
    def line(points,w=5): d.line(points,fill=fg,width=w,joint="curve")
    def rect(box,r=10,fill=None,w=4): d.rounded_rectangle(box,r,fill=fill,outline=fg,width=w)
    def oval(box,fill=None,w=4): d.ellipse(box,fill=fill,outline=fg,width=w)
    def arrow(x,y): line([(x-36,y),(x+30,y),(x+17,y-10)]);line([(x+30,y),(x+17,y+10)])
    def icon(x,y,k):
        if k=="人":
            oval((x-29,y-60,x+29,y-2));line([(x,y),(x,y+46),(x-23,y+68)]);line([(x,y+46),(x+22,y+68)]);line([(x-28,y+24),(x,y+10),(x+28,y+24)])
        elif k=="模型":
            rect((x-65,y-38,x+65,y+43),24);line([(x,y-39),(x,y-56)]);oval((x-6,y-66,x+6,y-54),fg)
            for dx in [-29,29]:oval((x+dx-6,y-9,x+dx+6,y+3),fg)
            line([(x-16,y+20),(x+16,y+20)])
        elif k=="工具":
            rect((x-70,y-41,x+70,y+47),9);line([(x-70,y-18),(x+70,y-18)],3);line([(x-42,y-2),(x-28,y+10),(x-42,y+22)]);line([(x-16,y+23),(x+10,y+23)])
        elif k=="文件":
            line([(x-42,y-58),(x+20,y-58),(x+46,y-31),(x+46,y+56),(x-42,y+56),(x-42,y-58)]);line([(x+20,y-58),(x+20,y-30),(x+46,y-30)]);txt(x,y+16,"42" if s==5 else ".py",32)
        elif k=="书":
            rect((x-54,y-54,x+54,y+54));line([(x-32,y-54),(x-32,y+54)],3)
            for dy in [-20,0,20]:line([(x-16,y+dy),(x+35,y+dy)],3)
        elif k=="环":
            d.arc((x-54,y-48,x+54,y+48),-40,280,fg,7);line([(x+1,y-60),(x+16,y-48),(x+1,y-37)])
        elif k=="停":
            rect((x-47,y-47,x+47,y+47),19);rect((x-18,y-18,x+18,y+18),3,fg)
        elif k=="勾":
            oval((x-50,y-50,x+50,y+50));line([(x-30,y),(x-8,y+21),(x+31,y-26)],8)
        else:txt(x,y,"42",88)
    txt(640,57,"从零开始理解 Agent   /   第一期",22)
    txt(640,136,title,46)
    active=max([j for j,p in enumerate(parts) if p[0]<=i] or [0])
    for j,(at,k,label,detail) in enumerate(parts):
        if j>active:continue
        x=240+400*j
        if j:arrow(x-200,320)
        if not dark and j==active: oval((x-97,225,x+97,419),BLUE if j!=2 else YELLOW,0)
        icon(x,321,k);txt(x,463,label,34);txt(x,516,detail,26)
    if s in (2,9) and active==2:
        line([(1040,552),(1040,577),(240,577),(240,550),(230,561)],3)
    if s==6 and i>=48:
        txt(640,569,"另一个保护条件：达到迭代上限也会退出。",23)
    txt(640,627,msg,25)
    names=["提问","拆解","跑一遍","回看"]
    group=0 if s<2 else 1 if s<4 else 2 if s<7 else 3
    for j,name in enumerate(names):
        x=54+j*293;rect((x,669,x+290,700),13,YELLOW if j==group else bg,2)
        txt(x+145,684,name,18,INK if j==group else fg)
    return im
def render():
    duration=float(subprocess.check_output(["ffprobe","-v","quiet","-show_entries","format=duration","-of","csv=p=0",str(OLD)]))
    with tempfile.TemporaryDirectory() as temp:
        td=Path(temp); states=[(0,1,"")]
        for i,a,b,msg in cues:
            states += [(a,i,msg),(b,i,"")]
        spans=list(zip(states,states[1:]+[(duration,74,"")]))
        manifest=[]
        for n,((a,i,msg),(b,_,__)) in enumerate(spans):
            frames=round(b*25)-round(a*25)
            if frames<=0: continue
            if i==1:
                for f in range(round(a*25),round(b*25)):
                    frame=td/f"intro-{f}.png"
                    title_frame(f/25,"01","模型怎样迈出第一步？",msg,font).save(frame)
                    manifest += [f"file '{frame}'","duration 0.04"]
                continue
            frame=td/f"{n}.png";draw(i,msg).save(frame)
            manifest += [f"file '{frame}'",f"duration {frames/25:.2f}"]
        listing=td/"frames.txt";listing.write_text("\n".join(manifest+[f"file '{frame}'"])+"\n")
        subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",str(listing),"-i",str(OLD),"-map","0:v","-map","1:a:0","-vf","fps=25","-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p","-c:a","copy","-t",str(duration),"-movflags","+faststart",str(OUT)],check=True)
if __name__=="__main__": render()
