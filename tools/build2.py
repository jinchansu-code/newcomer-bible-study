# 초신자(새마음 새영) 교재: docx -> json(meta, body html)
import sys, re, html, json, docx
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph
from docx.table import Table
esc=lambda s: html.escape(s, quote=True)
REF=re.compile(r'\d+:\d')
class B:  # blank counter
    n=0
def fill(tc):
    s=tc.find('./'+qn('w:tcPr')+'/'+qn('w:shd'))
    return (s.get(qn('w:fill')) or '').upper() if s is not None else ''
def runs(p, bold=True):
    out=[]
    for r in p.runs:
        t=r.text
        if not t: continue
        h=esc(t)
        h=re.sub(r'_{3,}', lambda m: blank(len(m.group(0))), h)
        out.append(f'<strong>{h}</strong>' if bold and r.bold and t.strip() and '_' not in t else h)
    s=''.join(out).replace('</strong><strong>','')
    return s
def blank(n):
    B.n+=1; return f'<input class="bl" id="b{B.n}" aria-label="빈칸 {B.n}" autocomplete="off" style="width:{max(4,min(n,12))*0.75}em">'
def allbold(p):
    rs=[r for r in p.runs if r.text.strip()]
    return rs and all(r.bold for r in rs)
def paras(cell): return [p for p in cell.paragraphs if p.text.strip()]
def box(cell, cls):
    ps=paras(cell); h=[]
    for p in ps:
        if allbold(p) and len(p.text)<40: h.append(f'<b class="lab">{esc(p.text.strip())}</b>')
        else: h.append(f'<p>{runs(p)}</p>')
    return f'<div class="{cls}">{"".join(h)}</div>'
