import json,subprocess,re,sys,os
D='/tmp/claude-0/s/537198835202/scratchpad/vid'
sys.path.insert(0,D); from timing3 import S,plan,T,LEAD
def md(t): return re.sub(r'\*(.+?)\*',r'<span class="r">\1</span>',t).replace('\n','<br>')
def hook(t,sub=None): return f'<div class="hook">{md(t)}'+(f'<small>{md(sub)}</small>' if sub else '')+'</div>'
def capt(t): return f'<div class="capt"><span class="b">{md(t)}</span></div>'
def cap(t): return f'<div class="cap"><span class="b">{md(t)}</span></div>'
def dur(f): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
V={}
V['01_door_stuck']=[
 ([('flood_dive',3.7)],hook('הרכב נתקע\n*והדלת לא נפתחת.*','מה עושים עכשיו?')),
 ([('ai_flood',1.7,5.2)],cap('המים עולים *מבחוץ*')),
 ([('door_stuck',1.0),('ai_door',0.7,0.9)],cap('מושכים בידית… *כלום.*')),
 ([('push_door',1.0),('hands_window2',0.55),('ai_door',0.4,3.4)],cap('החלון לא זז.')),
 ([('shatter_red',2.0,0.6),('shatter_city',1.5)],cap('LEVERAL Escape\n*שובר את חלון הצד*')),
 ([('belt_pink',0.27),('belt_cut',0.33),('cutter_white',0.7)],cap('*חותך* את החגורה')),
 ([('climb_out',0.7),('ai_prod',0.65,5.0)],cap('כדי שתוכל *לצאת החוצה*'))]
V['02_headrest_myth']=[
 ([('headrest',3.0,0.3)],hook('"תשברו את החלון\n*עם משענת הראש"*','שמעתם את הטיפ הזה?')),
 ([('headrest2',2.8,0.4)],cap('בפועל זה *הרבה יותר קשה*\nממה שנראה')),
 ([('ai_g3',2.6,0.3),('ai_door',1.4,6.4),('push_door',1.3)],cap('ובמקרה של *תאונה?*\nבלחץ. בחושך.')),
 ([('how_works',3.6,1.0)],capt('קפיץ – כל הכוח *בנקודה אחת*')),
 ([('shatter_v05',1.5,0.6)],cap('*והחלון מתנפץ*')),
 ([('ai_prod',1.7,0.4)],cap('ראש ניפוץ *מטונגסטן*')),
 ([('cutter_white',1.1),('belt_cut',0.33),('belt_pink',0.27)],cap('+ *חותך חגורות* נסתר')),
 ([('pillar_mount',1.5),('ai_drive',1.8,7.6)],cap('קטן. ליד הנהג.\n*תמיד מוכן.*'))]
V['03_parents']=[
 ([('ai_g1',2.8,0.3),('flood_person',1.15),('door_stuck',1.4)],hook('*הורים* – במקרה של תאונה,\nתצליחו להוציא\nאת *הילדים?*')),
 ([('ai_drive',2.5,7.4),('ai_g3',2.0,4.0)],cap('נסיעה רגילה בחורף.\n*כביש רטוב וחלק.*')),
 ([('ai_door',1.3,1.0),('ai_door',1.3,7.5)],cap('ופתאום – הדלת\n*לא נפתחת*')),
 ([('climb_out',0.7),('ai_flood',1.8,2.9)],cap('ברגע כזה\n*כל שנייה חשובה*')),
 ([('belt_yellow',0.5),('belt_cut',0.33),('belt_green',0.73),('cutter_white',0.3)],cap('*חותך* את החגורה')),
 ([('shatter_redcar',1.55)],cap('*שובר* את חלון הצד')),
 ([('pillar_mount',1.5),('ai_morning',2.0,0.5)],cap('צמוד ליד הנהג –\n*לא צריך לחפש*')),
 ([('ai_g1',1.0,6.0),('ai_morning',1.3,5.1)],cap('כדי שכולם\n*יגיעו הביתה.*'))]
