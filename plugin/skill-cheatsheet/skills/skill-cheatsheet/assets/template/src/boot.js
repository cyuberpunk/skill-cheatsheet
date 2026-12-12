
/* ===== boot.js: language and theme. Shared by every language; runs after the APP.<lang> scripts. =====
   Languages = the order build.py wrote (src/langs.json); the first is the default. Theme default = dark.
   ?lang=xx&theme=light in the URL wins, then the saved choice. The language switch is built here from that list,
   one button per language with its code in capitals, and hidden when the page has one language. */
(function(){
  var root=document.getElementById("app"),de=document.documentElement,LANGS=Object.keys(APP),DEF=LANGS[0];
  function pick(k,def,ok){
    try{var q=new URLSearchParams(location.search).get(k);if(ok(q))return q;var s=localStorage.getItem("skc-"+k);if(ok(s))return s;}catch(e){}
    return def;
  }
  var lang=pick("lang",DEF,function(v){return !!v&&!!APP[v];});
  var theme=pick("theme","dark",function(v){return v==="dark"||v==="light";});
  function save(k,v){try{localStorage.setItem("skc-"+k,v);}catch(e){}}
  function switcher(){
    Array.prototype.forEach.call(document.querySelectorAll("[data-lang-switch]"),function(box){
      box.innerHTML=LANGS.map(function(l){var nm=(META[l]&&META[l].name)||l;return '<button type="button" data-set-lang="'+l+'" lang="'+l+'" title="'+nm.replace(/"/g,"&quot;")+'">'+l.split("-")[0].toUpperCase()+'</button>';}).join("");
      box.hidden=LANGS.length<2;
    });
  }
  function press(){
    Array.prototype.forEach.call(document.querySelectorAll("[data-set-lang]"),function(b){b.setAttribute("aria-pressed",b.dataset.setLang===lang);});
    Array.prototype.forEach.call(document.querySelectorAll("[data-set-theme]"),function(b){b.setAttribute("aria-pressed",b.dataset.setTheme===theme);});
  }
  function setTheme(t){theme=t;de.setAttribute("data-theme",t);press();}
  function mount(l){
    var y=window.pageYOffset;
    var C=window.SKC_CLEAN||[];while(C.length)C.pop()();
    lang=l;
    root.innerHTML=document.getElementById("L-"+l).innerHTML;
    de.lang=l;
    if(META[l]){document.title=META[l].title;var md=document.querySelector('meta[name="description"]');if(md)md.setAttribute("content",META[l].desc);}
    switcher();
    APP[l]();
    setTheme(theme);
    if(y)window.scrollTo(0,y);
  }
  document.addEventListener("click",function(e){
    var b=e.target.closest("[data-set-lang],[data-set-theme]");if(!b)return;
    if(b.dataset.setLang&&b.dataset.setLang!==lang){save("lang",b.dataset.setLang);mount(b.dataset.setLang);}
    else if(b.dataset.setTheme){save("theme",b.dataset.setTheme);setTheme(b.dataset.setTheme);}
  });
  window.SKC={mount:mount,setTheme:setTheme,langs:LANGS,lang:function(){return lang;},theme:function(){return theme;}};
  mount(lang);
})();
