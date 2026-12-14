import json, html, re, docx, sys
esc=lambda s: html.escape(s, quote=True)
d=docx.Document(sys.argv[1]); ps=[p.text.strip() for p in d.paragraphs if p.text.strip()]
how=[p.text.strip() for p in d.tables[0].rows[0].cells[0].paragraphs if p.text.strip()][1:]
parts=[];note=''
for t in ps:
    if re.match(r'\d부 ·',t): parts.append((t,[]))
    m=re.match(r'제(\d+)과\s{2,}(.+?)\s{2,}(.+)',t)
    if m and parts: parts[-1][1].append((int(m.group(1)),m.group(2),m.group(3)))
    if t.startswith('※'): note=t
r=open('render2.py').read()
exec(r[:r.index("nav=''")].split("data=json.load")[0])  # esc, SER, BASE
rr=open('render.py').read()
css=rr[rr.index('<style>')+7:rr.index('</style>')].replace('{{','{').replace('}}','}')
c2=r[r.index("css+='''")+8:r.index("'''\nnav=")]
svg=rr[rr.index('<svg'):rr.index('</svg>')+6]
items=''
for part,ls in parts:
    pn,pt=[x.strip() for x in part.split('·')]
    items+=f'<h2>{esc(pt)} <span>{esc(pn)} · 제{ls[0][0]}–{ls[-1][0]}과</span></h2><ol class="ls">'
    for n,t,sub in ls:
        items+=f'<li><a href="lesson{n:02d}.html" data-n="{n}"><span class="ln">{n}</span><span class="lt"><b>{esc(t)}</b><small>{esc(sub)}</small></span></a></li>'
    items+='</ol>'
howh=''.join(f'<li>{esc(h.lstrip("•").strip())}</li>' for h in how)
page=f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>초신자 성경공부</title>
<meta name="claude:search" content="15과로 된 초신자 성경공부 온라인 교재 「하나님 알고 교회 이해하기」의 목차입니다. 세 부분으로 나뉜 과 목록에서 한 과를 눌러 빈칸을 채우며 공부하고, 읽은 과에는 표시가 붙습니다. 짙은 초록 표지의 워크북형 교재입니다.">
<meta property="og:image" content="{BASE}/s2/og.jpg"><meta property="og:url" content="{BASE}/s2/index.html"><meta property="og:type" content="website">
<meta property="og:title" content="초신자 성경공부 15과">
<meta property="og:description" content="하나님 알고 교회 이해하기 · 교사와 학생이 같은 자료를 펴 놓고 함께 공부하는 15과 과정">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Gowun+Batang:wght@400;700&family=Noto+Sans+KR:wght@400;500;700;800&display=swap" rel="stylesheet">
<style>{css}{c2}
.ls{{list-style:none;padding:0;margin:0 0 8px}}
.ls a{{display:flex;gap:14px;align-items:flex-start;padding:14px 4px;border-bottom:1px solid var(--line);color:var(--ink);text-decoration:none;min-height:44px}}
.ln{{flex:none;width:36px;height:36px;border-radius:50%;background:var(--deep);color:#fff;font:800 15px/36px "Noto Sans KR";text-align:center}}
.ls a.seen .ln{{background:var(--acc)}}
.lt b{{display:block;font:700 19px/1.4 "Gowun Batang",serif}}
.lt small{{display:block;color:var(--soft);font-size:14px;line-height:1.55;margin-top:2px}}
.ls a.seen .lt b::after{{content:" · 읽음";font:500 13px "Noto Sans KR";color:var(--acc)}}
.how{{padding-left:1.2em;margin:0}}.how li{{margin-bottom:6px}}
</style></head><body>
<header class="band"><div class="wrap">
<a class="home" href="../index.html">← 교재 선택</a>
<p class="kick">교사와 학생이 같은 자료를 펴 놓고 함께 공부하는 15과 과정</p>
<h1>초신자 성경공부</h1>
<p class="lead">하나님 알고 교회 이해하기</p>
{svg}
</div></header>
<main class="band"><div class="wrap">
<h2>이렇게 공부합니다</h2>
<ul class="how">{howh}</ul>
<p class="saved">로그인 없이 볼 수 있습니다. 빈칸과 답을 적는 칸에 쓴 내용은 이 휴대폰에만 저장됩니다.</p>
{items}
</div></main>
<footer class="band"><div class="wrap">{esc(note)}</div></footer>
<script>{{
let v=[];try{{v=JSON.parse(localStorage.getItem('s2-visited')||'[]')}}catch(e){{}}
for(const a of document.querySelectorAll('.ls a'))if(v.includes(+a.dataset.n))a.classList.add('seen');
}}</script>
</body></html>'''
open(sys.argv[2],'w').write(page)
print(len(parts),[len(l) for _,l in parts]); print(how)
