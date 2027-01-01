/* Lowtide site stats: page views + store button clicks. No cookies, no storage, no IP. Stored: page, device type (android/ios/other), referring site, utm source, language. */
(function(){
var SB="https://ldhlguogzvajrakgsqga.supabase.co/rest/v1/rpc/site_hit",K="sb_publishable_IRhRSxIL23BigSGPsKMJ1Q_Lpb7UILi";
if(/^(localhost|127\.)/.test(location.hostname))return;
var ua=navigator.userAgent,os=/android/i.test(ua)?"android":(/iphone|ipad|ipod/i.test(ua)||(/Macintosh/.test(ua)&&navigator.maxTouchPoints>1))?"ios":"other";
var ref=null;try{var h=document.referrer?new URL(document.referrer).hostname:"";if(h&&h!=location.hostname)ref=h.replace(/^www\./,"");}catch(e){}
var p=new URLSearchParams(location.search),src=p.get("utm_source")||p.get("ref")||null;if(src&&p.get("utm_campaign"))src+=" "+p.get("utm_campaign");
var lang=(document.documentElement.getAttribute("data-lang")||document.documentElement.lang||"").slice(0,2);
var page=location.pathname.replace(/\.html$/,"").replace(/\/index$/,"/")||"/";
function send(kind,target){try{fetch(SB,{method:"POST",keepalive:true,headers:{"apikey":K,"Content-Type":"application/json"},
 body:JSON.stringify({kind:kind,page:page,target:target||null,os:os,ref:ref,src:src,lang:lang})});}catch(e){}}
if(document.readyState==="complete")send("view");else addEventListener("load",function(){setTimeout(function(){send("view");},500);});
document.addEventListener("click",function(e){var h=e.target.closest&&e.target.closest("[data-hit]");if(h){send("click",h.getAttribute("data-hit"));return;}var a=e.target.closest&&e.target.closest("a[href]");if(!a)return;var u=a.href,t=null;
 if(/play\.google\.com|\/android(\.html)?(\?|$)/.test(u))t="android";
 else if(/testflight\.apple\.com|apps\.apple\.com|\/(iphone|beta)(\.html)?(\?|$)/.test(u))t="iphone";
 else if(/\/(bedrijven|companies)(\.html)?([?#]|$)/.test(u))t="bedrijven";
 else if(/^mailto:/.test(u))t="mail";
 else if(/whatsapp/.test(u))t="whatsapp";
 if(t)send("click",t);},true);
/* Homepage intro: which choice on "Wie wil je helpen?" and the minutes on the slider. Only that number, no person. */
var IA="https://ldhlguogzvajrakgsqga.supabase.co/rest/v1/rpc/intro_hit";
window.ltIntro=function(kind,who,min,moved){try{fetch(IA,{method:"POST",keepalive:true,headers:{"apikey":K,"Content-Type":"application/json"},
 body:JSON.stringify({kind:kind,who:who||null,min:min==null?null:Math.round(min),moved:!!moved,os:os,lang:(document.documentElement.getAttribute("data-lang")||document.documentElement.lang||"").slice(0,2)})});}catch(e){}};
})();
