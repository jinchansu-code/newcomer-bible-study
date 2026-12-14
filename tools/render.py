import sys, json, html
esc=lambda s: html.escape(s, quote=True)
data=json.load(open(sys.argv[1])); n=int(sys.argv[2]); m=data['meta']; body=data['body']
import re
vm=re.match(r'(.*)\s\(([^()]+)\)\s*$',m['verse'],re.S)
vt,vr=(vm.group(1),vm.group(2)) if vm else (m['verse'],'')
nav=''.join(f'<a href="#{i}">{esc(t)}</a>' for i,t in m['sections'])
titles=json.load(open('titles.json'))
pv=f'<a href="lesson{n-1:02d}.html"><small>← 이전</small>{n-1}강 {esc(titles[n-2])}</a>' if n>1 else ''
nx=f'<a class="r" href="lesson{n+1:02d}.html"><small>다음 →</small>{n+1}강 {esc(titles[n])}</a>' if n<16 else '<a class="r" href="index.html"><small>마침</small>전체 목차로</a>'
pn=f'<div class="band"><div class="wrap pn">{pv}{nx}</div></div>'
page=f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>새신자 성경공부 {n}강</title>
<meta name="claude:search" content="휴대폰으로 읽는 소그룹 성경공부 한 과입니다. 여는 이야기, 번호 문단을 돌아가며 읽는 본문, 성경절 카드, 눌러서 펼치는 각주, 나눔 질문과 답을 적는 칸, 오늘의 한 줄과 기도로 이어집니다. 짙은 청록 표지에 펼친 성경 그림이 있는 온라인 교재 페이지입니다.">
<meta property="og:image" content="https://jinchansu-code.github.io/newcomer-bible-study/s1/og.jpg"><meta property="og:url" content="https://jinchansu-code.github.io/newcomer-bible-study/s1/lesson{n:02d}.html"><meta property="og:type" content="website">
<meta property="og:title" content="{n}강 {esc(m['title'])}">
<meta property="og:description" content="{esc(m['lead'])}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Gowun+Batang:wght@400;700&family=Noto+Sans+KR:wght@400;500;700;800&display=swap" rel="stylesheet">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#ffffff,#10191e);--ink:light-dark(#1b2a31,#e6eef0);--soft:light-dark(#5a6b72,#9fb2b8);--deep:#1f4a5a;--tint:light-dark(#eaf3f4,#18292f);--line:light-dark(#d5e3e6,#2a3d44);--acc:#e0623f;--accs:light-dark(#fdeee8,#3a2219)}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
html{{scroll-padding-top:64px;scroll-behavior:smooth}}
body{{margin:0;background:var(--bg);color:var(--ink);font:17px/1.8 "Noto Sans KR",system-ui,sans-serif;overflow-x:clip;word-break:keep-all;overflow-wrap:anywhere}}
.band{{padding-left:max(5vw,18px,env(safe-area-inset-left,0px));padding-right:max(5vw,18px,env(safe-area-inset-right,0px))}}
.wrap{{max-width:680px;margin:0 auto}}
header{{background:var(--deep);color:#fff;padding-top:28px;padding-bottom:40px;position:relative;overflow:hidden}}
header .wrap{{display:grid;gap:8px;position:relative;z-index:1}}
.kick{{font-size:14px;opacity:.85;margin:0}}
.no{{font:800 15px "Noto Sans KR";background:var(--acc);color:#fff;border-radius:99px;padding:2px 12px;justify-self:start}}
h1{{font:700 clamp(32px,8vw,46px)/1.15 "Gowun Batang",serif;margin:4px 0 6px}}
.lead{{margin:0;opacity:.92;max-width:34em}}
header svg{{display:block;width:min(100%,520px);height:auto;margin:18px auto -8px}}
.key{{background:rgba(255,255,255,.1);border-radius:14px;padding:16px 18px;margin-top:10px}}
.key p{{font:400 19px/1.7 "Gowun Batang",serif;margin:0}}
.key cite{{font-style:normal;font-size:14px;opacity:.8}}
nav{{position:sticky;top:0;z-index:5;background:var(--bg);border-bottom:1px solid var(--line)}}
nav .wrap{{display:flex;gap:4px;overflow-x:auto;scrollbar-width:none}}
nav a{{flex:none;color:var(--soft);text-decoration:none;font-size:15px;font-weight:500;padding:12px 10px;min-height:44px}}
nav a.on{{color:var(--ink);box-shadow:inset 0 -3px var(--acc)}}
main{{padding-bottom:40px}}
.plan{{list-style:none;display:flex;gap:4px;padding:0;margin:28px 0 4px}}
.plan li{{background:var(--tint);border-radius:10px;padding:10px 8px;display:grid;align-content:start;min-width:64px}}
.plan b{{font-size:14px;line-height:1.3}}.plan span{{font-size:20px;font-weight:800;color:var(--deep)}}
:root[data-theme=dark] .plan span{{color:#8cc9d6}}@media(prefers-color-scheme:dark){{:root:not([data-theme=light]) .plan span{{color:#8cc9d6}}}}
.plan small{{font-size:13px;line-height:1.4;color:var(--soft)}}
@media(max-width:520px){{.plan small{{display:none}}}}
.total{{font-size:14px;color:var(--soft);margin:0 0 4px;text-align:right}}
.note{{font-size:14px;color:var(--soft);border-left:3px solid var(--line);padding-left:12px}}
section{{padding-top:20px}}
h2{{font:700 26px/1.3 "Gowun Batang",serif;margin:36px 0 12px;padding-top:20px;border-top:2px solid var(--ink)}}
h2 span{{font:500 14px "Noto Sans KR";color:var(--acc);vertical-align:middle;margin-left:6px}}
h3{{font-size:19px;font-weight:800;margin:32px 0 6px;color:var(--deep)}}
:root[data-theme=dark] h3{{color:#8cc9d6}}@media(prefers-color-scheme:dark){{:root:not([data-theme=light]) h3{{color:#8cc9d6}}}}
p{{margin:0 0 14px}}
.np{{position:relative;padding-left:40px}}
.n{{position:absolute;left:0;top:3px;width:28px;height:28px;border-radius:50%;background:var(--deep);color:#fff;font:700 13px/28px "Noto Sans KR";text-align:center}}
blockquote{{margin:6px 0 18px;background:var(--tint);border-radius:14px;padding:16px 18px}}
blockquote p{{font:400 18.5px/1.75 "Gowun Batang",serif;margin:0 0 6px}}
blockquote cite{{font-style:normal;font-size:14px;font-weight:700;color:var(--acc)}}
.fn{{font:700 12px "Noto Sans KR";color:var(--acc);background:var(--accs);border:0;border-radius:6px;padding:1px 6px;margin:0 2px;vertical-align:super;cursor:pointer;min-width:24px}}
.fn:focus-visible,textarea:focus-visible,nav a:focus-visible,button:focus-visible{{outline:3px solid var(--acc);outline-offset:2px}}
.fnt{{font-size:14.5px;line-height:1.65;color:var(--soft);background:var(--accs);border-radius:10px;padding:10px 14px;margin:-6px 0 16px}}
.fnt b{{color:var(--acc);margin-right:4px}}
textarea{{display:block;width:100%;margin-top:8px;font:16px/1.6 "Noto Sans KR",sans-serif;color:var(--ink);background:var(--bg);border:1.5px solid var(--line);border-radius:10px;padding:10px 12px;resize:vertical}}
.think,.mine{{background:var(--accs);border-radius:14px;padding:14px 16px;margin:16px 0}}
.think label b,.mine label{{display:block;color:var(--acc);font-weight:800;font-size:15px}}
.qs{{padding-left:0;list-style:none;counter-reset:q;margin:10px 0}}
.qs li{{counter-increment:q;border-top:1px solid var(--line);padding:16px 0}}
.qs label::before{{content:counter(q);display:inline-block;width:26px;height:26px;border-radius:50%;background:var(--acc);color:#fff;font:700 13px/26px "Noto Sans KR";text-align:center;margin-right:8px}}
.qs small{{color:var(--soft);font-size:13px;white-space:nowrap}}
.saved{{font-size:13px;color:var(--soft)}}
.one{{background:var(--deep);color:#fff;border-radius:16px;padding:20px 22px;margin:8px 0 22px}}
.one small{{font-size:14px;opacity:.8}}.one p{{font:700 22px/1.5 "Gowun Batang",serif;margin:4px 0 0}}
.pray{{border:1.5px solid var(--line);border-radius:16px;padding:18px 20px;margin-bottom:18px}}
.pray small{{font-weight:800;color:var(--deep);font-size:14px}}
.pray p{{font:400 18px/1.85 "Gowun Batang",serif;margin:6px 0 0}}
.hw{{background:var(--tint);border-radius:14px;padding:14px 18px;margin-bottom:18px}}
.next{{margin-top:32px;border-top:2px solid var(--ink);padding-top:18px;color:var(--soft)}}
.next strong{{display:block;color:var(--ink);font:700 20px/1.4 "Gowun Batang",serif;margin-bottom:4px}}

.tw{{overflow-x:auto;margin:8px 0 20px}}
table{{border-collapse:collapse;width:100%;font-size:15px;line-height:1.55}}
th{{text-align:left;background:var(--deep);color:#fff;font-weight:700;padding:8px 10px}}
td{{border-bottom:1px solid var(--line);padding:8px 10px;vertical-align:top}}
@media(max-width:600px){{table{{font-size:14px}}.stack thead{{display:none}}.stack tr{{display:grid;padding-block:10px;border-bottom:1px solid var(--line)}}.stack td{{display:flow-root;border:0;padding:3px 0;padding-inline-start:7.5em;text-align:start}}.stack td::before{{content:attr(data-l);float:inline-start;width:7em;margin-inline-start:-7.5em;white-space:normal;color:var(--soft);font-size:13px}}.stack td:empty{{display:none}}}}
a.home{{color:#fff;opacity:.85;font-size:15px;text-decoration:none;justify-self:start;padding:6px 0;min-height:44px}}
.pn{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:10px;margin:28px 0 8px}}
.pn a{{display:block;border:1.5px solid var(--line);border-radius:14px;padding:12px 14px;color:var(--ink);text-decoration:none;min-height:44px}}
.pn a small{{display:block;color:var(--soft);font-size:13px}}.pn a.r{{text-align:right;grid-column:2}}
footer{{font-size:13px;color:var(--soft);border-top:1px solid var(--line);padding-top:14px;padding-bottom:40px}}
@media(prefers-reduced-motion:reduce){{html{{scroll-behavior:auto}}}}
</style></head><body>
<header class="band"><div class="wrap">
<a class="home" href="index.html">← 전체 목차</a>
<p class="kick">{esc(m['kicker'])}</p>
<span class="no">{n}강</span>
<h1>{esc(m['title'])}</h1>
<p class="lead">{esc(m['lead'])}</p>
<svg viewBox="0 0 520 210" aria-hidden="true">
<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe7a8" stop-opacity=".55"/><stop offset="1" stop-color="#ffe7a8" stop-opacity="0"/></linearGradient>
<linearGradient id="pg" x1="0" x2="1"><stop offset="0" stop-color="#f4efe2"/><stop offset="1" stop-color="#ffffff"/></linearGradient></defs>
<path d="M260 150 L120 0 L400 0 Z" fill="url(#g)"/>
<path d="M260 150 L200 0 L320 0 Z" fill="#fff4cf" opacity=".35"/>
<ellipse cx="260" cy="196" rx="210" ry="12" fill="#0f2f3b" opacity=".55"/>
<path d="M50 178 Q150 160 258 176 L258 194 Q150 180 50 196 Z" fill="#7a2f1f"/>
<path d="M470 178 Q370 160 262 176 L262 194 Q370 180 470 196 Z" fill="#8e3a26"/>
<path d="M60 170 Q155 142 258 166 L258 184 Q155 162 60 184 Z" fill="url(#pg)"/>
<path d="M460 170 Q365 142 262 166 L262 184 Q365 162 460 184 Z" fill="#fbf8f0"/>
<path d="M258 166 L262 166 L262 186 L258 186 Z" fill="#d6cdb8"/>
<g stroke="#c9bfa8" stroke-width="2" fill="none" stroke-linecap="round">
<path d="M90 166 Q160 148 236 164"/><path d="M96 172 Q160 156 236 170"/><path d="M284 164 Q360 148 430 166"/><path d="M284 170 Q360 156 424 172"/></g>
<path d="M300 172 L300 200 L306 194 L312 200 L312 174 Z" fill="#e0623f"/>
</svg>
<div class="key"><p>{esc(vt)}</p><cite>{esc(vr)}</cite></div>
</div></header>
<nav aria-label="순서"><div class="wrap">{nav}</div></nav>
<main class="band"><div class="wrap">
{body.split('<section',1)[0]}
<p class="note">{esc(m.get('fnnote',''))} 숫자 표시를 누르면 각주가 펼쳐집니다.</p>
<p class="saved">답을 적는 칸에 쓴 내용은 이 휴대폰에만 저장되고, 다른 사람에게 보이지 않습니다.</p>
<section{body.split('<section',1)[1]}
</div></main>
{pn}
<footer class="band"><div class="wrap">{esc(m.get('source',''))}</div></footer>
<script>{{
for(const c of document.querySelectorAll('.stack td')){{let i=0,p=c;while(p=p.previousElementSibling)i++;c.dataset.l=c.closest('table').rows[0].cells[i]?.textContent||''}}
try{{const v=JSON.parse(localStorage.getItem('sbs-visited')||'[]');if(!v.includes({n}))v.push({n});localStorage.setItem('sbs-visited',JSON.stringify(v))}}catch(e){{}}
const K='sbs-l{n}-';
for(const t of document.querySelectorAll('textarea')){{try{{t.value=localStorage.getItem(K+t.id)||''}}catch(e){{}}
t.addEventListener('input',()=>{{try{{localStorage.setItem(K+t.id,t.value)}}catch(e){{}}}})}}
for(const b of document.querySelectorAll('.fn')){{b.addEventListener('click',()=>{{const f=document.getElementById('fn'+b.dataset.fn);if(!f)return;f.hidden=!f.hidden;b.setAttribute('aria-expanded',String(!f.hidden))}})}}
const links=[...document.querySelectorAll('nav a')];
const io=new IntersectionObserver(es=>{{for(const e of es)if(e.isIntersecting)for(const a of links)a.classList.toggle('on',a.getAttribute('href')==='#'+e.target.id)}},{{rootMargin:'-40% 0px -55% 0px'}});
for(const s of document.querySelectorAll('section[id]'))io.observe(s);
}}</script>
</body></html>'''
open(sys.argv[3],'w').write(page)
