// Tarayıcı gerektirmeyen olay ve saklama denetimi: node araclar/oy_kontrol.js
const assert = require('node:assert/strict')
const vm = require('node:vm')
const fs = require('node:fs')
const script = fs.readFileSync(__dirname + '/../static/stil.js', 'utf8')
const state = new Map([['ne-giysem-panolar', '[{"ids":[1,2]}]']])
const localStorage = {
  getItem: k => state.get(k),
  setItem: (k,v) => state.set(k,v),
  removeItem: k => state.delete(k)
}
const figure = {querySelectorAll: () => [2,1].map(uid => ({dataset:{uid}}))}
const buttons = ['p','n',''].map(oy => ({
  dataset:{oy}, id:oy ? '' : 'oy-sil',
  closest: s => s==='figure' ? figure : null,
  matches: s => s==='[data-oy]' && !!oy,
  setAttribute(k,v){ this[k]=v }
}))
let click
const document = {
  querySelector: s => s==='#oy-sil' ? buttons[2] : s==='#akis' ? null : {},
  querySelectorAll: s => s==='figure [data-oy]' ? buttons.slice(0,2) : [],
  addEventListener(type, fn){ if(type==='click') click = i => fn({target:{closest:()=>buttons[i]}}) }
}
const run = () => vm.runInNewContext(script, {localStorage, document, location:{protocol:'https:'},
  setTimeout(){}, clearTimeout(){}})
run()
click(0)
assert.equal(buttons[0]['aria-pressed'],'true')
assert(document.cookie.includes('ng_oy=p1-2'))
run()
click(1)
assert.equal(buttons[0]['aria-pressed'],'false')
assert.equal(buttons[1]['aria-pressed'],'true')
assert.equal(state.get('ne-giysem-oylar'),'["n1-2"]')
click(2)
assert(!state.has('ne-giysem-oylar'))
assert(document.cookie.includes('Max-Age=0'))
assert.equal(state.get('ne-giysem-panolar'),'[{"ids":[1,2]}]')
console.log('OK')
