#!/usr/bin/env python3
"""Fabrique les pages du site à partir de tools/src/*.txt.
Usage : python3 tools/build.py versets.json meta.json gabarit.html   (versets : dépôt al-mushaf)
Le gabarit est tools/gabarit.html."""
import re,json,sys,hashlib,os,html
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V=json.load(open(sys.argv[1]));S=json.load(open(sys.argv[2]))['surahs']
V=iter(V);V=[[next(V) for _ in range(x['v'])] for x in S]
G=open(R+'/tools/gabarit.html').read()
BOOK='Exposé de l’unicité'
def nz(w):
    w=re.sub('[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed\u0640\u08d0-\u08ff]','',w)
    w=re.sub('[اأإآٱءئؤ]',lambda m:{'ئ':'ي','ؤ':'و'}.get(m[0],''),w)
    return w.replace('ى','ي')
def verse(spec):
    p=spec.split('|');s,a=p[0].split(':');s=int(s);a=[int(x) for x in a.split('-')];b=a[-1];a=a[0]
    toks=[]
    for n in range(a,b+1):
        if n>a:toks.append('۝')
        toks+=[w for w in V[s-1][n-1][0].replace('۞','').replace('۩','').split()]
    norm=[nz(w) for w in toks]
    def find(q,frm):
        q=[nz(x) for x in q.split()]
        for i in range(frm,len(norm)-len(q)+1):
            if norm[i:i+len(q)]==q:return i,i+len(q)
        raise SystemExit(f'introuvable {spec} {q} dans {norm}')
    i,j=0,len(toks)
    if len(p)>1:
        i,k=find(p[1],0);j=find(p[2],i)[1]
    nm=S[s-1]['tr'].replace("'",'’')
    ref=f'Sourate {nm} ({s}), '+(f'verset {a}' if a==b else f'versets {a}-{b}')
    return '﴿'+' '.join(toks[i:j])+'﴾',ref
def fr(t):
    t=html.escape(t,quote=False).replace("'",'’').replace('...','…')
    t=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',t)
    t=re.sub(r'« ','«\u00a0',t);t=re.sub(r' ([»:;?!])','\u00a0\\1',t)
    return t
maj=lambda s:s[0].upper()+s[1:]
pages=[];saut=False
for f in ('s1.txt','s2.txt'):
    for l in open(R+'/tools/src/'+f).read().split('\n'):
        l=l.strip()
        if not l:continue
        if re.match(r'%\d+$',l):saut=True;continue  # changement de page dans l'imprimé
        if saut and pages and pages[-1][1]:
            d=pages[-1][1][-1]
            if not re.match(r'[@VATP] |@|## |- ',l) and not re.match(r'[VATP] |## ',d) and not (len(pages[-1][1])>1 and pages[-1][1][-2].startswith('V ')) and not re.search(r'[.:!?»]$',d):
                if '-v' in sys.argv:print('raccord :',d[-45:],'||',l[:45])
                pages[-1][1][-1]=d+' '+l;saut=False;continue
        saut=False
        if l[0]=='@':pages.append((l[1:].split('|'),[]))
        else:pages[-1][1].append(l)
def body(ls):
    out=[];notes=[]
    def nt(t):
        def r(m):
            notes.append(m[1]);n=len(notes)
            return f'\x01{n}\x02'
        t=fr(re.sub(r'\[\^(.+?)\](?=[.,;: ]|$)',r,t))
        return re.sub('\x01(\\d+)\x02',r'<sup><a data-n="\1" role="button" tabindex="0" aria-label="Note \1">\1</a></sup>',t)
    i=0
    while i<len(ls):
        l=ls[i]
        if l.startswith('V '):
            ar,ref=verse(l[2:]);out.append(f'<div class="ar" lang="ar">{ar}</div><div class="tr">{nt("« "+ls[i+1]+" »")if not re.search("«",ls[i+1]) else nt("« "+re.sub("« ?","“",ls[i+1]).replace(" »","”").replace("““","“")+" »")}<span class="ref">{ref}</span></div>');i+=2;continue
        if l.startswith('A '):
            out.append(f'<div class="ar" lang="ar">{l[2:]}</div>')
        elif l.startswith('T '):out.append(f'<div class="tr">{nt(l[2:])}</div>')
        elif l.startswith('P '):
            x,y=l[2:].split('|');out.append(f'<div class="ar poem" lang="ar"><div><span>{x}</span><span>{y}</span></div></div>')
        elif l.startswith('## '):out.append(f'<h3>{nt(l[3:])}</h3>')
        elif l.startswith('- '):out.append(f'<p class="it">{nt(l[2:])}</p>')
        else:out.append(f'<p>{nt(l)}</p>')
        i+=1
    out+= [f'<div id="n{k}" hidden><p>{fr(n)}</p></div>' for k,n in enumerate(notes,1)]
    return ''.join(out)
