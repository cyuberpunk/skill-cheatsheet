
/* ===== Util ===== */
var reduce=window.matchMedia&&window.matchMedia("(prefers-reduced-motion: reduce)").matches;
function $(s,r){return (r||document).querySelector(s);}
function $$(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s));}
function esc(s){return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");}
function md(s,mc){
  var out=esc(s);
  out=out.replace(/`([^`]+)`/g,"<code>$1</code>")
         .replace(/\*\*([^*]+)\*\*/g,"<b>$1</b>")
         .replace(/__([^_]+)__/g,"<u>$1</u>")
         .replace(/==([^=]+)==/g,'<mark class="m'+(mc||1)+'">$1</mark>');
  return out;
}
var SKMAP={}; SK.forEach(function(s){SKMAP[s.n]=s;});
function chipFor(n){var s=SKMAP[n];return s?CAT[s.c]:null;}
var toastEl=$("#toast"),toastT;
function toast(msg){toastEl.textContent=msg;toastEl.classList.add("show");clearTimeout(toastT);toastT=setTimeout(function(){toastEl.classList.remove("show");},1600);}
function copyText(t){
  if(navigator.clipboard&&window.isSecureContext){return navigator.clipboard.writeText(t);}
  return new Promise(function(res,rej){
    var ta=document.createElement("textarea");ta.value=t;ta.setAttribute("readonly","");ta.style.position="fixed";ta.style.opacity="0";document.body.appendChild(ta);ta.select();
    try{document.execCommand("copy")?res():rej();}catch(e){rej(e);}document.body.removeChild(ta);
  });
}
document.addEventListener("click",function(e){
  var b=e.target.closest(".copy");if(!b)return;
  var src=b.parentNode.querySelector("[data-copy-src]")||b.previousElementSibling;
  var txt=src?src.textContent:"";
  copyText(txt).then(function(){
    b.dataset.done="1";b.textContent="{{t:copied}}";toast("{{t:toast_copied}}");
    setTimeout(function(){b.dataset.done="";b.textContent="{{t:copy}}";},1400);
  },function(){toast("{{t:toast_fail}}");});
});
function cmdBlock(label,text){
  return '<div class="cmd"><div class="lab">'+esc(label)+'</div><div class="row"><pre data-copy-src>'+esc(text)+'</pre><button class="copy" type="button">{{t:copy}}</button></div></div>';
}
function srcLine(src){
  if(!src)return "";
  return '<p class="src-line">{{t:source}}: <code>'+esc(src)+'</code></p>';
}
var MODE=typeof MODE==="undefined"?"multi-skill":MODE;
function wireTabs(box,sel,onPick){
  box.addEventListener("click",function(e){var t=e.target.closest(sel);if(!t||!box.contains(t))return;onPick(+t.dataset.i,false);});
  box.addEventListener("keydown",function(e){
    var k=e.key,d=0,tabs=$$(sel,box),n=tabs.length;
    if(k==="ArrowRight"||k==="ArrowDown")d=1;else if(k==="ArrowLeft"||k==="ArrowUp")d=-1;else if(k==="Home"){d=-999;}else if(k==="End"){d=999;}else return;
    var cur=tabs.indexOf(document.activeElement);if(cur<0)return;
    e.preventDefault();
    var nx=d===-999?0:d===999?n-1:(cur+d+n)%n;
    onPick(nx,true);
  });
}

/* ===== Active nav: shift the nav with scrollLeft, without triggering page scroll ===== */
(function(){
  var links=$$(".navl a"),map={};
  links.forEach(function(a){map[a.getAttribute("href").slice(1)]=a;});
  if(!("IntersectionObserver" in window))return;
  var io=new IntersectionObserver(function(es){
    es.forEach(function(en){
      if(en.isIntersecting){
        links.forEach(function(a){a.removeAttribute("aria-current");});
        var a=map[en.target.id];
        if(a){a.setAttribute("aria-current","true");var nv=a.parentNode;nv.scrollLeft=a.offsetLeft-(nv.clientWidth-a.offsetWidth)/2;}
      }
    });
  },{rootMargin:"-40% 0px -55% 0px"});
  Object.keys(map).forEach(function(id){var el=document.getElementById(id);if(el)io.observe(el);});
})();

/* ===== 01: install and invoke per tool ===== */
(function(){
  var chips=$("#toolChips"),panel=$("#toolPanel"),cur=0;
  chips.innerHTML=TOOLS.map(function(t,i){return '<button type="button" role="tab" class="chip" id="tc'+i+'" aria-selected="'+(i===0)+'" tabindex="'+(i===0?0:-1)+'" data-i="'+i+'">'+esc(t.name)+'</button>';}).join("");
  function render(){
    var t=TOOLS[cur];
    $$(".chip",chips).forEach(function(b,i){b.setAttribute("aria-selected",i===cur);b.tabIndex=i===cur?0:-1;});
    var rows='<div class="tp-row"><b>{{t:tp_install}}</b><div>'+t.inst.map(function(x){return cmdBlock(x[0],x[1]);}).join("")+'</div></div>'+
      '<div class="tp-row"><b>{{t:tp_update}}</b><p>'+md(t.upd,3)+'</p></div>'+
      '<div class="tp-row"><b>{{t:tp_invoke}}</b><p>'+md(t.inv,2)+'</p></div>'+
      (t.note?'<div class="tp-row"><b>{{t:tp_note}}</b><p>'+md(t.note,5)+'</p></div>':'');
    panel.innerHTML='<div class="tp-h"><h3>'+esc(t.name)+'</h3><span class="lvl">'+esc(t.lvl)+'</span></div>'+rows+'<div class="tp-row"><b>{{t:tp_source}}</b><span class="tp-src">'+esc(t.src)+'</span></div>';
  }
  wireTabs(chips,".chip",function(i,focus){cur=i;render();if(focus)$$(".chip",chips)[i].focus();});
  cur=0;render();
  $("#matrixBody").innerHTML=TOOLS.map(function(t){
    return '<tr><th scope="row">'+esc(t.name)+'</th><td><code>'+esc(t.mx[0])+'</code></td><td>'+esc(t.mx[1])+'</td><td>'+esc(t.mx[2])+'</td></tr>';
  }).join("");
})();

/* ===== SVG graphs ===== */
var SVGNS="http://www.w3.org/2000/svg";
function mk(tag,attrs,parent){var e=document.createElementNS(SVGNS,tag);for(var k in attrs)e.setAttribute(k,attrs[k]);if(parent)parent.appendChild(e);return e;}
function drawGraph(svg,det,nodes,edgeFn,decoFn,first,marker){
  var byId={};nodes.forEach(function(n){byId[n.id]=n;});
  var edges=mk("g",{},svg);
  function cy(n){return n.y+n.h/2;}
  function edge(a,b){
    a=byId[a];b=byId[b];
    var x1=a.x+a.w,y1=cy(a),x2=b.x,y2=cy(b),mx=(x1+x2)/2;
    mk("path",{d:"M"+x1+" "+y1+" C"+mx+" "+y1+" "+mx+" "+y2+" "+(x2-2)+" "+y2,"class":"edge","marker-end":"url(#"+marker+")"},edges);
  }
  if(decoFn)decoFn(svg,byId,mk);
  edgeFn(edge);
  var els=[];
  nodes.forEach(function(n){
    var g=mk("g",{"class":"svg-node",tabindex:0,role:"button","aria-label":n.t+". "+n.s,"data-id":n.id},svg);
    var r=mk("rect",{x:n.x,y:n.y,width:n.w,height:n.h,rx:8,fill:n.fill,stroke:"#0d0d0d","stroke-width":1.5},g);
    if(n.dash)r.setAttribute("stroke-dasharray","6 4");
    var big=n.h>=60&&!n.dash;
    var ty,sy;
    if(n.h<=48){ty=n.y+18;sy=n.y+34;}
    else if(n.dash){ty=n.y+22;sy=n.y+40;}
    else if(big){ty=n.y+n.h/2-2;sy=n.y+n.h/2+16;}
    else{ty=n.y+22;sy=n.y+40;}
    var t=mk("text",{x:n.x+14,y:ty,"class":"ttl"},g);t.textContent=n.t;
    var s=mk("text",{x:n.x+14,y:sy,"class":"sub"},g);s.textContent=n.s;
    els.push(g);
  });
  function select(id){
    els.forEach(function(g){g.classList.toggle("sel",g.dataset.id===id);});
    var n=byId[id];
    det.innerHTML="<b>"+esc(n.t)+(n.s?": "+n.s:"")+"</b><span>"+esc(n.d)+"</span>"+srcLine(n.src);
  }
  svg.addEventListener("click",function(e){var g=e.target.closest(".svg-node");if(g)select(g.dataset.id);});
  svg.addEventListener("keydown",function(e){if((e.key==="Enter"||e.key===" ")&&e.target.classList&&e.target.classList.contains("svg-node")){e.preventDefault();select(e.target.dataset.id);}});
  select(first);
}
function edgesFrom(nodes){return function(edge){nodes.forEach(function(n){(n.to||[]).forEach(function(id){edge(n.id,id);});});};}
drawGraph($("#lifeSvg"),$("#lifeDetail"),LIFE,edgesFrom(LIFE),function(svg){
  if(LIFE_META.caption){var l=mk("text",{x:16,y:LIFE_META.captionY||204,"class":"sub"},svg);l.textContent=LIFE_META.caption;}
},LIFE_META.first,"ar1");
drawGraph($("#shipSvg"),$("#shipDetail"),SHIPG,edgesFrom(SHIPG),null,SHIP_META.first,"ar2");

/* ===== 04: penjelajah skill ===== */
var state={q:"",cat:"all",open:{}};
var qEl=$("#q"),chipsEl=$("#chips"),grid=$("#grid"),resEl=$("#resCount"),togAll=$("#toggleAll");
function counts(){var c={all:SK.length};CATS.forEach(function(k){c[k.id]=SK.filter(function(s){return s.c===k.id;}).length;});return c;}
function renderChips(){
  var c=counts();
  chipsEl.innerHTML='<button type="button" class="chip" data-c="all" aria-pressed="'+(state.cat==="all")+'">{{t:all}} <span class="n">'+c.all+'</span></button>'+
    CATS.filter(function(k){return c[k.id]>0;}).map(function(k){return '<button type="button" class="chip" data-c="'+k.id+'" aria-pressed="'+(state.cat===k.id)+'"><i class="c-'+k.id+'"></i>'+esc(k.name)+' <span class="n">'+c[k.id]+'</span></button>';}).join("");
}
function hay(s){var ex=(s.ex||[]).map(function(e){return (e.i||"")+" "+((e.o||[]).join(" "));}).join(" ");return (s.n+" "+s.d+" "+s.t+" "+s.i+" "+s.o.join(" ")+" "+ex+" "+(s.g||"")+" "+(s.cmd||"")+" "+(s.x||"")+" "+CAT[s.c].name).toLowerCase();}
function visible(){
  var q=state.q.trim().toLowerCase();
  return SK.filter(function(s){
    if(state.cat!=="all"&&s.c!==state.cat)return false;
    return !q||hay(s).indexOf(q)!==-1;
  });
}
function cardHtml(s){
  var c=CAT[s.c],open=!!state.open[s.n],id="sk-"+s.n;
  var also=(s.s||[]).filter(function(n){return SKMAP[n];}).map(function(n){return '<a role="button" tabindex="0" data-go="'+n+'">'+esc(n)+'</a>';}).join("");
  var iv=INV[s.inv]||INV.model,invlab='<span class="'+iv.c+'">'+esc(iv.t)+'</span>';
  var extras=(s.ex||[]).map(function(e){
    return '<div class="ex-extra">'+cmdBlock("{{t:more_ex}}",e.i||"")+
      (e.o&&e.o.length?'<div class="blk"><h4><span>{{t:ex_output}}</span><em>{{t:illustrative}}</em></h4><pre class="codebox">'+esc((e.o||[]).join("\n"))+'</pre></div>':'')+
      srcLine(e.src)+'</div>';
  }).join("");
  var optHtml=(s.opts&&s.opts.length)?'<div class="opts-list"><h4>{{t:opts_in_card}}</h4><ul>'+s.opts.map(function(o){return '<li><code>'+esc(o.n)+'</code> '+esc(o.d)+srcLine(o.src)+'</li>';}).join("")+'</ul></div>':'';
  var edgeHtml=(s.edges&&s.edges.length)?'<div class="edges-list"><h4>{{t:edges_in_card}}</h4><ul>'+s.edges.map(function(o){return '<li>'+esc(o.t||o.d)+srcLine(o.src)+'</li>';}).join("")+'</ul></div>':'';
  return '<article class="card'+(open?" open":"")+'" data-c="'+s.c+'" id="'+id+'">'+
   '<h3 style="font-size:inherit;font-weight:inherit;letter-spacing:0"><button class="card-btn" type="button" aria-expanded="'+open+'" aria-controls="'+id+'-b" data-n="'+s.n+'">'+
   '<span class="card-top"><span class="nm">'+esc(s.n)+'</span><span style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;justify-content:flex-end">'+(s.g?'<span class="subtle" style="font-size:14px">'+esc(s.g)+'</span>':'')+'<span class="tag c-'+s.c+'">'+esc(c.name)+'</span><svg class="chev" viewBox="0 0 20 20" aria-hidden="true"><path d="M5 8l5 5 5-5"/></svg></span></span>'+
   '<span class="d">'+md(s.d,+c.mk)+'</span>'+
   '</button></h3>'+
   (s.i?'<div class="card-prompt"><div class="lab">{{t:card_prompt}}</div><div class="cmd" style="gap:0"><div class="row" style="flex-direction:column;align-items:stretch;gap:8px"><pre class="codebox" data-copy-src>'+esc(s.i)+'</pre><div><button class="copy" type="button">{{t:copy}}</button></div></div></div>'+srcLine(s.src)+'</div>':'')+
   '<div class="card-body" id="'+id+'-b" role="region" aria-label="'+esc("{{t:card_aria}}".replace("{name}",s.n))+'">'+
    (s.t?'<div class="tr" style="grid-column:1/-1"><b>{{t:use_when}}</b><span>'+md(s.t)+'</span></div>':'')+
    '<div class="blk"><h4><span>{{t:ex_output}}</span><em>{{t:illustrative}}</em></h4><pre class="codebox">'+esc((s.o||[]).join("\n"))+'</pre></div>'+
    extras+
    optHtml+edgeHtml+
    '<div class="x"><b style="font:400 16px var(--font);color:var(--primary)">{{t:how_triggered}}</b>'+invlab+'<code>'+esc(CALL_PREFIX+s.n)+'</code><span class="subtle">'+md(s.cmd)+'</span></div>'+
    (s.x?'<div class="x"><span>'+md(s.x)+'</span></div>':'')+
    (also?'<div class="x"><b style="font:400 16px var(--font);color:var(--primary)">{{t:see_also}}</b>'+also+'</div>':'')+
   '</div></article>';
}
function render(){
  var v=visible();
  grid.innerHTML=v.length?v.map(cardHtml).join(""):'<div class="empty">'+"{{t:empty}}".replace("{q}",esc(state.q))+'</div>';
  resEl.textContent="{{t:counter}}".replace("{shown}",v.length).replace("{total}",SK.length);
  var allOpen=v.length&&v.every(function(s){return state.open[s.n];});
  togAll.textContent=allOpen?"{{t:toggle_close}}":"{{t:toggle_open}}";
  renderChips();
}
chipsEl.addEventListener("click",function(e){var b=e.target.closest(".chip");if(!b)return;state.cat=b.dataset.c;render();});
var qT;qEl.addEventListener("input",function(){clearTimeout(qT);qT=setTimeout(function(){state.q=qEl.value;render();},120);});
grid.addEventListener("click",function(e){
  var go=e.target.closest("[data-go]");if(go){openSkill(go.dataset.go);return;}
  var b=e.target.closest(".card-btn");if(!b)return;
  var n=b.dataset.n;state.open[n]=!state.open[n];
  var card=b.closest(".card");card.classList.toggle("open",state.open[n]);b.setAttribute("aria-expanded",state.open[n]);
  var v=visible(),allOpen=v.every(function(s){return state.open[s.n];});togAll.textContent=allOpen?"{{t:toggle_close}}":"{{t:toggle_open}}";
});
grid.addEventListener("keydown",function(e){var go=e.target.closest&&e.target.closest("[data-go]");if(go&&(e.key==="Enter"||e.key===" ")){e.preventDefault();openSkill(go.dataset.go);}});
togAll.addEventListener("click",function(){
  var v=visible(),allOpen=v.length&&v.every(function(s){return state.open[s.n];});
  v.forEach(function(s){state.open[s.n]=!allOpen;});render();
});
function jumpTo(el,offset){
  var y=el.getBoundingClientRect().top+window.pageYOffset-(offset||0);
  window.scrollTo({top:y,behavior:reduce?"auto":"smooth"});
}
function openSkill(n){
  state.q="";qEl.value="";state.cat="all";state.open[n]=true;render();
  var el=document.getElementById("sk-"+n);if(!el)return;
  jumpTo(el,Math.max(120,(window.innerHeight-el.offsetHeight)/2));
  var b=$(".card-btn",el);if(b)b.focus({preventScroll:true});
}
document.addEventListener("keydown",function(e){
  if(e.key==="/"&&!/^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName)&&!e.metaKey&&!e.ctrlKey){e.preventDefault();qEl.focus({preventScroll:true});qEl.select();jumpTo(document.getElementById("skill"),64);}
  if(e.key==="Escape"&&document.activeElement===qEl&&qEl.value){qEl.value="";state.q="";render();}
});
render();

/* ===== 05: pemilih tugas ===== */
(function(){
  var fs=$("#tasks"),rec=$("#rec");
  fs.insertAdjacentHTML("beforeend",TASKS.map(function(t,i){return '<div class="task"><input type="radio" name="task" id="t-'+t.id+'" value="'+i+'"'+(i===0?" checked":"")+'><label for="t-'+t.id+'">'+esc(t.l)+'</label></div>';}).join(""));
  function show(i){
    var t=TASKS[i];
    rec.innerHTML='<div><div class="eyebrow">{{t:rec_eyebrow}}</div><h3>{{t:rec_h3}} '+esc(t.l)+'</h3></div>'+
     '<ol class="seq">'+t.steps.map(function(s,j){
       var c=chipFor(s.n);
       return '<li><span class="num">'+(j+1)+'</span><div><a class="sk c-'+(c?c.id:"d")+'" role="button" tabindex="0" data-go="'+s.n+'">'+esc(s.n)+'</a><p>'+esc(s.w)+'</p></div></li>';}).join("")+'</ol>'+
     cmdBlock("{{t:rec_prompt}}",t.p)+
     srcLine(t.src)+
     '<p class="note">'+md(PICKER_NOTE)+'</p>';
  }
  fs.addEventListener("change",function(e){if(e.target.name==="task")show(+e.target.value);});
  rec.addEventListener("click",function(e){var g=e.target.closest("[data-go]");if(g)openSkill(g.dataset.go);});
  rec.addEventListener("keydown",function(e){var g=e.target.closest&&e.target.closest("[data-go]");if(g&&(e.key==="Enter"||e.key===" ")){e.preventDefault();openSkill(g.dataset.go);}});
  show(0);
})();

/* ===== 06: skenario ===== */
(function(){
  var tabs=$("#scnTabs"),chain=$("#scnChain"),det=$("#scnDetail"),cnt=$("#scnCnt"),out=$("#scnOut");
  var cur=0,step=0;
  tabs.innerHTML=SCN.map(function(s,i){return '<button type="button" role="tab" class="chip" aria-selected="'+(i===0)+'" tabindex="'+(i===0?0:-1)+'" data-i="'+i+'">'+esc((i+1)+". "+s.t)+'</button>';}).join("");
  function render(){
    var s=SCN[cur],t=s.steps[step];
    $$(".chip",tabs).forEach(function(b,i){b.setAttribute("aria-selected",i===cur);b.tabIndex=i===cur?0:-1;});
    chain.innerHTML=s.steps.map(function(x,i){return '<button type="button" role="listitem" class="cnode'+(i<step?" past":"")+'" data-s="'+i+'" '+(i===step?'aria-current="step"':'')+'><span class="num">'+(i+1)+'</span><span class="bx"><b>'+esc(x.n)+'</b><span>'+esc(x.a)+'</span></span></button>';}).join("");
    var c=chipFor(t.sk);
    det.innerHTML='<div><div class="eyebrow">'+"{{t:step_eyebrow}}".replace("{i}",step+1).replace("{n}",s.steps.length)+'</div><h4>'+esc(t.n)+(c?' <span class="tag c-'+c.id+'" style="font-size:12px;vertical-align:middle">'+esc(t.sk)+'</span>':'')+'</h4></div>'+
     '<p>'+md(t.d)+'</p>'+
     cmdBlock("{{t:scn_prompt}}",t.p)+
     srcLine(t.src||s.src)+
     '<div class="blk"><h4><span>{{t:ex_output}}</span><em>{{t:illustrative}}</em></h4><pre class="codebox" style="background:var(--surface)">'+esc(t.o)+'</pre></div>';
    cnt.textContent="{{t:step_cnt}}".replace("{i}",step+1).replace("{n}",s.steps.length);
    var p=$("#scnPrev"),n=$("#scnNext");p.disabled=step===0;n.disabled=step===s.steps.length-1;p.style.opacity=step===0?.4:1;n.style.opacity=step===s.steps.length-1?.4:1;
    out.innerHTML='<div class="panel-h"><span>{{t:scn_out_head}}</span><span>{{t:illustrative}}</span></div><div style="padding:20px;display:grid;gap:12px">'+cmdBlock("{{t:scn_open_prompt}}",s.steps[0].p)+'<pre class="codebox" style="background:var(--surface)">'+esc(s.out)+'</pre></div>';
  }
  wireTabs(tabs,".chip",function(i,focus){cur=i;step=0;render();if(focus)$$(".chip",tabs)[i].focus();});
  chain.addEventListener("click",function(e){var b=e.target.closest(".cnode");if(!b)return;step=+b.dataset.s;render();});
  $("#scnPrev").addEventListener("click",function(){if(step>0){step--;render();}});
  $("#scnNext").addEventListener("click",function(){if(step<SCN[cur].steps.length-1){step++;render();}});
  render();
})();

/* ===== 07: cheat table and legend ===== */
$("#cheatBody").innerHTML=CHEAT.map(function(r){return '<tr><th scope="row"><span class="dot c-'+r[0]+'"></span>'+esc(r[1])+'</th><td><code>'+esc(r[2])+'</code></td><td>'+esc(r[3])+'</td></tr>';}).join("");
$("#legend").innerHTML=CATS.filter(function(c){return SK.some(function(s){return s.c===c.id;});}).map(function(c){return '<span><span class="dot c-'+c.id+'"></span>'+esc(c.name)+'</span>';}).join("");
$("#printBtn").addEventListener("click",function(){window.print();});
(function(){
  var stage=$("#demoStage"),btn=$("#demoPlay");
  if(!stage||!btn)return;
  function reset(){stage.classList.remove("demo-on");}
  btn.addEventListener("click",function(){
    reset();
    requestAnimationFrame(function(){requestAnimationFrame(function(){
      stage.classList.add("demo-on");
    });});
  });
})();
</script>
</body>
</html>

/* ===== options and edge cases (single-skill page section) ===== */
(function(){
  var flags=$("#optsFlags"),edges=$("#optsEdges");
  if(!flags&&!edges)return;
  var O=typeof OPTS==="undefined"?[]:OPTS;
  var E=typeof EDGES==="undefined"?[]:EDGES;
  if(flags){
    flags.innerHTML='<div class="opts-block"><h3>{{t:opts_flags}}</h3>'+(O.length
      ?'<ul>'+O.map(function(o){return '<li><code>'+esc(o.n)+'</code> '+esc(o.d||"")+srcLine(o.src)+'</li>';}).join("")+'</ul>'
      :'<p class="subtle">{{t:opts_none_flags}}</p>')+'</div>';
  }
  if(edges){
    edges.innerHTML='<div class="edges-block"><h3>{{t:opts_edges}}</h3>'+(E.length
      ?'<ul>'+E.map(function(o){return '<li>'+esc(o.t||o.d||"")+srcLine(o.src)+'</li>';}).join("")+'</ul>'
      :'<p class="subtle">{{t:opts_none_edges}}</p>')+'</div>';
  }
})();
