import sys, re, html, json, docx
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph
from docx.table import Table

def esc(s): return html.escape(s, quote=True)

def footnotes(d):
    out={}
    part=None
    for rel in d.part.rels.values():
        if rel.reltype.endswith('/footnotes'): part=rel.target_part
    if part is None: return out
    from lxml import etree
    root=etree.fromstring(part.blob)
    for fn in root.iter(qn('w:footnote')):
        i=fn.get(qn('w:id'))
        t=''.join(x.text or '' for x in fn.iter(qn('w:t'))).strip()
        if t: out[i]=t
    return out

def runs_html(el, fns, used, skip_bold=False):
    parts=[]
    for r in el.iter(qn('w:r')):
        ref=r.find(qn('w:footnoteReference'))
        if ref is not None:
            i=ref.get(qn('w:id'))
            if i in fns:
                used.append(i)
                parts.append(f'<button class="fn" data-fn="{i}" aria-expanded="false" aria-label="각주 {len(used)}">{len(used)}</button>')
            continue
        t=''.join(x.text or '' for x in r.iter(qn('w:t')))
        if not t: continue
        rp=r.find(qn('w:rPr'))
        b= rp is not None and rp.find(qn('w:b')) is not None and rp.find(qn('w:b')).get(qn('w:val')) not in ('0','false')
        parts.append(f'<strong>{esc(t)}</strong>' if b and not skip_bold else esc(t))
    return ''.join(parts)

def fn_block(ids, fns, start):
    if not ids: return ''
    return ''.join(f'<p class="fnt" id="fn{i}" hidden><b>{start+k}</b> {esc(fns[i])}</p>' for k,i in enumerate(ids))

