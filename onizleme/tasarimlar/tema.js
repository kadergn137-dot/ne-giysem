const media=matchMedia('(prefers-color-scheme: dark)'), key='ng-prototip-tema';
function read(k,fallback){try{return localStorage.getItem(k)||fallback}catch{return fallback}}
function write(k,value){try{localStorage.setItem(k,value)}catch{}}
let theme=read(key,'system');
function paint(value){
 theme=['light','dark','system'].includes(value)?value:'system';
 document.documentElement.dataset.mode=theme==='system'?(media.matches?'dark':'light'):theme;
 document.querySelectorAll('[data-theme]').forEach(el=>el.setAttribute('aria-pressed',el.dataset.theme===theme));
}
paint(theme);
media.addEventListener('change',()=>paint(theme));
window.addEventListener('storage',e=>{if(e.key===key)paint(e.newValue)});
window.addEventListener('message',e=>{if(e.source===parent&&parent!==window&&e.data?.ngTheme)paint(e.data.ngTheme)});
document.addEventListener('click',e=>{
 const b=e.target.closest('[data-theme]');
 if(!b)return;
 paint(b.dataset.theme);write(key,theme);
 document.querySelectorAll('iframe').forEach(f=>f.contentWindow.postMessage({ngTheme:theme},'*'));
 if(parent!==window)parent.postMessage({ngChoice:theme},'*');
});
document.addEventListener('DOMContentLoaded',()=>paint(theme));