import re, json, sys, os
R=os.path.dirname(os.path.abspath(__file__))+'/'
zh=open(R+'index.zh-only.html',encoding='utf-8').read()
head=zh[:zh.index('<body>')+len('<body>')]
zbody=zh[zh.index('<header'):zh.index('<script src="https://cdnjs')]
tail=zh[zh.index('<script src="https://cdnjs'):]
en=''.join(open(R+f'en{i}.html',encoding='utf-8').read() for i in range(1,6))
# fix duplicate id: glossary tbody vs svg gradient
zbody=zbody.replace('<tbody id="gl">','<tbody id="glos">')
en=en.replace('<tbody id="gl">','<tbody id="glos">')
ids=set(re.findall(r'\bid="([^"]+)"',en))
en=re.sub(r'\bid="([^"]+)"',lambda m:f'id="en-{m.group(1)}"',en)
en=re.sub(r'href="#([^"]+)"',lambda m:f'href="#en-{m.group(1)}"' if m.group(1) in ids else m.group(0),en)
en=re.sub(r'url\(#([^)]+)\)',lambda m:f'url(#en-{m.group(1)})',en)
en=re.sub(r'(marker-(?:end|start|mid)=")url',r'\1url',en)
# head tweaks
head=head.replace('<html lang="zh-CN">','<html lang="zh-CN">',1)
m=re.search(r'<meta name="claude:search" content="([^"]*)">',head)
head=head.replace(m.group(0),'<meta name="claude:search" content="'+m.group(1)+' 页面顶部可在中文和英文之间切换（中/EN），英文版内容完整对应。 A Chinese/English bilingual in-depth report on block2 with a language toggle.">')
css='''
.langbar{display:flex;justify-content:flex-end;padding:8px max(5vw,16px) 0}
.seg{display:inline-flex;border:1px solid var(--rule);border-radius:8px;overflow:hidden}
.seg button{min-height:44px;min-width:64px;padding:0 14px;border:0;background:var(--bg);color:var(--ink);font:15px system-ui,"PingFang SC","Microsoft YaHei",sans-serif;cursor:pointer}
.seg button[aria-pressed=true]{background:var(--blue);color:#fff;font-weight:600}
.seg button:focus-visible{outline:2px solid var(--blue);outline-offset:-3px}
.langfab{position:fixed;right:max(14px,env(safe-area-inset-right,0px));bottom:max(14px,env(safe-area-inset-bottom,0px));z-index:9;min-height:44px;min-width:56px;padding:0 14px;border-radius:22px;border:1px solid var(--rule);background:var(--bg);color:var(--ink);font:600 15px system-ui,"PingFang SC",sans-serif;box-shadow:0 2px 10px rgb(0 0 0 / .18);cursor:pointer}
.langfab:focus-visible{outline:2px solid var(--blue)}
[hidden]{display:none!important}
'''
head=head.replace('</style>',css+'</style>',1)
bar='''<div class="langbar"><div class="seg" role="group" aria-label="语言 / Language"><button type="button" data-lang="zh" aria-pressed="true">中文</button><button type="button" data-lang="en" aria-pressed="false">EN</button></div></div>
<button type="button" class="langfab" id="langfab" aria-label="Switch to English">EN</button>
'''
body=bar+'<div id="L-zh" lang="zh-CN">\n'+zbody+'</div>\n<div id="L-en" lang="en" hidden>\n'+en+'</div>\n\n'
# ---- script changes
s=tail
s=s.replace('document.getElementById("gl").innerHTML=gl.map','document.getElementById("glos").innerHTML=gl.map')
en_js=open(R+'en_js.js',encoding='utf-8').read()
s=s.replace('for(const pre of document.querySelectorAll(".cb pre")){', en_js+'\nfor(const pre of document.querySelectorAll(".cb pre")){')
s=s.replace('''  const b=document.createElement("button");b.type="button";b.textContent="复制";
  b.addEventListener("click",()=>{navigator.clipboard.writeText(pre.innerText).then(()=>{b.textContent="已复制";setTimeout(()=>b.textContent="复制",1600)}).catch(()=>{b.textContent="请手动选取"})});''','''  const E=!!pre.closest("#L-en"),t0=E?"Copy":"复制",t1=E?"Copied":"已复制",t2=E?"Select manually":"请手动选取";
  const b=document.createElement("button");b.type="button";b.textContent=t0;
  b.addEventListener("click",()=>{navigator.clipboard.writeText(pre.innerText).then(()=>{b.textContent=t1;setTimeout(()=>b.textContent=t0,1600)}).catch(()=>{b.textContent=t2})});''')
assert 'const E=!!pre' in s and 'EN_TABLES' in s and '"glos"' in s
toggle=open(R+'toggle.js',encoding='utf-8').read()
s=s.replace('</script>\n</body>','</script>\n<script>\n'+toggle+'\n</script>\n</body>')
out=head+'\n'+body+s
open(os.path.join(R,'..','index.html'),'w',encoding='utf-8').write(out)
print(len(out))