V['04_gift']=[
 ([('red_white',1.1),('red_tip',1.95,0.06),('ai_prod',1.1,0.3)],hook('המתנה שכל נהג חדש\n*צריך*','(ואף אחד לא חושב לקנות)')),
 ([('ai_drive',2.4,0.2),('ai_drive',1.5,2.6)],cap('לנהג החדש *במשפחה*')),
 ([('cutter_open',1.5,0.3),('ai_g2',2.0,4.0)],cap('כלי חילוץ קטן\n*שנכנס לכל רכב*')),
 ([('shatter_grey',1.8,0.8),('belt_cut',0.33),('belt_pink',0.27),('cutter_white',1.1)],cap('במקרה של תאונה:\n*שובר חלון · חותך חגורה*')),
 ([('mount_red',1.6),('pillar_mount',1.56)],cap('נצמד ליד הנהג –\n*שם ברגע שצריך*')),
 ([('ai_morning',1.8,0.6),('ai_morning',1.8,5.0)],cap('מתנה *למי שאכפת לך ממנו*'))]
V['05_young_fast']=[
 ([('ai_drive',1.8,5.2),('red_rotate',0.8),('red_tip_v10',0.4)],hook('יש לך הכל ברכב.\n*חוץ מדבר אחד.*')),
 ([('ai_g3',2.0,0.3),('ai_drive',1.8,7.6),('ai_flood',1.6,2.9)],cap('בחורף, בגשם –\nהכביש *חלק ומסוכן*')),
 ([('shatter_black',1.2,1.0),('shatter_in',1.0,0.3),('shatter_v10b',1.1)],cap('במקרה של תאונה:\n*שובר* חלון צד')),
 ([('belt_green',0.6),('belt_blue',0.76,0.2)],cap('*חותך* את החגורה')),
 ([('wheel_mount',1.0),('ai_prod',1.8,5.4)],cap('נצמד לרכב. *אתה מוכן.*'))]
V['06_three_things']=[
 ([('red_white',1.1),('ai_g2',1.6,5.5),('ai_prod',1.5,0.3),('red_tip',1.2,0.5)],hook('*3 דברים*\nשהכלי הקטן הזה עושה','במקרה של תאונה')),
 ([('shatter_van',1.15),('crack_side',0.8),('shatter_in2',0.5)],cap('*1.* שובר את חלון הצד')),
 ([('belt_denim',0.63),('belt_blue',1.03),('belt_cut',0.33),('cutter_white',0.45)],cap('*2.* חותך חגורה תקועה')),
 ([('pillar_mount',1.56),('ai_g1',1.5,5.8),('ai_morning',1.6,0.6)],cap('*3.* נצמד ליד הנהג –\nבהישג יד ברגע האמת')),
 ([('how_works',4.45,0.8)],capt('*כל הכוח* בנקודה אחת')),
 ([('ai_drive',2.2,2.7)],cap('בכל נסיעה. *בכל רכב.*'))]
V['07_veteran']=[
 ([('ai_g3',1.6,0.3),('red_white',1.1)],hook('נוהגים כבר *שנים?*','שאלה אחת:')),
 ([('ai_door',1.8,1.0),('ai_door',2.0,7.0),('ai_flood',2.0,5.3)],cap('במקרה של תאונה –\nיש לכם *עם מה לצאת?*')),
 ([('ai_drive',2.0,0.4),('ai_g2',1.85,5.0)],cap('כלי חילוץ קטן\n*שנשאר ברכב*')),
 ([('glass_test',0.37),('shatter_black',1.6,0.8),('belt_cut',0.33),('belt_pink',0.27),('broken_win',0.96)],cap('שובר חלון. חותך חגורה.\n*יוצאים.*')),
 ([('mount_dash',1.0),('ai_prod',1.7,5.6)],cap('ותמיד *על הדשבורד*'))]
V['08_offer']=[
 ([('ai_g3',2.5,0.3),('ai_drive',2.2,7.6)],hook('*החורף* כבר כאן.\nהכביש חלק\n*ומסוכן.*')),
 ([('ai_door',1.6,1.0),('ai_flood',1.8,5.3),('ai_door',1.7,3.4)],cap('במקרה של תאונה –\nהדלת *יכולה להיתקע*')),
 ([('shatter_red',1.8,1.0),('shatter_in',1.0,0.3)],cap('*שובר* את חלון הצד\nבלחיצה אחת')),
 ([('belt_cut',0.33),('belt_pink',0.27),('belt_green',0.73),('cutter_white',1.1),('belt_blue',0.7,0.2)],cap('*חותך* את חגורת הבטיחות')),
 ([('mount_marble',1.5,1.0),('dash_v10',0.95),('pillar_mount',1.2)],cap('קטן. ליד הנהג.\n*תמיד בהישג יד.*')),
 ([('ai_g2',2.4,0.2),('ai_g3',1.6,6.0)],cap('בחורף – *להיות מוכנים*\nרגע לפני שנתקעים'))]
