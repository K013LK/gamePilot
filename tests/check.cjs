// Pure movement and maze regression tests. No browser or DOM access.
const fs = require('node:fs'), assert = require('node:assert/strict');
const src = fs.readFileSync(__dirname+'/../Relay02.html','utf8').split('<script>')[1].split('</script>')[0];
new Function(src);
const {build,move,won,spawn,cell} = new Function(src.split('const $=')[0]+';return {build,move,won,spawn,cell}')();
let edges=0;
for(const n of [3,5,8]) for(let seed=1001;seed<=1010;seed++){
 const m=build(seed,n);
 assert.deepEqual(m,build(seed,n));
 assert(!won(m,spawn(m)));
 assert(won(m,{x:m.exit%n+.5,z:Math.floor(m.exit/n)+.5}));
 for(let i=0;i<n*n;i++)for(let j=0;j<4;j++){
  const p={x:i%n+.5,z:Math.floor(i/n)+.5,yaw:j*Math.PI/2};
  const hit=move(m,p,1,0,1/1.65);
  assert.equal(hit,!m.grid[i][j]);
  assert.equal(cell(m,p),m.grid[i][j]?i+[-n,1,n,-1][j]:i);
  edges++;
 }
}
console.log(edges,'movement checks passed');
if(process.argv.includes('--json')){
 const cases=[];
 for(const n of [3,5,8])for(let seed=1001;seed<=1010;seed++)cases.push(build(seed,n));
 console.log(JSON.stringify(cases));
}
