"""Versioni del sito in altre lingue (vedi LEGGIMI.md).
  python3 -I i18n.py estrai        index.html (italiano) -> traduzioni/segmenti.json
  python3 -I i18n.py ricostruisci  index.html + traduzioni/tr_<lingua>.json -> <lingua>.html, e il selettore in tutte"""
import re, json, sys, os
QUI=os.path.dirname(os.path.abspath(__file__))
SRC=os.path.join(QUI,'..','INSTALLAZIONE','index.html')
TR=os.path.join(QUI,'traduzioni')
INLINE={'b','i','em','strong','code','a','span','br','small','sup','sub','kbd'}
TOK=re.compile(r'(<!--.*?-->|<script.*?</script>|<style.*?</style>|<[^>]+>)',re.S)
ATTR=re.compile(r'\b(alt|title|aria-label|placeholder|content)="([^"]*)"')
def tokens(s): return TOK.split(s)
def segs(s):
    parts=tokens(s); out=[]; buf=[]
    def flush():
        if buf and any(not p.startswith('<') and p.strip() for _,p in buf):
            # trim leading/trailing whitespace-only text tokens
            out.append((buf[0][0],buf[-1][0]))
        buf.clear()
    body=False
    for i,p in enumerate(parts):
        if p.startswith('<body'): body=True; continue
        if not body: continue
        if p.startswith('<!--') or p.startswith('<script') or p.startswith('<style'): flush(); continue
        if p.startswith('<'):
            m=re.match(r'</?([a-zA-Z0-9]+)',p); t=m.group(1).lower() if m else ''
            if t in INLINE: buf.append((i,p))
            else: flush()
        else:
            if p.strip() or buf: buf.append((i,p))
    flush(); return parts,out
def strip_ws(parts,a,b):
    # keep leading/trailing whitespace outside the segment
    txt=''.join(parts[a:b+1]); l=len(txt)-len(txt.lstrip()); r=len(txt.rstrip())
    return txt[:l],txt[l:r],txt[r:]
