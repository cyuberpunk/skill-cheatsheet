
/* ===== boot.js: language and theme. Shared by every language; runs after the APP.<lang> scripts. =====
   Default language = the first one built (en), default theme = dark. ?lang=id&theme=light in the URL wins, then the saved choice. */
(function(){
  var root=document.getElementById("app"),de=document.documentElement,LANGS=Object.keys(APP),DEF=LANGS[0];
  function pick(k,def,ok){
    try{var q=new URLSearchParams(location.search).get(k);if(ok(q))return q;var s=localStorage.getItem("skc-"+k);if(ok(s))return s;}catch(e){}
    return def;
  }
  var lang=pick("lang",DEF,function(v){return !!v&&!!APP[v];});
  var theme=pick("theme","dark",function(v){return v==="dark"||v==="light";});
  function save(k,v){try{localStorage.setItem("skc-"+k,v);}catch(e){}}
  function press(){
    Array.prototype.forEach.call(document.querySelectorAll("[data-set-lang]"),function(b){b.setAttribute("aria-pressed",b.dataset.setLang===lang);b.hidden=!APP[b.dataset.setLang];});
    Array.prototype.forEach.call(document.querySelectorAll("[data-set-theme]"),function(b){b.setAttribute("aria-pressed",b.dataset.setTheme===theme);});
    var seg=document.querySelector("[data-set-lang]");if(seg&&LANGS.length<2)seg.parentNode.hidden=true;
  }
  function setTheme(t){theme=t;de.setAttribute("data-theme",t);press();}
  function mount(l){
    var y=window.pageYOffset;
    var C=window.SKC_CLEAN||[];while(C.length)C.pop()();
    lang=l;
    root.innerHTML=document.getElementById("L-"+l).innerHTML;
    de.lang=l;
    if(META[l]){document.title=META[l].title;var md=document.querySelector('meta[name="description"]');if(md)md.setAttribute("content",META[l].desc);}
    APP[l]();
    setTheme(theme);
    if(y)window.scrollTo(0,y);
  }
  document.addEventListener("click",function(e){
    var b=e.target.closest("[data-set-lang],[data-set-theme]");if(!b)return;
    if(b.dataset.setLang&&b.dataset.setLang!==lang){save("lang",b.dataset.setLang);mount(b.dataset.setLang);}
    else if(b.dataset.setTheme){save("theme",b.dataset.setTheme);setTheme(b.dataset.setTheme);}
  });
  window.SKC={mount:mount,setTheme:setTheme,lang:function(){return lang;},theme:function(){return theme;}};
  mount(lang);
})();