NOTE='''<p>Cette traduction suit la sixième édition arabe de « Bayân at-Tawhîd » (1426 H / 2005), de l’introduction de l’auteur (p. 3) à la fin de la troisième allocution (p. 95). La table des matières imprimée est remplacée par le sommaire.</p><h3>Présentation</h3><p class="it">Le livre réunit trois allocutions du Cheikh. Il ne commente pas le texte d’un autre auteur : il n’y a donc pas de texte de base (matn) distinct de l’explication.</p><p class="it">Les versets, les hadiths et les paroles rapportées sont donnés en arabe dans un bloc séparé, puis traduits dans un paragraphe distinct.</p><p class="it">Le texte arabe des versets provient du Mushaf numérique (lecture de Hafs), et leur référence est placée sous la traduction. Lorsqu’un passage couvre plusieurs versets, un signe de fin de verset les sépare.</p><p class="it">Les hadiths ont été vocalisés pour la lecture ; leurs termes sont ceux de l’édition arabe. Celle-ci ne comporte pas de notes de bas de page : les sources ne sont indiquées que lorsque l’auteur les mentionne.</p><p class="it">Les titres des trois allocutions sont ceux de l’auteur. L’édition arabe ne les subdivise pas : les titres des parties 1.1 à 1.7 et 2.1 à 2.10, ainsi que les intertitres, ont été ajoutés pour faciliter la lecture.</p><p class="it">Les mots entre crochets [ ] sont ajoutés pour la clarté du français. Les notes signalées par un numéro sont du traducteur.</p><h3>Anomalies de l’imprimé</h3><p>Trois passages mal imprimés (p. 24, 31 et 88) sont signalés par une note à l’endroit concerné. Les références des versets de l’imprimé ont été vérifiées : aucune erreur n’a été relevée.</p><h3>Termes</h3><p class="it">« Unicité » traduit tawhîd ; « association » traduit chirk ; « adoration » traduit ʿibâda ; « seigneurie » traduit rubûbiyya ; « divinité » traduit ulûhiyya.</p><p class="it">Le mot tâghût est conservé ; l’auteur le définit dans la partie 2.2.</p><p>Les traductions des versets sont une approche du sens et ne remplacent pas le texte arabe.</p>'''
pages.insert(1,(['note-traduction','Préliminaires','Note sur la traduction','✦','Préliminaires'],None))
toc='<a data-p="index" href="index.html"><span class="no">⌂</span><span class="tt">Couverture</span></a>';g=None
G3={'La réalité de l\'unicité et de l\'association':'Première allocution : ','L\'unicité des messagers et ce qui la contredit':'Deuxième allocution : ','Clarification du sens de l\'association à Allah':'Troisième allocution'}
for h,_ in pages:
    if h[4]!=g:
        g=h[4];pre=G3.get(g,'');lab=pre+(g[0].lower()+g[1:] if pre.endswith(': ') else ('' if pre else g))
        toc+=f'<div class="grp">{fr(lab)}</div>'
    toc+=f'<a data-c data-p="{h[0]}" href="{h[0]}.html"><span class="no">{h[3]}</span><span class="tt">{fr(h[2])}</span><i class="mini"><b></b></i></a>'
def page(slug,title,where,art):
    return G.replace('@@SLUG@@',slug).replace('@@TITLE@@',title).replace('@@WHERE@@',where).replace('@@TOC@@',toc).replace('@@ART@@',art)
cover=open(R+'/tools/couverture.html').read()
open(R+'/index.html','w').write(page('index',BOOK,'Couverture',cover))
for k,(h,ls) in enumerate(pages):
    prev=pages[k-1][0][0] if k else 'index';nxt=pages[k+1][0][0] if k+1<len(pages) else None
    bar=f'<div class="bar"><a href="{prev}.html">← Précédent</a><button class="act" data-add>Poser un marque-page</button>'+(f'<a href="{nxt}.html">Suivant →</a>' if nxt else '<a href="index.html">Couverture →</a>')+'</div>'
    b=NOTE if ls is None else body(ls)
    open(f'{R}/{h[0]}.html','w').write(page(h[0],f'{fr(h[2])} — {BOOK}',fr(h[2]),f'<div class="num">{fr(h[1].split(" : ")[0])}</div>'+(f'<p class="tl" style="text-align:center;margin:6px 0"><em>{fr(maj(h[1].split(" : ")[1]))}</em></p>' if " : " in h[1] else "")+f'<h1>{fr(h[2])}</h1>{b}{bar}'))
files=['./']+sorted(os.path.relpath(os.path.join(d,f),R) for d,s,fs in os.walk(R) for f in fs if not re.match(r'(\.git|apk|tools)',os.path.relpath(d,R)) and f not in('sw.js','README.md','.nojekyll'))
sw=open(R+'/sw.js').read();H=hashlib.sha256()
for f in files[1:]:H.update(open(R+'/'+f,'rb').read())
sw=re.sub(r"C=P\+'\w+'",f"C=P+'{H.hexdigest()[:12]}'",sw,count=1)
sw=re.sub(r'const FILES=\[.*?\];',lambda m:'const FILES='+json.dumps(files,ensure_ascii=False)+';',sw,count=1,flags=re.S)
open(R+'/sw.js','w').write(sw);print(len(pages),'pages',len(files),'fichiers')