V['09_glass_test']=[
 ([('ai_prod',1.2,0.3),('glass_test',0.37),('plate_test',1.37)],hook('מה קורה כשהוא\n*פוגש זכוכית?*')),
 ([('ai_door',1.5,3.4),('ai_flood',1.3,5.3)],cap('כשהחלון החשמלי\n*לא נפתח* –')),
 ([('how_works',3.2,1.2)],capt('לחיצה ← *הקפיץ משחרר מכה*')),
 ([('shatter_bus',1.6),('shatter_v10',0.76)],cap('ראש ניפוץ *מטונגסטן*')),
 ([('red_tip_v10',0.4),('shatter_in',1.34)],cap('זכוכית מחוסמת? *נשברת.*')),
 ([('red_hands_v09',1.2)],cap('וגם *חותך חגורות*')),
 ([('ai_g2',1.0,7.0),('ai_drive',1.4,8.0),('ai_prod',1.2,6.0)],cap('קטן. *תמיד ברכב.*'))]
V['12_why_every_car']=[
 ([('ai_flood',1.6,0.4),('ai_flood',1.8,2.9)],hook('למה *כל רכב*\nצריך את הכלי הזה?','3 סיבות:')),
 ([('ai_g3',2.0,0.3),('ai_drive',1.0,7.6),('ai_door',1.5,1.0)],cap('בחורף, בגשם, *בתאונה* –\nהדלת יכולה להיתקע')),
 ([('ai_flood',1.3,5.3),('ai_door',1.2,7.6)],cap('והחלון החשמלי\n*לא תמיד נפתח*')),
 ([('shatter_red',1.6,1.6),('shatter_in',1.0,0.3)],cap('*סיבה 1:*\nשובר את חלון הצד')),
 ([('how_works',2.8,1.4)],capt('לחיצה אחת. *הקפיץ שובר.*')),
 ([('belt_pink',0.27),('belt_cut',0.33),('cutter_white',1.0),('belt_blue',0.97,0.06)],cap('*סיבה 2:*\nחותך חגורה תקועה')),
 ([('ai_prod',1.6,5.2),('ai_morning',1.0,0.6)],cap('*סיבה 3:*\nתמיד ליד היד')),
 ([('ai_drive',0.8,0.3),('ai_morning',0.95,5.2)],cap('כדי שכולם\n*יגיעו הביתה.*'))]

SD={}
def sdur(s):
    if s not in SD: SD[s]=dur(f'{D}/seg/{s}.mp4')
    return SD[s]
E=f'{D}/end3'
def make_end(d,out):
    pw,ph=585,980; cx,cy=540,700
    S_=f"if(lt(t,0.6),0.86+0.14*(1-pow(1-t/0.6,3)),1+0.05*(t-0.6)/{d})"
    Y="if(lt(t,0.6),60*pow(1-t/0.6,2),0)"
    P="if(gt(t,1.0),1+0.045*sin(2*PI*(t-1.0)/1.1),1)"
    fl=(f"[0:v]fps=30,format=yuv420p[bg];"
        f"[1:v]fps=30,format=rgba,scale=w='trunc({pw}*({S_})/2)*2':h=-2:eval=frame,fade=t=in:st=0:d=0.4:alpha=1[p];"
        f"[2:v]fps=30,format=rgba,fade=t=in:st=0.35:d=0.4:alpha=1[t];"
        f"[3:v]fps=30,format=rgba,scale=w='trunc(650*({P})/2)*2':h=-2:eval=frame,fade=t=in:st=0.65:d=0.3:alpha=1[c];"
        f"[4:v]fps=30,format=rgba,fade=t=in:st=0.85:d=0.4:alpha=1[u];"
        f"[bg][p]overlay=x='{cx}-w/2':y='{cy}-h/2+{Y}'[a];[a][t]overlay=0:0[b];[b][c]overlay=x='540-w/2':y='1445-h/2'[e];[e][u]overlay=0:0,format=yuv420p[v]")
    args=[]
    for f in ['bg','prod','txt','cta','url']: args+=['-loop','1','-t',f'{d:.3f}','-i',f'{E}/{f}.png']
    subprocess.run(['ffmpeg','-v','error','-y',*args,'-filter_complex',fl,'-map','[v]','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p','-r','30',out],check=True)

