#!/usr/bin/env python3
import os, subprocess, textwrap, json, sys
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.expanduser("~/workspace/small-school-big-english/ajuda-videos")
WORK = os.path.join(BASE, "work")
os.makedirs(WORK, exist_ok=True)
W, H = 1280, 720
BG = (20,16,31); CARD=(36,29,87); PINK=(244,164,200); WHITE=(255,255,255); MUTED=(200,195,220); VIOLET=(139,92,246)
FB="/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"; FR="/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
def font(p,s): return ImageFont.truetype(p,s)

VIDEOS = [
 ("criar-aula","Como criar uma aula",[
   ("Entre como professor","Entre na sua conta de professor da Small School."),
   ("Abra a aba Aulas","No menu, toque em Aulas e depois em Nova aula."),
   ("Siga as etapas","A criação é guiada: tema e objetivo, conteúdo e slides, atividade, e por fim revisar."),
   ("Publique ou salve","No fim, publique a aula para a aluna ver. Se ainda não estiver pronta, salve como rascunho, sem publicar."),
 ]),
 ("entrar-reuniao","Entrar na reunião e presença",[
   ("Abra a aba Reunião","No menu, toque em Reunião para ver as aulas de hoje e as próximas."),
   ("Entre na reunião","Toque em Entrar na reunião na aula de hoje. Você cai direto na sala, sem outro login."),
   ("Câmera e microfone","O aluno entra com câmera e microfone desligados, e liga quando quiser falar."),
   ("Presença automática","A presença é marcada sozinha assim que você entra. Não precisa fazer nada."),
 ]),
 ("entregar-atividade","Entregar uma atividade",[
   ("Abra Atividades","No menu, toque em Atividades para ver o que tem para entregar."),
   ("Abra a atividade","Toque na atividade e leia as instruções e o prazo."),
   ("Responda e envie","Escreva a resposta ou anexe um arquivo, e toque em enviar."),
   ("Aviso da correção","Quando o professor corrigir, chega um aviso no sininho, com a nota e o comentário."),
 ]),
 ("ver-boletim","Ver o boletim e as notas",[
   ("Abra o Boletim","No menu, toque em Boletim."),
   ("Notas e média","Ali você vê as notas das atividades e dos testes orais, e a média."),
   ("Presença","O boletim também mostra a presença nas aulas."),
   ("Relatório do mês","E tem o relatório do mês: aulas dadas, presença e notas, tudo junto."),
 ]),
 ("pronuncia","Treinar a pronúncia",[
   ("Abra Pronúncia","A aba Pronúncia é só para o aluno. Toque nela no menu."),
   ("Ouça o modelo","Primeiro ouça a frase modelo, com calma."),
   ("Fale a frase","Toque em liberar microfone e falar, e fale a frase completa."),
   ("Veja sua nota","Você vê a nota palavra por palavra, e pode tentar de novo quantas vezes quiser."),
 ]),
 ("trocar-conta","Trocar de conta e ajustes",[
   ("Toque no perfil","Para trocar de conta, toque no seu perfil, no topo da tela."),
   ("Troque sem senha","Toque em Trocar de conta e escolha a outra conta. Não precisa digitar a senha de novo."),
   ("Ajustes do perfil","Em Ajustes, você troca a foto e o tema de cores da escola."),
   ("Notificações e segurança","Também dá para ativar as notificações no celular e a verificação em duas etapas."),
 ]),
]

def slide(title, step_title, step_text, idx, total, path):
    img = Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img)
    # decorative circles
    for (x,y,r,c) in [(1150,60,90,(45,35,90)),(90,650,70,(45,35,90)),(1220,640,50,(60,40,100))]:
        d.ellipse([x-r,y-r,x+r,y+r],fill=c)
    # header
    d.text((70,48),"Small School, ",font=font(FB,34),fill=WHITE)
    w=d.textlength("Small School, ",font=font(FB,34))
    d.text((70+w,48),"Big English",font=font(FB,34),fill=PINK)
    d.text((70,100),"Ajuda da escola",font=font(FR,24),fill=MUTED)
    # card
    d.rounded_rectangle([70,170,1210,600],radius=36,fill=CARD)
    d.text((120,215),title,font=font(FB,52),fill=WHITE)
    # step badge
    d.ellipse([120,300,200,380],fill=VIOLET)
    n=str(idx); f=font(FB,44); tw=d.textlength(n,font=f)
    d.text((160-tw/2,318),n,font=f,fill=WHITE)
    d.text((230,308),step_title,font=font(FB,44),fill=PINK)
    lines=[]
    for para in textwrap.wrap(step_text,width=52): lines.append(para)
    y=395
    for ln in lines[:4]:
        d.text((120,y),ln,font=font(FR,36),fill=WHITE); y+=52
    # progress dots
    cx=640-(total*26)//2
    for i in range(total):
        col=PINK if i==idx-1 else (90,80,130)
        d.ellipse([cx+i*26,640,cx+i*26+14,654],fill=col)
    img.save(path)

def run(cmd, **kw):
    r=subprocess.run(cmd,capture_output=True,text=True,**kw)
    if r.returncode!=0:
        print("FAIL",cmd[:3],r.stderr[-800:]); sys.exit(1)
    return r

def dur(p):
    r=run(["ffprobe","-v","error","-show_entries","format=duration","-of","json",p])
    return float(json.loads(r.stdout)["format"]["duration"])

for slug,title,steps in VIDEOS:
    steps=[("Vamos lá", f"Oi! Eu sou a Jinx. Neste vídeo rápido, você aprende: {title.lower()}. É bem simples, olha só.")] + steps + [("Pronto!", "Pronto! Se travar em alguma tela, volta aqui na Ajuda e assiste de novo. Bons estudos!")]
    segs=[]
    for i,(st,txt) in enumerate(steps,1):
        png=os.path.join(WORK,f"{slug}-{i}.png"); slide(title,st,txt,i,len(steps),png)
        import hashlib; mp3=os.path.join(WORK,"tts-"+hashlib.md5(txt.encode()).hexdigest()[:12]+".mp3")
        if not os.path.exists(mp3):
            run(["/opt/hatch/bin/tts","speak","--voice","avocado_v2:vd3_vd2_r82_rep5k_0420_v068_28k_g5k",
                 "--language","pt_BR","--speed","110","--output",mp3,"--text-stdin"],input=txt)
        d=dur(mp3)+0.35
        seg=os.path.join(WORK,f"{slug}-{i}.mp4")
        run(["ffmpeg","-y","-loop","1","-i",png,"-i",mp3,"-t",f"{d:.2f}","-r","24",
             "-c:v","libx264","-crf","28","-preset","veryfast","-pix_fmt","yuv420p",
             "-c:a","aac","-b:a","96k","-af","apad","-shortest",seg])
        segs.append(seg)
    lst=os.path.join(WORK,f"{slug}.txt")
    open(lst,"w").write("\n".join(f"file '{s}'" for s in segs))
    out=os.path.join(BASE,f"{slug}.mp4")
    run(["ffmpeg","-y","-f","concat","-safe","0","-i",lst,"-c","copy",out])
    print(slug, round(dur(out),1),"s", os.path.getsize(out)//1024,"KB")
print("DONE")
