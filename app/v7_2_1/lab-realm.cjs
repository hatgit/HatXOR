// Load the Classic lab of hatxor_v7_2_1.html into a VM with small DOM doubles.
// Logic only: the doubles measure no layout or paint.
'use strict';
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
module.exports=function labRealm(){
const embedded=true;
const html=JSON.parse(fs.readFileSync(path.resolve(__dirname,'../../editions/hatxor_v7_2_1.html'),'utf8').match(/const classicSource=("(?:[^"\\]|\\.)*")/)[1]);
const noop=()=>{};
const cx=new Proxy({measureText:t=>({width:t.length*7}),createImageData:(w,h)=>({data:new Uint8ClampedArray(w*h*4)}),
  createLinearGradient:()=>cx,createRadialGradient:()=>cx},{get:(t,k)=>t[k]??noop});
const elements=new Map(),tags=[];
function element(tag,attrs=''){
 const o={tagName:tag.toUpperCase(),style:{},dataset:{},children:[],attributes:{},classList:{add:noop,remove:noop,toggle:noop,contains:()=>false},
  showModal(){this.open=true},close(){this.open=false},value:'',innerHTML:'',textContent:'',clientWidth:900,clientHeight:620,listeners:{},addEventListener(name,callback){this.listeners[name]=callback},focus:noop,after:noop,
  setAttribute(k,v){this.attributes[k]=v},removeAttribute(k){delete this.attributes[k]},
  getBoundingClientRect:()=>({width:880,height:620,left:0,top:0}),getContext:()=>cx,scrollIntoView:noop,
  append(...nodes){this.children.push(...nodes)},appendChild(n){this.append(n)},replaceChildren(...nodes){this.children=nodes},
  click(){if(!this.disabled)return this.onclick?.({target:this})},
  querySelectorAll(q){return this.children.filter(n=>n.tagName===q.toUpperCase())},
  querySelector(q){return this.querySelectorAll(q)[0]||element('span')}};
 for(const [,k,v] of attrs.matchAll(/([\w-]+)="([^"]*)"/g)){
   if(k.startsWith('data-'))o.dataset[k.slice(5)]=v;else if(k==='id'||k==='value')o[k]=v;
 }
 if(o.id)elements.set(o.id,o);return o;
}
for(const [,tag,attrs] of html.split('<script>')[0].matchAll(/<([a-z0-9]+)\b([^>]*)>/gi))tags.push(element(tag,attrs));
const byId=id=>elements.get(id);
if(embedded){
  const label=element('label');
  label.parentElement={nextElementSibling:element('div')};
  byId('t_multi').parentElement=label;
  byId('t_useP').previousElementSibling=element('span');
}
const doc={body:element('body'),addEventListener:noop,createElement:element,getElementById:byId,querySelector:()=>element('div'),
 querySelectorAll(q){
   const attr=q.match(/^\[data-([\w]+)\]$/);
   return attr?tags.filter(t=>attr[1] in t.dataset):[];
 }};
const sandbox={document:doc,console,crypto,performance,Blob,TextEncoder,TextDecoder,URL,Event,
  setTimeout,clearTimeout,requestAnimationFrame:()=>1,cancelAnimationFrame:noop,
  matchMedia:()=>({matches:false,addEventListener:noop}),getComputedStyle:()=>({getPropertyValue:()=>'#ffffff'}),
  dispatchEvent:noop,addEventListener:noop,Path2D:function(){return cx},navigator:{},devicePixelRatio:1};
sandbox.window=sandbox;
const realm=vm.createContext(sandbox);
const run=source=>vm.runInContext(source,realm,{filename:'classic.js'});
for(const [,js] of html.matchAll(/<script>([\s\S]*?)<\/script>/g))run(js);
return {sandbox,realm,run};
};
