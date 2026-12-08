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
function showStatus(){
  for(const [k] of CLIENTS) if(rel[k]) $("v-"+k).textContent="Version "+ver(rel[k].tag);
  const signed=rel.browser?.assets.some(a=>a.name.endsWith(".xpi"));
  const draw=lists=>{
    $("board").classList.remove("skeleton");
    $("board").innerHTML=CLIENTS.map(([k,name,,pattern],i)=>compare(k==="browser"?"Chrome, Brave, Edge":name,rel[k]?.tag,lists[i],pattern)).join("")
      +(signed?compare("Firefox",rel.browser.tag,lists[2],CLIENTS[2][3]):tile("Firefox","off","Not available","Waiting for a Mozilla-signed build."));
  };
  draw([]);
  Promise.all(CLIENTS.map(c=>releases(c[2]))).then(draw);
}

export {showStatus};
