import sys, json, html, re
esc=lambda s: html.escape(s, quote=True)
SER=sys.argv[4] if len(sys.argv)>4 else 's2'
BASE='https://jinchansu-code.github.io/newcomer-bible-study'
data=json.load(open(sys.argv[1])); n=int(sys.argv[2]); m=data['meta']
titles=json.load(open('s2/titles.json')); N=len(titles)
r=open('render.py').read()
css=r[r.index('<style>')+7:r.index('</style>')].replace('{{','{').replace('}}','}')
svg=r[r.index('<svg'):r.index('</svg>')+6]
css+='''
:root{--deep:#2e5b4f;--tint:light-dark(#edf3ef,#16241e);--line:light-dark(#d6e2da,#2b3d34);--acc:#b5652b;--accs:light-dark(#f6efe1,#2c2418);--bg:light-dark(#ffffff,#101814)}
h3{color:var(--deep)}:root[data-theme=dark] h3{color:#9fd0b8}@media(prefers-color-scheme:dark){:root:not([data-theme=light]) h3{color:#9fd0b8}}
h2{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px}
.badge{font:700 14px "Noto Sans KR";background:var(--deep);color:#fff;border-radius:99px;padding:3px 12px}
.key{background:rgba(255,255,255,.1);border-radius:14px;padding:16px 18px;margin-top:10px}
.key .lab{display:block;font-size:14px;opacity:.85}.key .big{font:700 21px/1.5 "Gowun Batang",serif;margin:4px 0 6px}.key p{margin:0 0 4px}
.key textarea{background:rgba(255,255,255,.95);color:#1b2a31;border:0}
blockquote cite{display:block;margin-top:4px}
blockquote p+cite,blockquote cite+p{margin-top:2px}
blockquote.dark{background:var(--deep);color:#fff}blockquote.dark cite{color:#f3c99b}
.bl{font:inherit;font-size:16px;border:0;border-bottom:2px solid var(--acc);background:var(--accs);color:var(--ink);border-radius:4px 4px 0 0;padding:0 4px;margin:0 2px;min-width:3.5em;max-width:100%}
.bl:focus-visible{outline:3px solid var(--acc);outline-offset:1px}
.note{background:var(--accs);border-radius:14px;padding:14px 18px;margin:14px 0 18px}
.note.dark{background:var(--deep);color:#fff}.note p{margin:4px 0 0}.lab{font-weight:800;color:var(--acc)}.note.dark .lab{color:#f3c99b}
.tip{border-left:4px solid var(--acc);padding:2px 0 2px 14px;margin:14px 0 18px}.tip p{margin:2px 0 0}
.cards{list-style:none;padding:0;margin:12px 0 20px;display:grid;grid-template-columns:repeat(auto-fit,minmax(120px,1fr));gap:8px}
.cards.wide{grid-template-columns:repeat(auto-fit,minmax(240px,1fr))}
.cards li{background:var(--tint);border-radius:12px;padding:12px 14px;display:grid;align-content:start;gap:2px;font-size:15px;line-height:1.55}
.cards li b{font-size:16px}.cards li.dk{background:var(--deep);color:#fff}.cards li.bg{background:var(--accs)}
.cards.flow{display:flex;flex-wrap:wrap;align-items:stretch}.cards.flow li{flex:1 1 90px}.cards li.ar{background:none;flex:0 0 auto;align-self:center;padding:0 2px;color:var(--soft);font-size:20px}
th{background:var(--deep)}
table.plain{font-size:14.5px}table.plain td:first-child{font-weight:700}
table.kv th{background:var(--tint);color:var(--ink);width:6.5em;vertical-align:top;border-bottom:1px solid var(--line);font-size:14.5px}
@media(max-width:600px){.cards.flow{flex-direction:column}.cards.flow li{flex:none;padding:8px 14px}.cards li.ar{align-self:center;transform:rotate(90deg);padding:0;line-height:1}}
details.ex{border:1.5px solid var(--line);border-radius:14px;padding:4px 16px;margin:10px 0}
details.ex summary{cursor:pointer;font-weight:800;padding:10px 0;min-height:44px}
details.ex p{font-size:15px;color:var(--soft)}
.tools{display:flex;gap:8px;flex-wrap:wrap;margin:8px 0 0}
.tools button{font:500 15px "Noto Sans KR";border:1.5px solid var(--line);background:var(--bg);color:var(--ink);border-radius:99px;padding:8px 16px;min-height:44px;cursor:pointer}
'''
nav=''.join(f'<a href="#{i}">{esc(t)}</a>' for i,t in m['sections'])
pv=f'<a href="lesson{n-1:02d}.html"><small>← 이전</small>제{n-1}과 {esc(titles[n-2])}</a>' if n>1 else ''
nx=f'<a class="r" href="lesson{n+1:02d}.html"><small>다음 →</small>제{n+1}과 {esc(titles[n])}</a>' if n<N else '<a class="r" href="index.html"><small>마침</small>전체 목차로</a>'
page=f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>초신자 성경공부 제{n}과</title>
<meta name="claude:search" content="휴대폰으로 함께 보는 초신자 성경공부 한 과입니다. 오늘의 질문으로 시작해 말씀 찾기마다 성경 구절의 빈칸을 직접 채우고, 도표와 해설, 한 문장 정리, 나에게 묻기, 기도로 마칩니다. 짙은 초록 표지의 워크북형 온라인 교재입니다.">
<meta property="og:image" content="{BASE}/{SER}/og.jpg"><meta property="og:url" content="{BASE}/{SER}/lesson{n:02d}.html"><meta property="og:type" content="website">
<meta property="og:title" content="제{n}과 {esc(m['title'])}">
<meta property="og:description" content="{esc(m['sub'])}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Gowun+Batang:wght@400;700&family=Noto+Sans+KR:wght@400;500;700;800&display=swap" rel="stylesheet">
<style>{css}</style></head><body>
<header class="band"><div class="wrap">
<a class="home" href="index.html">← 전체 목차</a>
<p class="kick">초신자 성경공부 · 하나님 알고 교회 이해하기</p>
<span class="no">제{n}과</span>
<h1>{esc(m['title'])}</h1>
<p class="lead">{esc(m['sub'])}</p>
{m.get('question','')}
</div></header>
<nav aria-label="순서"><div class="wrap">{nav}</div></nav>
<main class="band"><div class="wrap">
<p class="saved">밑줄 친 빈칸은 눌러서 직접 채울 수 있고, 정답은 맨 아래 "빈칸 정답"에 있습니다. 적은 내용은 이 휴대폰에만 저장됩니다.</p>
{data['body']}
{data['extra']}
<div class="tools"><button type="button" id="clr">이 과에 적은 내용 지우기</button></div>
</div></main>
<div class="band"><div class="wrap pn">{pv}{nx}</div></div>
<footer class="band"><div class="wrap">초신자 성경공부 「하나님 알고 교회 이해하기」 · 성경은 개역개정판</div></footer>
<script>{{
for(const c of document.querySelectorAll('.stack td')){{let i=0,p=c;while(p=p.previousElementSibling)i++;c.dataset.l=c.closest('table').rows[0].cells[i]?.textContent||''}}
const K='{SER}-l{n}-';
try{{const v=JSON.parse(localStorage.getItem('{SER}-visited')||'[]');if(!v.includes({n}))v.push({n});localStorage.setItem('{SER}-visited',JSON.stringify(v))}}catch(e){{}}
const fs=[...document.querySelectorAll('textarea,input.bl')];
for(const t of fs){{try{{t.value=localStorage.getItem(K+t.id)||''}}catch(e){{}}
t.addEventListener('input',()=>{{try{{localStorage.setItem(K+t.id,t.value)}}catch(e){{}}}})}}
const clr=document.getElementById('clr');let armed=false;
clr.addEventListener('click',()=>{{if(!armed){{armed=true;clr.textContent='한 번 더 누르면 지워집니다';setTimeout(()=>{{armed=false;clr.textContent='이 과에 적은 내용 지우기'}},4000);return}}
for(const t of fs){{t.value='';try{{localStorage.removeItem(K+t.id)}}catch(e){{}}}}armed=false;clr.textContent='지웠습니다'}});
const links=[...document.querySelectorAll('nav a')];
const io=new IntersectionObserver(es=>{{for(const e of es)if(e.isIntersecting)for(const a of links)a.classList.toggle('on',a.getAttribute('href')==='#'+e.target.id)}},{{rootMargin:'-40% 0px -55% 0px'}});
for(const s of document.querySelectorAll('section[id]'))io.observe(s);
}}</script>
</body></html>'''
open(sys.argv[3],'w').write(page)
