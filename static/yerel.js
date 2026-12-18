// Bozuk kayıtlar yedeklenemezse üzerine yazmaya izin verme.
function yerelOku(storage,key,empty,valid){
  const raw=storage.getItem(key);
  if(raw===null||raw===undefined)return empty;
  try{
    const value=JSON.parse(raw);
    if(valid(value))return value;
  }catch{}
  const backup=key+'.recovery';
  storage.setItem(backup+'.'+Date.now(),raw);
  storage.removeItem(key);
  if(typeof document!=='undefined'){
    const msg=document.createElement('p');
    msg.setAttribute('role','alert');
    msg.textContent='Bir kayıt okunamadı. Aslı bu tarayıcıda yedeklendi.';
    document.querySelector('main')?.prepend(msg);
  }
  return empty;
}
if(typeof module!=='undefined')module.exports=yerelOku;
