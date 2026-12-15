// Synthetic only. Run: node phase1-synthetic-check.mjs
import assert from 'node:assert/strict';
const max = a=>Math.max(...a), min=a=>Math.min(...a);
const path=[100,110,103,105];
const loss=1-min(path.slice(1))/path[0];
const dd=max(path.map((p,i)=>1-p/max(path.slice(0,i+1))));
assert.ok(Math.abs(loss+0.03)<1e-12);
assert.ok(Math.abs(dd-7/110)<1e-12);
const overlap=(n,h)=>Array.from({length:n},(_,i)=>[i,i+h]);
const cov=(a,b)=>Math.max(0,Math.min(a[1],b[1])-Math.max(a[0],b[0]));
// Variance of the mean of N rolling h-day sums of independent unit-variance daily innovations.
const n=2520;
for (const h of [5,10,20,40,60]){
  const intervals=overlap(n,h);
  let variance=0;
  for(let i=0;i<n;i++)for(let j=Math.max(0,i-h+1);j<Math.min(n,i+h);j++)variance+=cov(intervals[i],intervals[j]);
  const equivalent=n*n*h/variance;
  assert.ok(equivalent>=n/h && equivalent<=n);
  console.log(h,equivalent.toFixed(1));
}
console.log('Path fixture:',{loss:loss.toFixed(4),drawdown:dd.toFixed(4)});