def build(n):
    beats,endd,bodyd=plan(n); B=V[n]; assert len(B)==len(beats),(n,len(B),len(beats))
    items=[{'file':f'{D}/ov3/{n}_{i}.png','html':h} for i,(cl,h) in enumerate(B)]
    json.dump(items,open(f'{D}/ov3/items.json','w'),ensure_ascii=False)
    if not os.environ.get('REMUX'): subprocess.run(['node',f'{D}/render_ov.js',f'{D}/ov3/items.json'],check=True)
    args=[];fl='';k=0;t=0;ov=[];notes=[]
    for i,((cl,h),tgt) in enumerate(zip(B,beats)):
        N=sum(c[1] for c in cl); t0=t
        for j,c in enumerate(cl):
            sid,nd=c[0],c[1]; off=c[2] if len(c)>2 else 0
            d=nd*tgt/N; avail=sdur(sid)-off-0.04
            src=min(d,avail); slow=min(d/src,1.6) if d>src else 1.0
            frz=max(0,d-src*slow)
            if slow>1.05 or frz>0.05: notes.append(f'b{i}:{sid} slow{slow:.2f} frz{frz:.2f}')
            args+=['-ss',f'{off:.3f}','-t',f'{src+0.1:.3f}','-i',f'{D}/seg/{sid}.mp4']
            fl+=(f'[{k}:v]trim=duration={src:.3f},setpts={slow:.3f}*(PTS-STARTPTS),fps=30,scale=1080:1920,setsar=1,format=yuv420p'
                 +(f',tpad=stop_mode=clone:stop_duration={frz+0.05:.3f}' if frz>0 else '')+f',trim=duration={d:.3f},setpts=PTS-STARTPTS[c{k}];')
            k+=1; t+=d
        ov.append((t0,t,i))
    fl+=''.join(f'[c{i}]' for i in range(k))+f'concat=n={k}:v=1:a=0[base];'
    cur='base'
    for a,b,i in ov:
        args+=['-i',f'{D}/ov3/{n}_{i}.png']
        fl+=f"[{cur}][{k}:v]overlay=0:0:enable='between(t,{a:.3f},{b-0.001:.3f})'[o{i}];"; cur=f'o{i}'; k+=1
    fl+=f'[{cur}]format=yuv420p[vout]'
    body=f'{D}/out5/{n}_body.mp4'
    if not os.environ.get('REMUX'): subprocess.run(['ffmpeg','-v','error','-y',*args,'-filter_complex',fl,'-map','[vout]','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p','-r','30','-t',f'{t:.3f}',body],check=True)
    XF=0.3; endd2=endd+XF
    endf=f'{D}/out5/{n}_end.mp4'
    if not os.environ.get('REMUX'): make_end(endd2,endf)
    total=t+endd
    # audio: continuous take
    s0=S[n][0]; mp3=f'{D}/vo3/{n[:2]}.mp3'
    a0=max(0,s0-0.06); lead=LEAD-(s0-a0)/T
    af=(f'[2:a]atrim=start={a0:.3f},asetpts=PTS-STARTPTS,aresample=48000,atempo={T},afade=t=in:d=0.03,adelay={int(lead*1000)}|{int(lead*1000)},'
        'highpass=f=80,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=4000:t=q:w=1:g=1.5,acompressor=threshold=-20dB:ratio=3:attack=5:release=120,'
        f'loudnorm=I=-14:TP=-1.5:LRA=7,aresample=48000,asetpts=N/SR/TB,apad=whole_dur={total:.3f},atrim=duration={total:.3f},afade=t=out:st={total-0.4:.3f}:d=0.4[a]')
    out=f'{D}/out5/{n}.mp4'
    subprocess.run(['ffmpeg','-v','error','-y','-i',body,'-i',endf,'-i',mp3,'-filter_complex',
        f'[0:v][1:v]xfade=transition=fade:duration={XF}:offset={t-XF:.3f},format=yuv420p[v];'+af,
        '-map','[v]','-map','[a]','-c:v','libx264','-crf','17','-preset','slow','-profile:v','high','-pix_fmt','yuv420p','-r','30',
        '-c:a','aac','-b:a','192k','-ar','48000','-t',f'{total:.3f}','-movflags','+faststart',out],check=True)
    print(n,'total',round(dur(out),2),'end',round(endd,2),notes,flush=True)
os.makedirs(f'{D}/ov3',exist_ok=True); os.makedirs(f'{D}/out5',exist_ok=True)
for n in (sys.argv[1:] or list(V)): build(n)
