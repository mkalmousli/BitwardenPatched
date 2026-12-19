import {$, ic, base, dl, rel, copied} from "./common.js";
const me=navigator.brave?"brave":/Firefox\//.test(navigator.userAgent)?"firefox":/Edg\//.test(navigator.userAgent)?"edge":"chrome";
const BROWSERS={chrome:{name:"Chrome",ext:"chrome://extensions"},brave:{name:"Brave",ext:"brave://extensions"},edge:{name:"Edge",ext:"edge://extensions"},chromium:{name:"Chromium",ext:"chrome://extensions"},firefox:{name:"Firefox",ext:"about:debugging#/runtime/this-firefox"}};
const SYSTEMS={linux:"Linux",other:"Windows or macOS"};
let browser=me,system=/Linux/.test(navigator.platform)?"linux":"other";

const command=text=>`<div class="cmd"><code>${text}</code><button class="btn alt" type="button" data-copy="${text}">${ic("copy")}Copy</button></div>`;
const steps=list=>`<ol class="steps">${list.map(s=>`<li>${s}</li>`).join("")}</ol>`;
const install=what=>`curl -fsSL ${base}install.sh | sh -s -- ${what}`;

function guide(){
  const v=rel.browser;
  if(!v)return "No browser release yet.";
  const find=re=>v.assets.find(a=>re.test(a.name)),b=BROWSERS[browser],xpi=find(/\.xpi$/),
    zip=find(browser==="firefox"?/firefox\.zip$/:/chrome\.zip$/);
  const get=(a,label)=>a?`<a class="btn" href="${dl(a)}">${ic("dl")}${label}</a>`:"Not published for this version.";
  if(browser==="firefox"&&!xpi)return `<p class="note"><b>Firefox is not ready yet.</b> It only keeps add-ons signed by Mozilla, and no signed build is published. You can try it until you close Firefox:</p>`
    +steps([get(zip,"Download zip"),"Open this address:"+command(b.ext),"Choose <b>Load Temporary Add-on</b> and pick the zip."]);
  if(system==="linux")return `<span class="pill ok">Updates itself</span>`+steps(["Paste into a terminal (it asks for your password):"+command(install(browser)),`Restart ${b.name}.`,"Done. The extension appears by itself."])
    +`<details><summary>Check or uninstall</summary>${command(install("status"))}${command(install("remove "+browser))}<p><small><a href="install.sh">Read the script</a>. Flatpak browsers are not supported.</small></p></details>`;
  if(browser==="firefox")return `<span class="pill ok">Updates itself</span>`+steps([get(xpi,"Download signed add-on"),"Open the file with Firefox, or drag it into a Firefox window.","Confirm <b>Add</b>."]);
  return `<span class="pill wait">Does not update itself</span>`+steps([get(zip,"Download zip")+" then unzip it.","Open this address:"+command(b.ext),"Switch on <b>Developer mode</b>.","Click <b>Load unpacked</b> and pick the unzipped folder."]);
}
function render(){
  const choose=(id,items,on,attrs)=>{
    $(id).innerHTML=Object.entries(items).map(([k,n])=>`<button type="button" data-k="${k}" class="${k===on?"on":""}" ${attrs(k===on)}>${n}</button>`).join("");
  };
  choose("tabs",Object.fromEntries(Object.entries(BROWSERS).map(([k,b])=>[k,b.name])),browser,on=>`role="tab" aria-selected="${on}"`);
  choose("sys",SYSTEMS,system,on=>`aria-pressed="${on}"`);
  $("bro").classList.remove("skeleton");
  $("bro").innerHTML=guide();
  document.querySelectorAll("#tabs button").forEach(el=>el.onclick=()=>{browser=el.dataset.k;render()});
  document.querySelectorAll("#sys button").forEach(el=>el.onclick=()=>{system=el.dataset.k;render()});
  document.querySelectorAll("#bro [data-copy]").forEach(el=>el.onclick=()=>navigator.clipboard.writeText(el.dataset.copy).then(()=>copied(el,ic("copy")+"Copy")));
}
function initBrowser(){
  const device=/Android/.test(navigator.userAgent)?"android":"desktop";
  document.querySelector(`[data-card="${device}"]`).classList.add("mine");
  render();
}

export {initBrowser};