def estrai():
    s=pulisci(open(SRC,encoding='utf-8').read()); parts,out=segs(s); d={}
    for k,(a,b) in enumerate(out):
        _,core,_=strip_ws(parts,a,b)
        if re.sub(r'<[^>]+>|\s|&[a-z]+;|[0-9·.,:;+–\-/()%★▶☰×]','',core): d[f's{k}']=core
    head=s[:s.index('<body')]
    d['title']=re.search(r'<title>(.*?)</title>',head,re.S).group(1)
    for n,(name,val) in enumerate(re.findall(r'<meta (?:name|property)="(description|og:title|og:description|twitter:title|twitter:description)" content="([^"]*)"',head)):
        d[f'meta:{name}']=val
    for v in sorted(set(v for _,v in ATTR.findall(s[s.index('<body'):]) if re.search('[A-Za-zÀ-ú]{3}',v))):
        d[f'attr:{v}']=v
    sc=re.search(r'<script>(.*?)</script>',s,re.S).group(1)
    for g in re.findall(r'\["[^"]+\.(?:png|jpg)","([^"]+)","([^"]+)"\]',sc):
        d[f'js:{g[0]}']=g[0]; d[f'js:{g[1]}']=g[1]
    for g in re.findall(r'\["[^"]+\.mp4","([^"]+)"\]',sc): d[f'js:{g}']=g
    d['js: di ']=' di '
    json.dump(d,open(os.path.join(TR,'segmenti.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=0)
    print(len(d),'segmenti')
LANGS=['it','en','fr','es','de','pt','zh','sq','ru']
NOMI={'it':'Italiano','en':'English','fr':'Français','es':'Español','de':'Deutsch','pt':'Português','zh':'中文','sq':'Shqip','ru':'Русский'}
def url(l): return 'index.html' if l=='it' else f'{l}.html'
def selettore(cur):
    o=''.join(f'<option value="{url(l)}" lang="{l}"{" selected" if l==cur else ""}>{NOMI[l]}</option>' for l in LANGS)
    return f'<li class="lang-li"><select class="lang-sel" aria-label="Lingua / Language" onchange="location.href=this.value">{o}</select></li>'
def hreflang():
    return ''.join(f'<link rel="alternate" hreflang="{l}" href="https://www.guasqui.it/{"" if l=="it" else url(l)}">\n' for l in LANGS)+'<link rel="alternate" hreflang="x-default" href="https://www.guasqui.it/">\n'
CSS='.nav-links a{white-space:nowrap;padding:.45rem .55rem}.lang-sel{background:rgba(255,255,255,.06);color:var(--text2);border:1px solid var(--line);border-radius:8px;padding:.35rem .5rem;font:inherit;font-size:.88rem;margin-left:6px;cursor:pointer}.lang-sel option{background:#070a12;color:#fff}@media (max-width:980px){.lang-li{padding:.6rem}.lang-sel{margin:0;width:100%}}\n'
def pulisci(s):
    s=re.sub(r'<link rel="alternate" hreflang=[^>]*>\n','',s)
    s=re.sub(r'^.*\.lang-sel\{.*\n','',s,flags=re.M)
    s=re.sub(r'\n *<li class="lang-li">.*?</li>','',s)
    return s.replace('@media (max-width:1360px){\n  .burger','@media (max-width:1200px){\n  .burger',1)
def costruisci(lang,tr):
    s=pulisci(open(SRC,encoding='utf-8').read()); parts,out=segs(s)
    if lang!='it':
        for k,(a,b) in enumerate(out):
            key=f's{k}'
            if key in tr:
                pre,core,post=strip_ws(parts,a,b)
                parts[a]=pre+tr[key]+post
                for i in range(a+1,b+1): parts[i]=''
        s=''.join(parts)
        hi=s.index('<body'); head,body=s[:hi],s[hi:]
        head=re.sub(r'<title>.*?</title>',lambda m:'<title>'+tr['title']+'</title>',head,flags=re.S)
        for k,v in tr.items():
            if k.startswith('meta:'):
                n=k[5:]; head=re.sub(r'(<meta (?:name|property)="'+re.escape(n)+r'" content=")[^"]*"',lambda m:m.group(1)+v.replace('"','&quot;')+'"',head)
        def fa(m):
            k='attr:'+m.group(2); return f'{m.group(1)}="{tr[k]}"' if k in tr else m.group(0)
        body=ATTR.sub(fa,body)
        i=body.index('<script>'); j=body.index('</script>',i); sc=body[i:j]
        def fj(m):
            return '["%s","%s","%s"]'%(m.group(1),tr.get('js:'+m.group(2),m.group(2)),tr.get('js:'+m.group(3),m.group(3)))
        sc=re.sub(r'\["([^"]+\.(?:png|jpg))","([^"]+)","([^"]+)"\]',fj,sc)
        sc=re.sub(r'\["([^"]+\.mp4)","([^"]+)"\]',lambda m:'["%s","%s"]'%(m.group(1),tr.get('js:'+m.group(2),m.group(2)).replace('"','\\"')),sc)
        sc=sc.replace("+' di '+","+'"+tr.get('js: di ',' di ').replace("'","")+"'+")
        body=body[:i]+sc+body[j:]
        s=head+body
        s=re.sub(r'<html lang="[^"]*"',f'<html lang="{lang}"',s,count=1)
        s=re.sub(r'(<meta property="og:url" content=")[^"]*"',lambda m:m.group(1)+f'https://www.guasqui.it/{url(lang)}"',s)
        s=re.sub(r'(<link rel="canonical" href=")[^"]*"',lambda m:m.group(1)+f'https://www.guasqui.it/{url(lang)}"',s)
    s=s.replace('</title>','</title>\n'+hreflang(),1)
    s=s.replace('</style>',CSS+'</style>',1)
    s=s.replace('@media (max-width:1200px){\n  .burger','@media (max-width:1360px){\n  .burger',1)
    s=re.sub(r'(<ul class="nav-links" id="menu">.*?)(\n    </ul>)',lambda m:m.group(1)+'\n      '+selettore(lang)+m.group(2),s,count=1,flags=re.S)
    return s
if __name__=='__main__':
    if sys.argv[1]=='estrai': estrai()
    else:
        pagine={l:costruisci(l,json.load(open(os.path.join(TR,f'tr_{l}.json'),encoding='utf-8')) if l!='it' else {}) for l in LANGS}
        for l,t in pagine.items():
            open(os.path.join(QUI,'..','INSTALLAZIONE',url(l)),'w',encoding='utf-8',newline='\n').write(t); print(url(l))