def build(path, lesson_no):
    d=docx.Document(path)
    fns=footnotes(d)
    used=[]
    out=[]; meta={}
    qn_count=0; mode=None; sections=[]
    def shd(el):
        s=el.find('.//'+qn('w:pPr')+'/'+qn('w:shd'))
        return s.get(qn('w:fill')) if s is not None else ''
    for el in d.element.body.iterchildren():
        tag=el.tag.split('}')[1]
        if tag=='tbl':
            t=Table(el,d)
            rows=[[c.text.strip() for c in r.cells] for r in t.rows]
            if rows[0][:2]!=['순서','시간']:
                if mode=='q': out.append('</ol>'); mode=None
                th=''.join(f'<th>{esc(c)}</th>' for c in rows[0])
                tb=''.join('<tr>'+''.join(f'<td>{esc(c)}</td>' for c in r)+'</tr>' for r in rows[1:])
                out.append(f'<div class="tw"><table class="stack"><thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table></div>')
                continue
            steps=[r for r in rows[1:] if r[0]!='합계']
            total=next((r[1] for r in rows if r[0]=='합계'),'')
            mins=[int(re.sub(r'\D','',r[1]) or 0) for r in steps]
            meta['steps']=steps; meta['total']=total
            bar=''.join(f'<li style="flex:{m}"><b>{esc(r[0])}</b><span>{esc(r[1])}</span><small>{esc(r[2])}</small></li>' for r,m in zip(steps,mins))
            out.append(f'<ol class="plan">{bar}</ol><p class="total">모두 {esc(total)}</p>')
            continue
        if tag!='p': continue
        p=Paragraph(el,d); text=p.text.strip(); st=p.style.name
        if not text: continue
        before=len(used)
        if 'kicker' not in meta and st!='Title':
            meta['kicker']=text; continue
        if st=='Title':
            m=re.match(r'(\d+)강\s+(.*)',text); meta['title']=m.group(2) if m else text; continue
        if 'lead' not in meta:
            meta['lead']=text; continue
        fill=shd(el)
        if st=='Heading 1':
            name=re.sub(r'\s*\(\d+분\)$','',text); mm=re.search(r'\((\d+분)\)$',text)
            sid=f's{len(sections)+1}'; short=name.split('—')[0].strip()
            sections.append((sid,short))
            if sections[:-1] and not any(x.startswith('</section><aside') for x in out[-1:]): out.append('</section>')
            out.append(f'<section id="{sid}"><h2>{esc(name)}{f" <span>{mm.group(1)}</span>" if mm else ""}</h2>')
            mode=None; continue
        if st=='Heading 2':
            out.append(f'<h3>{esc(text)}</h3>'); continue
        body=runs_html(el,fns,used)
        new=used[before:]
        fb=fn_block(new,fns,before+1)
        if fill.upper()=='F3F6F4' and 'verse' not in meta:
            meta['verse']=text; continue
        if fill.upper()=='F3F6F4':
            body=runs_html(el,fns,[],skip_bold=True) if False else body
            m=re.match(r'(.*)\s\(([^()]+)\)\s*(.*)$',body,re.S)
            if m: out.append(f'<blockquote><p>{m.group(1)}</p><cite>{m.group(2)}{m.group(3)}</cite></blockquote>{fb}')
            else: out.append(f'<blockquote><p>{body}</p></blockquote>{fb}')
            continue
        if text.startswith('각주는'):
            meta['fnnote']=text; continue
        m=re.match(r'(\d+)\s{2}',text)
        if m:
            body=re.sub(r'^<strong>\d+\s+</strong>','',body)
            out.append(f'<p class="np"><span class="n">{m.group(1)}</span>{body}</p>{fb}'); continue
        if text.startswith('잠깐 생각해 보기'):
            qn_count+=1; q=re.sub(r'^잠깐 생각해 보기:\s*','',text)
            out.append(f'<div class="think"><label for="a{qn_count}"><b>잠깐 생각해 보기</b>{esc(q)}</label><textarea id="a{qn_count}" rows="2" placeholder="생각을 적어 보세요"></textarea></div>{fb}'); continue
        if st=='List Paragraph':
            qn_count+=1
            mm=re.search(r'\s*\((문단[^)]*)\)\s*$',text); q=text[:mm.start()] if mm else text
            if mode!='q': out.append('<ol class="qs">'); mode='q'
            out.append(f'<li><label for="a{qn_count}">{esc(q)}{f" <small>{esc(mm.group(1))}</small>" if mm else ""}</label><textarea id="a{qn_count}" rows="3" placeholder="나의 생각"></textarea></li>{fb}'); continue
        if mode=='q': out.append('</ol>'); mode=None
        if '___' in text:
            qn_count+=1; lab=text.split(':')[0]
            out.append(f'<div class="mine"><label for="a{qn_count}">{esc(lab)}</label><textarea id="a{qn_count}" rows="2" placeholder="궁금한 것을 적어 두세요"></textarea></div>'); continue
        if fill.upper()=='DDE8E3':
            t=re.sub(r'^오늘의 한 줄\s*—\s*','',text)
            out.append(f'<div class="one"><small>오늘의 한 줄</small><p>{esc(t)}</p></div>'); continue
        if text=='함께 드리는 기도':
            mode='pray'; continue
        if mode=='pray':
            out.append(f'<div class="pray"><small>함께 드리는 기도</small><p>{body}</p></div>{fb}'); mode=None; continue
        if text.startswith('이번 주 함께 해 보기'):
            out.append(f'<div class="hw">{body}</div>{fb}'); continue
        if text.startswith('다음 강 예고'):
            out.append(f'</section><aside class="next">{body}</aside>{fb}'); continue
        if text.startswith('이 과는'):
            meta['source']=text; continue
        out.append(f'<p>{body}</p>{fb}')
    if mode=='q': out.append('</ol>')
    meta['sections']=sections; meta['qcount']=qn_count; meta['fncount']=len(used)
    return meta, '\n'.join(out)

if __name__=='__main__':
    meta,body=build(sys.argv[1], int(sys.argv[2]))
    json.dump({'meta':meta,'body':body},open(sys.argv[3],'w'),ensure_ascii=False)
    print(json.dumps({k:v for k,v in meta.items()},ensure_ascii=False)[:800])
