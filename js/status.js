import {$, rel} from "./common.js";
const CLIENTS=[["android","Android","bitwarden/android",/-bwpm$/],["desktop","Computer","bitwarden/clients",/^desktop-v/],["browser","Browser","bitwarden/clients",/^browser-v/]];
const ver=t=>t.replace(/^browser-|^desktop-|-bwpm$/g,"");
const repos={};
// One request per upstream repository; null when GitHub is unreachable or rate limited.
const releases=repo=>repos[repo]||=fetch(`https://api.github.com/repos/${repo}/releases?per_page=60`)
  .then(r=>r.ok?r.json():null).catch(()=>null);

function tile(name,state,label,line){
  return `<div class="tile ${state}"><b>${name}</b><span class="pill ${state}">${label}</span><small>${line}</small></div>`;
}
function compare(name,mine,list,pattern){
  if(!mine)return tile(name,"off","Not available","No release published yet.");
  const official=Array.isArray(list)&&list.find(r=>!r.prerelease&&pattern.test(r.tag_name))?.tag_name;
  if(!official)return tile(name,"unknown","Could not check",`Published here: ${ver(mine)}`);
  return official===mine?tile(name,"ok","&#10003; Up to date",`${ver(mine)}, same as official`)
    :tile(name,"wait","Update on the way",`Here: ${ver(mine)}. Official: ${ver(official)}`);
}
let builds={};
// A failing build outranks everything else: say so and link to the log.
function failing(name,k){
  const b=builds[k];
  return b&&!b.ok?tile(name,"off","&#10007; Build failing",`${rel[k]?"Still offering "+ver(rel[k].tag)+". ":""}<a href="${b.url}">See the log</a>`):"";
}
function showStatus(){
  for(const [k] of CLIENTS) if(rel[k]) $("v-"+k).textContent="Version "+ver(rel[k].tag);
  const signed=rel.browser?.assets.some(a=>a.name.endsWith(".xpi"));
  const draw=lists=>{
    $("board").classList.remove("skeleton");
    const bad=CLIENTS.filter(([k])=>builds[k]&&!builds[k].ok);
    $("alert").hidden=!bad.length;
    $("alert").textContent=bad.length?`Build failing: ${bad.map(c=>c[1]).join(", ")}. Downloads below are the last good versions.`:"";
    $("board").innerHTML=CLIENTS.map(([k,name,,pattern],i)=>{const n=k==="browser"?"Chrome, Brave, Edge":name;return failing(n,k)||compare(n,rel[k]?.tag,lists[i],pattern)}).join("")
      +(failing("Firefox","browser")||(signed?compare("Firefox",rel.browser.tag,lists[2],CLIENTS[2][3]):tile("Firefox","off","Not available","Waiting for a Mozilla-signed build.")));
  };
  let upstream=[];
  draw(upstream);
  fetch(new URL("data/status.json",document.baseURI),{cache:"no-cache"}).then(r=>r.ok?r.json():{}).then(d=>{builds=d;draw(upstream)}).catch(()=>{});
  Promise.all(CLIENTS.map(c=>releases(c[2]))).then(lists=>draw(upstream=lists));
}

export {showStatus};
