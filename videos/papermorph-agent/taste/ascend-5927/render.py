"""Render original cue-driven illustrations; retain the first episode's voice track."""
from pathlib import Path
from functools import lru_cache
import bisect, os, re, subprocess
from PIL import ImageFont
from series_intro import title_frame
from stage import stage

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
def render():
    duration=float(subprocess.check_output(["ffprobe","-v","quiet","-show_entries","format=duration","-of","csv=p=0",str(OLD)]))
    starts=[a for _,a,_,_ in cues]
    temporary=OUT.with_suffix(".tmp.mp4")
    cmd=["ffmpeg","-v","error","-y","-f","rawvideo","-pixel_format","rgb24","-video_size","1280x720","-framerate","25","-i","pipe:0","-i",str(OLD),"-map","0:v","-map","1:a:0","-c:v","libx264","-crf","19","-preset","veryfast","-pix_fmt","yuv420p","-c:a","copy","-movflags","+faststart",str(temporary)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for frame in range(round(duration*25)):
            t=frame/25
            i,a,b,msg=cues[max(0,bisect.bisect_right(starts,t)-1)]
            caption=msg if a<=t<b else ""
            im=(title_frame(t,"01","模型怎样迈出第一步？",caption,font) if i==1
                else stage(t,i,caption,cues,font))
            proc.stdin.write(im.tobytes())
        proc.stdin.close()
        if proc.wait(): raise RuntimeError("ffmpeg render failed")
    temporary.replace(OUT)

if __name__=="__main__": render()
