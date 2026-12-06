"""A continuous workshop, cut to close-ups when the object changes state."""
from functools import lru_cache
from math import sin, pi
from PIL import Image, ImageDraw
from series_intro import person, ease, INK, DAY, GOLD, JADE, NIGHT

def stage(t,i,msg,cues,font):
    im=Image.new("RGB",(1280,720),DAY); d=ImageDraw.Draw(im)
    def text(x,y,s,n=29,c=INK,anchor="mm"):
        stamp=lettering(s,n,c,font)
        im.paste(stamp,(round(x-stamp.width/2) if anchor=="mm" else round(x),round(y-stamp.height/2)),stamp)
    def rr(b,fill=DAY,r=12,w=3):
        d.rounded_rectangle(b,r,fill=fill,outline=INK,width=w)
    def line(*pts,c=INK,w=4):
        d.line(pts,fill=c,width=w,joint="curve")
    def phase(cue,secs):
        return ease((t-cues[cue-1][1])/secs)
    def prop(x,y,label,fill=GOLD):
        width=max(86,20+font(25).getlength(label))
        rr((x-width/2,y-26,x+width/2,y+18),fill,8)
        text(x,y-4,label,25)
    def handoff(label,start,reverse=False,fill=GOLD,secs=1.6):
        p=phase(start,secs)
        # Both endpoints follow the hands, including breathing and the recovery pose.
        u=1-p if reverse else p
        x=L[0]*(1-u)+R[0]*u; y=L[1]*(1-u)+R[1]*u-73*sin(pi*u)
        prop(x,y-22,label,fill)
    def book(x,y,rows,progress=1):
        rr((x-178,y-96,x+178,y+98),"#d3e3da",8)
        rr((x-171,y-104,x+169,y+90),"#fffdf3",8)
        line((x-131,y-98),(x-131,y+83),c="#a4c0b7",w=2)
        for n in range(4):
            yy=y-81+n*47;line((x-186,yy),(x-152,yy),w=4)
        text(x+13,y-76,"本次运行 · 记录本",21)
        for n,s in enumerate(rows):
            yy=y-27+n*40
            text(x-112,yy,s[:max(0,round(len(s)*progress))] if n==len(rows)-1 else s,23,anchor="left")
    def deskfile(x,y,p):
        rr((x-150,y-108,x+150,y+108),"#fffdf3",6)
        text(x,y-70,"count.txt",32)
        line((x-115,y-39),(x+115,y-39),c="#aec5bf",w=2)
        # Pen traces the same strokes that remain as ink on the paper.
        strokes=[[(0,0),(-22,36),(12,36)],[(4,13),(4,64)],[(32,13),(40,3),(53,2),(62,10),(61,20),(34,62),(65,62)]]
        tip=(x-29,y-15)
        for n,path in enumerate(strokes):
            f=min(1,max(0,p*3-n))*(len(path)-1)
            if f<=0:break
            k=min(len(path)-2,int(f));v=f-k
            end=tuple(a+(b-a)*v for a,b in zip(path[k],path[k+1]))
            points=[(x-29+a,y-15+b) for a,b in path[:k+1]+[end]]
            line(*points,w=6);tip=points[-1]
        px,py=tip; lift=15*ease((p-.96)/.04)
        px+=lift;py-=lift
        line((px,py),(px+53,py-70),c=INK,w=12)
        line((px+7,py-9),(px+52,py-68),c=GOLD,w=7)
    # Keep a fixed stage axis: the model is on the left; Python is on the right.
    beats=[(2,"开场","同一个模型，两种做法"),(6,"现场","给命令，还是把事做完？"),(15,"拆解","想一步，做一步"),(22,"工具","模型读的是说明书"),(30,"第一轮","先数一数"),(37,"第二轮","把结果写进去"),(45,"第三轮","这次不用再调工具"),(52,"消息历史","为什么能接着做？"),(61,"边界","次数上限不是一把锁"),(68,"回看","决定，行动，观察")]
    start,ch,title=next(b for b in reversed(beats) if b[0]<=i)
    text(162,54,"从零开始理解 Agent",21)
    text(1114,54,"01   /   "+ch,22)
    line((64,86),(1216,86),w=2)
    text(640,150,title,48)
    d.ellipse((85,527,1195,549),fill="#d4dfd8")
    # Performers move aside in close-ups so the viewer can follow the prop.
    close= 1 if start in (22,45,52,61) else phase(33,.7) if start==30 else phase(39,.7) if start==37 else 0
    lx=384-133*close;rx=896+133*close
    transfers={4,5,10,11,12,18,19,27,32,37,39,41,45,69,70,72}
    latest=max((c for c in transfers if start<=c<=i),default=None)
    age=t-cues[latest-1][1] if latest else 10
    gesture=ease(age/.38)*(1-ease((age-1.9)/.65))
    L=person(d,lx,532,1.55,0,t,.15+.8*gesture)
    R=person(d,rx,532,1.55,1,t,.12+.84*gesture)
    text(lx,567,"模型 · 决定",23)
    text(rx,567,"Python · 执行",23)
    if start==2:
        if i<4:
            p=phase(2,.7);x=lx+55+96*p
            prop(x,269+25*(1-p),"我可以告诉你方法")
        else:handoff("工具请求" if i==4 else "执行结果",i,i==5,JADE if i==5 else GOLD)
    elif start==6:
        if i<=7:
            for j,label in enumerate(("a.py","b.py","…")):
                p=phase(6+j//2,.9);prop(550+90*j,345-32*p+16*j,label,"#fffdf3")
        elif i<10:prop(L[0]+70,L[1]-53,"你可以运行这条命令")
        elif i==10:handoff("统计 .py",10)
        elif i==11:handoff("写文件",11)
        else:handoff("已写入",12,True,JADE)
    elif start==15:
        if i<=17:
            x=lx if i==16 else rx if i==17 else 640
            prop(x,238-10*sin(pi*phase(i,1)),"选动作" if i==16 else "执行动作" if i==17 else "谁负责什么？")
        elif i==18:handoff("请求",18)
        else:handoff("结果",19,True,JADE)
    elif start==22:
        if i<27:
            p=phase(23,1.1);book(640,379,["名称：执行命令","用途：运行命令","参数：命令文本"][:1 if i<=23 else 3],p if i==23 else 1)
            if i>=25:prop(640,517,"运行   /   读取   /   写入",JADE)
        elif i==27:handoff("名称 + 参数",27)
        else:prop(R[0]-62,R[1]-38,"执行中" if i==28 else "执行完成",JADE)
    elif start==30:
        if i<=32:handoff("统计 .py",32)
        elif i<=35:
            rr((479,265,801,493),NIGHT)
            text(640,306,"项目 / *.py",25,DAY)
            p=phase(34,1.0)
            text(640,388,str(round(42*p)) if i>=34 else "…",72,GOLD)
            text(640,463,"示例计数，不是实测",21,DAY)
        else:book(640,384,["调用：统计 .py","返回：42"],phase(36,1.2))
    elif start==37:
        if i<=38:handoff("上轮结果：42",37,True,JADE)
        elif i<=40:
            deskfile(640,375,phase(40,1.4))
            if i==39:handoff("写入请求",39)
        elif i<=42:
            deskfile(640,375,1);handoff("已写入",41,True,JADE)
        else:book(640,380,["统计 → 42","写入 → 成功"],phase(43,1))
    elif start==45:
        if i==45:handoff("写入成功",45,True,JADE)
        elif i<48:prop(lx+75,246,"答复：已写入 count.txt",JADE)
        else:
            rr((474,280,806,467),"#fffdf3");text(640,320,"循环出口",30)
            gate=ease((t-cues[47][1])/1.1)
            line((545,425),(545+140*(1-gate),425-90*gate),w=9)
            text(682,396,"停止 ≠ 验证",26)
    elif start==52:
        x=640-112*phase(56,1.7)
        rows=["目标：统计并保存","调用：写文件","返回：成功"][:1 if i<55 else 3]
        if i>=59:
            top=375-100*(1-phase(59,1.1))
            rr((x-172,top,x+172,474),JADE);text(x,(top+474)/2,"本次运行结束",26)
        else:book(x,375,rows,phase(55,1.2) if i==55 else 1)
    elif start==61:
        rr((470,276,810,478),"#fffdf3")
        text(640,317,"操作许可",28)
        p=phase(65,1.4);xx=580+120*p
        rr((538,358,742,414),JADE if i>=65 else "#dddcd3",27)
        d.ellipse((xx-23,363,xx+23,409),fill=INK)
        text(640,450,"先检查，再执行" if i>=65 else "迭代上限不能授权",23)
    else:
        # In the final replay, follow one physical ticket around the whole loop.
        if i<72:handoff("下一步？" if i<70 else "工具调用",69 if i<70 else 70)
        else:handoff("观察结果",72,True,JADE)
    # Follow the pen into an insert shot, then ease back out for the receipt.
    zoom=phase(40,.55)*(1-phase(41,.6)) if start==37 else 0
    if zoom>0:
        w=1280/(1+.57*zoom);h=394/(1+.57*zoom)
        cy=402-21*zoom
        shot=im.crop((round(640-w/2),round(cy-h/2),round(640+w/2),round(cy+h/2)))
        im.paste(shot.resize((1280,394),Image.Resampling.BILINEAR),(0,205))
    text(640,627,msg,25)
    line((140,680),(1140,680),c="#d1d9d0",w=3)
    line((140,680),(140+1000*min(1,t/207.44),680),c="#548e7f",w=3)
    return im

@lru_cache(maxsize=800)
def lettering(s,n,c,font):
    f=font(n);w=max(1,int(f.getlength(s))+10)
    tile=Image.new("RGBA",(w,n*2))
    ImageDraw.Draw(tile).text((w/2,n),s,font=f,fill=c,anchor="mm")
    return tile
