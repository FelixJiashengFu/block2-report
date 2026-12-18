(function(){
const zh=document.getElementById("L-zh"),en=document.getElementById("L-en"),fab=document.getElementById("langfab");
const T={zh:"block2 深度研究报告",en:"block2: an in-depth research report"};
function cur(){return en.hidden?"zh":"en"}
function set(l,keep){
  const was=cur();
  zh.hidden=l!=="zh";en.hidden=l!=="en";
  document.documentElement.lang=l==="en"?"en":"zh-CN";
  document.title=T[l];
  for(const b of document.querySelectorAll(".seg button"))b.setAttribute("aria-pressed",String(b.dataset.lang===l));
  fab.textContent=l==="en"?"中文":"EN";
  fab.setAttribute("aria-label",l==="en"?"切换到中文":"Switch to English");
  try{localStorage.setItem("b2lang",l)}catch(e){}
  if(!keep&&was!==l){
    const h=location.hash.slice(1);let t="";
    if(h){t=l==="en"?(h.startsWith("en-")?h:"en-"+h):(h.startsWith("en-")?h.slice(3):h)}
    const el=t&&document.getElementById(t);
    if(el){history.replaceState(null,"","#"+t);el.scrollIntoView()}else{window.scrollTo(0,0)}
  }
}
let l=null;
try{l=localStorage.getItem("b2lang")}catch(e){}
if(location.hash.startsWith("#en-"))l="en";
if(l!=="zh"&&l!=="en")l=(navigator.language||"zh").toLowerCase().startsWith("zh")?"zh":"en";
set(l,true);
if(location.hash){const el=document.getElementById(location.hash.slice(1));if(el)el.scrollIntoView()}
for(const b of document.querySelectorAll(".seg button"))b.addEventListener("click",()=>set(b.dataset.lang));
fab.addEventListener("click",()=>set(cur()==="en"?"zh":"en"));
})();
