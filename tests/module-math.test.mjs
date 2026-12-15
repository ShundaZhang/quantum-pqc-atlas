import {test} from 'node:test';
import assert from 'node:assert/strict';
import {dsaBucket,kemCoefficient} from '../module-math.mjs';

test('ML-KEM bit-1 coefficients occupy exactly the documented interval',()=>{
  const decoded=[];
  for(let x=0;x<3329;x++) if(kemCoefficient(x,0).bit===1) decoded.push(x);
  assert.equal(decoded.length,1664);
  assert.equal(decoded.at(0),833);
  assert.equal(decoded.at(-1),2496);
  assert.deepEqual(kemCoefficient(0),{x:1665,bit:1});
  assert.deepEqual(kemCoefficient(-833),{x:832,bit:0});
  assert.deepEqual(kemCoefficient(832),{x:2497,bit:0});
  assert.deepEqual(kemCoefficient(-1,0),{x:3328,bit:0});
});

test('the decimal bucket example crosses the boundary at delta=2',()=>{
  assert.deepEqual(dsaBucket(0),{x:1248,bucket:12});
  assert.deepEqual(dsaBucket(1),{x:1249,bucket:12});
  assert.deepEqual(dsaBucket(2),{x:1250,bucket:13});
  assert.deepEqual(dsaBucket(7),{x:1255,bucket:13});
  const w=1248,cs2=3,ct0=10,v=w-cs2+ct0;
  const after=dsaBucket(v-w);
  const before=dsaBucket(v-ct0-w);
  assert.equal(after.bucket,13);
  assert.equal(before.bucket,12);
  assert.equal(after.bucket+Math.sign(v-100*after.bucket),before.bucket);
});

test('every allowed secret shift gives the same toy accepted support',()=>{
  const expected=Array.from({length:15},(_,i)=>i-7);
  for(let shift=-3;shift<=3;shift++){
    const z=Array.from({length:21},(_,i)=>i-10+shift);
    assert.deepEqual(z.filter(x=>Math.abs(x)<=7),expected);
  }
});

test('wire sizes follow the polynomial widths and FIPS 204 hint budget',()=>{
  assert.equal(3*256*12/8+32,1184);
  assert.equal(3*256*12/8+1184+32+32,2400);
  assert.equal((3*256*10+256*4)/8,1088);
  assert.equal(48+5*256*20/8+(55+6),3309);
  const mod=(x,q)=>(x%q+q)%q;
  assert.equal(mod(4*2+7*3+1,97),30);
  assert.equal(mod(2*2+5*3-1,97),18);
  assert.equal(mod(2*3+3*(-2),17),0);
});
