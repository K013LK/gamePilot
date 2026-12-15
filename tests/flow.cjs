// State-machine smoke test using fake canvas and time. No GPU or actual browser input.
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const script=fs.readFileSync(__dirname+'/../Relay02.html','utf8').split('<script>')[1].split('</script>')[0];
const noop=()=>{}, graphics=new Proxy({createLinearGradient:()=>({addColorStop:noop}),getShaderParameter:()=>true,getProgramParameter:()=>true},{get:(o,k)=>o[k]??noop});
const els={},listeners={};
function element(id){return els[id]??={value:id==='seed'?'274':'5',checked:true,selectedIndex:0,getContext:()=>graphics,blur:noop,clientHeight:540,clientWidth:960}}
let next,now=0,saved;
const sandbox={document:{getElementById:element,createElement:()=>element('new')},window:{addEventListener:(k,f)=>listeners[k]=f},performance:{now:()=>now},localStorage:{getItem:()=>null,setItem:(k,v)=>saved=JSON.parse(v)},requestAnimationFrame:f=>next=f,cancelAnimationFrame:noop,confirm:()=>true};
vm.runInNewContext(script,sandbox);
function press(code,frames){
 listeners.keydown({code,preventDefault:noop});
 for(let i=0;i<frames;i++){now+=16;next(now)}
 listeners.keyup({code});
}
els.go.onclick();
press('KeyW',38);press('ArrowRight',47);press('KeyW',30);
assert.equal(saved[0].result,'success');
assert.equal(saved[0].mode,'tutorial');
els.go.onclick();assert.equal(els.assist.checked,false);
els.go.onclick();listeners.blur();assert.equal(els.state.textContent,'PAUSED');
now+=60000;els.go.onclick();els.assist.checked=true;els.assist.onchange();
els.assist.checked=false;els.assist.onchange();
now+=300000;next(now);
assert.equal(saved[1].result,'timeout');assert.equal(saved[1].duration_ms,300000);
assert.equal(saved[1].assisted,true);
console.log('Tutorial, pause, map flag and timeout passed (mock)');
