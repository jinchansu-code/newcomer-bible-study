import json, html, re
esc=lambda s: html.escape(s, quote=True)
ms=[json.load(open(f'l{n}.json'))['meta'] for n in range(1,17)]
parts=[]
for n,m in enumerate(ms,1):
    part=m['kicker'].split('·')[-1].strip()
    if not parts or parts[-1][0]!=part: parts.append((part,[]))
    parts[-1][1].append((n,m))
r=open('render.py').read()
css=r[r.index('<style>')+7:r.index('</style>')].replace('{{','{').replace('}}','}')
svg=r[r.index('<svg'):r.index('</svg>')+6]
items=''
for part,ls in parts:
    pm=re.match(r'(\d+부)\s*(.*)',part)
    items+=f'<h2>{esc(pm.group(2) if pm else part)} <span>{esc(pm.group(1) if pm else "")} · {ls[0][0]}–{ls[-1][0]}강</span></h2><ol class="ls">'
    for n,m in ls:
        items+=f'<li><a href="lesson{n:02d}.html" data-n="{n}"><span class="ln">{n}</span><span class="lt"><b>{esc(m["title"])}</b><small>{esc(m["lead"])}</small></span></a></li>'
    items+='</ol>'
steps=ms[0]['steps']
plan=''.join(f'<li style="flex:{re.sub(r"[^0-9]","",s[1])}"><b>{esc(s[0])}</b><span>{esc(s[1])}</span><small>{esc(s[2])}</small></li>' for s in steps)
page=f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>새신자 성경공부</title>
<meta name="claude:search" content="16강으로 된 새신자 성경공부 온라인 교재의 목차 화면입니다. 네 부분으로 나뉜 강의 목록에서 한 강을 눌러 휴대폰으로 읽고, 읽은 강에는 표시가 붙습니다. 짙은 청록 표지에 펼친 성경 그림이 있습니다.">
<meta property="og:image" content="https://jinchansu-code.github.io/newcomer-bible-study/s1/og.jpg"><meta property="og:url" content="https://jinchansu-code.github.io/newcomer-bible-study/s1/index.html"><meta property="og:type" content="website">
<meta property="og:title" content="새신자 성경공부 16강">
<meta property="og:description" content="믿음의 출발부터 천국의 소망까지, 소그룹에서 함께 읽는 16번의 성경공부">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Gowun+Batang:wght@400;700&family=Noto+Sans+KR:wght@400;500;700;800&display=swap" rel="stylesheet">
<style>{css}
.ls{{list-style:none;padding:0;margin:0 0 8px}}
.ls a{{display:flex;gap:14px;align-items:flex-start;padding:14px 4px;border-bottom:1px solid var(--line);color:var(--ink);text-decoration:none;min-height:44px}}
.ln{{flex:none;width:36px;height:36px;border-radius:50%;background:var(--deep);color:#fff;font:800 15px/36px "Noto Sans KR";text-align:center}}
.ls a.seen .ln{{background:var(--acc)}}
.lt b{{display:block;font:700 19px/1.4 "Gowun Batang",serif}}
.lt small{{display:block;color:var(--soft);font-size:14px;line-height:1.55;margin-top:2px}}
.ls a.seen .lt b::after{{content:" · 읽음";font:500 13px "Noto Sans KR";color:var(--acc)}}
</style></head><body>
<header class="band"><div class="wrap">
<a class="home" href="../index.html">← 교재 선택</a>
<p class="kick">교회 소그룹 함께 읽기 · 16강</p>
<h1>새신자 성경공부</h1>
<p class="lead">믿음의 출발에서 천국의 소망까지, 소그룹에서 한 주에 한 강씩 함께 읽습니다. 읽고 싶은 강을 눌러 시작하세요.</p>
{svg}
</div></header>
<main class="band"><div class="wrap">
<h2>한 강은 이렇게 진행합니다 <span>{esc(ms[0]["total"])}</span></h2>
<ol class="plan">{plan}</ol>
<p class="saved">로그인 없이 볼 수 있습니다. 각 강에서 답을 적는 칸에 쓴 내용은 이 휴대폰에만 저장됩니다.</p>
{items}
</div></main>
<footer class="band"><div class="wrap">이 교재는 김명호, 『왜 꼭 예수를 믿어야 합니까?』(삼육대학교 케루빔 총서 16, 2001)를 바탕으로 새로 쓴 것입니다. 성경은 개역개정판으로 인용했습니다.</div></footer>
<script>{{
let v=[];try{{v=JSON.parse(localStorage.getItem('sbs-visited')||'[]')}}catch(e){{}}
for(const a of document.querySelectorAll('.ls a'))if(v.includes(+a.dataset.n))a.classList.add('seen');
}}</script>
</body></html>'''
open('site/index.html','w').write(page)