def build(path):
    B.n=0
    d=docx.Document(path); out=[]; meta={'sections':[]}; head=[]; q=0; mode=None; extra=[]
    for el in d.element.body.iterchildren():
        tag=el.tag.split('}')[1]
        if tag=='tbl':
            t=Table(el,d); rows=t.rows; tcs=[c for c in rows[0]._tr.iter(qn('w:tc'))]
            if len(rows)>1:
                hdr=rows[0].cells
                isH=all((fill(c._tc) in ('F3ECDD','2E5B4F')) or not c.text.strip() for c in hdr)
                cell=lambda c: "<br>".join(runs(p) for p in paras(c))
                ncol=len(hdr)
                if isH:
                    th=''.join(f'<th>{esc(c.text.strip())}</th>' for c in hdr)
                    tb=''.join('<tr>'+''.join(f'<td>{cell(c)}</td>' for c in r.cells)+'</tr>' for r in rows[1:])
                    out.append(f'<div class="tw"><table class="{"stack" if ncol>3 else "plain"}"><thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table></div>')
                else:
                    tb=''.join('<tr>'+''.join((f'<th scope="row">{esc(c.text.strip())}</th>' if i==0 else f'<td>{cell(c)}</td>') for i,c in enumerate(r.cells))+'</tr>' for r in rows)
                    out.append(f'<div class="tw"><table class="kv"><tbody>{tb}</tbody></table></div>')
                continue
            from docx.table import _Cell
            cells=[_Cell(tc,t) for tc in tcs]
            first=cells[0].text.strip()
            if len(cells)==2 and first.startswith('말씀 찾기'):
                sid=f's{len(meta["sections"])+1}'; sub=cells[1].text.strip()
                meta['sections'].append((sid,first))
                if mode=='sec': out.append('</section>')
                out.append(f'<section id="{sid}"><h2><span class="badge">{esc(first)}</span>{esc(sub)}</h2>'); mode='sec'; continue
            if len(cells)==1:
                c=cells[0]; f=fill(c._tc); ps=paras(c); lab=ps[0].text.strip() if ps else ''
                if lab=='오늘의 질문':
                    q+=1
                    body=''.join(f'<p class="big">{runs(p,False)}</p>' if allbold(p) else f'<p>{runs(p)}</p>' for p in ps[1:])
                    meta['question']=f'<div class="key"><b class="lab">오늘의 질문</b>{body}<textarea id="a{q}" rows="2" placeholder="생각을 적어 보세요"></textarea></div>'; continue
                if lab=='한 문장으로 정리':
                    out.append(f'<div class="one"><small>한 문장으로 정리</small><p>{esc(" ".join(p.text.strip() for p in ps[1:]))}</p></div>'); continue
                if lab=='함께 드리는 기도':
                    out.append(f'<div class="pray"><small>함께 드리는 기도</small>{"".join(f"<p>{runs(p)}</p>" for p in ps[1:])}</div>'); continue
                if REF.search(lab) or (ps and allbold(ps[0]) and REF.search(lab)):
                    h=[]
                    for p in ps:
                        if allbold(p) and REF.search(p.text) and len(p.text)<50: h.append(f'<cite>{esc(p.text.strip())}</cite>')
                        else: h.append(f'<p>{runs(p, f!="2E5B4F")}</p>')
                    # cite after its text: reorder pairs
                    html_=''; buf=None
                    for x in h:
                        if x.startswith('<cite>'):
                            if buf is not None: html_+=buf
                            buf=x
                        else: html_+=x+(buf or ''); buf=None
                    if buf: html_+=buf
                    out.append(f'<blockquote class="{"dark" if f=="2E5B4F" else ""}">{html_}</blockquote>'); continue
                out.append(box(c, 'note dark' if f=='2E5B4F' else 'note')); continue
            # multi-cell row: cards
            items=[]
            for c in cells:
                ps=paras(c)
                if not ps: continue
                txt=c.text.strip()
                if txt in ('→','↓','+','='):
                    items.append(f'<li class="ar" aria-hidden="true">{esc(txt)}</li>'); continue
                f=fill(c._tc)
                inner=''.join((f'<b>{esc(p.text.strip())}</b>' if allbold(p) and i==0 else f'<span>{runs(p)}</span>') for i,p in enumerate(ps))
                items.append(f'<li class="{"dk" if f=="2E5B4F" else ("bg" if f=="F3ECDD" else "")}">{inner}</li>')
            labs=[re.sub(r'<[^>]+>','',x) for x in items]
            if first in ('더 읽을 말씀','빈칸 정답') or any(l.startswith(('더 읽을 말씀','빈칸 정답')) for l in labs):
                for c in cells:
                    ps=paras(c)
                    if not ps: continue
                    lab=ps[0].text.strip()
                    extra.append(f'<details class="ex"><summary>{esc(lab)}</summary>{"".join(f"<p>{runs(p)}</p>" for p in ps[1:])}</details>')
                continue
            haslong=any(len(x)>60 for x in labs)
            out.append(f'<ul class="cards{" flow" if any("ar" in x[:20] for x in items) else ""}{" wide" if haslong else ""}">{"".join(items)}</ul>'); continue
        if tag!='p': continue
        p=Paragraph(el,d); text=p.text.strip()
        if not text: continue
        if len(head)<3 and mode is None and not meta['sections'] and 'question' not in meta:
            head.append(text); continue
        if mode=='q' and not re.match(r'\d+\s{2}',text): out.append('</ol>'); mode='sec2'
        m=re.match(r'(\d+)\s{2}(.*)',text)
        if m and allbold(p)==False and p.runs and p.runs[0].bold:
            q+=1
            if mode!='q': out.append('<ol class="qs">'); mode='q'
            out.append(f'<li><label for="a{q}">{esc(m.group(2))}</label><textarea id="a{q}" rows="3" placeholder="나의 생각"></textarea></li>'); continue
        if text.startswith('다음 시간'):
            if mode in('sec','sec2'): out.append('</section>')
            mode='end'
            out.append(f'<aside class="next">{runs(p)}</aside>'); continue
        if text=='마무리':
            sid=f's{len(meta["sections"])+1}'; meta['sections'].append((sid,'마무리'))
            if mode=='sec': out.append('</section>')
            out.append(f'<section id="{sid}"><h2>마무리</h2>'); mode='sec'; continue
        if allbold(p) and len(text)<40:
            out.append(f'<h3>{esc(text)}</h3>'); continue
        lm=re.match(r'^(\S[^\s]*(?:\s\S+)*?)\s{3,}(.*)$',text)
        if p.runs and p.runs[0].bold and lm and len(lm.group(1))<30:
            lab=lm.group(1); rest=runs(p)
            rest=re.sub(r'^<strong>[^<]*</strong>','',rest,count=1)
            out.append(f'<div class="tip"><b class="lab">{esc(lab)}</b><p>{rest.strip()}</p></div>'); continue
        out.append(f'<p>{runs(p)}</p>')
    if mode=='q': out.append('</ol>')
    if mode in ('sec','sec2'): out.append('</section>')
    meta['kicker']=head[0] if head else ''; meta['title']=head[1] if len(head)>1 else ''; meta['sub']=head[2] if len(head)>2 else ''
    meta['blanks']=B.n; meta['qcount']=q
    return meta,'\n'.join(out),'\n'.join(extra)
if __name__=='__main__':
    m,b,e=build(sys.argv[1])
    json.dump({'meta':m,'body':b,'extra':e},open(sys.argv[2],'w'),ensure_ascii=False)
    print(m['kicker'],'|',m['title'],'|',m['sub'],'| sec',[s[1] for s in m['sections']],'| blanks',m['blanks'],'q',m['qcount'],'| Q' if 'question' in m else '| NOQ')
