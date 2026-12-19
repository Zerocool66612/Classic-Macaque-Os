const assert=require('node:assert/strict'),E=require('../game/engine.js'),R=require('../game/range.js');
const center=(t,r)=>{const b=R.bounds(t,r);return [b.x+b.w/2,b.y+b.h/2];};
function advance(r,n){for(let i=0;i<n;i++)R.step(r,.25);}
let r=R.create({seed:1,ammo:2});let t=r.targets[0],x=t.x;
advance(r,1);assert.notEqual(t.x,x);assert(R.shoot(r,...center(t,r)).hit);assert.equal(r.hits,1);assert(r.food>0);assert(!R.shoot(r,0,0).fired);advance(r,1);assert(R.shoot(r,0,0).fired);assert(r.done);assert(!R.shoot(r,0,0).fired);assert.equal(R.finish(r).shots,2);
r=R.create({mode:'werewolves',seed:2});t=r.targets[0];assert(R.shoot(r,...center(t,r)).hit);assert.equal(r.hits,0);advance(r,1);assert(R.shoot(r,...center(t,r)).defeated);assert.equal(r.hits,1);assert.equal(r.cash,R.TYPES.werewolf.cash);
r=R.create({mode:'sandmaws',seed:3});t=r.targets[0];assert(!R.exposed(t));assert.equal(R.shoot(r,...center(t,r)).hit,false);advance(r,4);assert(R.exposed(t));assert(R.shoot(r,...center(t,r)).hit);advance(r,1);assert(R.shoot(r,...center(t,r)).defeated);assert.equal(r.cash,R.TYPES.sandmaw.cash);
r=R.create({mode:'defend-zombies',seed:11});advance(r,100);assert(r.done);assert(r.breaches>0);
let s=E.newGame({seed:1});delete s.ammo;delete s.cheats.unlimitedAmmo;delete s.creatureSeen;assert(E.validate(E.migrate(s)));assert.equal(s.ammo,48);assert(E.trade(s,'ammo'));assert.equal(s.ammo,60);assert(!E.canRange(s,'sandmaws'));
const ammo=s.ammo,day=s.day,food=s.food;
assert(E.completeRange(s,'wildlife',{shots:3,hits:2,food:27,cash:0,breaches:0,retreat:false}));assert.equal(s.ammo,ammo-3);assert.equal(s.day,day+1);assert(s.food>food);
s.ammo=0;assert(!E.canRange(s,'wildlife'));E.cheat(s,'unlimitedAmmo',true);assert(E.canRange(s,'wildlife'));assert(E.completeRange(s,'wildlife',{shots:2,hits:1,food:5,cash:0,breaches:0,retreat:false}));assert.equal(s.ammo,0);
for(const [route,mode,event]of [['hollow','zombies','shamblingHorde'],['moonfang','werewolves','moonlitAttack'],['sandsea','sandmaws','burrowAmbush']]){
 s=E.newGame({route,seed:42});const cash=s.cash,wagon=s.wagon;assert(!E.canRange(s,mode));s.pending=event;assert(E.resolve(s,1));assert(E.seenCreature(s));assert(E.canRange(s,mode));assert(E.completeRange(s,mode,{shots:2,hits:1,food:0,cash:23,breaches:0,retreat:false}));assert(s.cash>cash);s.pending=event;assert(E.canRange(s,'defend-'+mode));assert(!E.canRange(s,mode));assert(E.completeRange(s,'defend-'+mode,{shots:2,hits:1,food:0,cash:0,breaches:2,retreat:true}));assert.equal(s.pending,null);assert(s.wagon<wagon);assert(E.validate(s));assert(!E.canRange(s,'defend-'+mode));
}
s=E.newGame({seed:42});for(let i=0;i<3;i++)E.gather(s,'salvage');assert.deepEqual(s.rumors,['hollow','moonfang','sandsea']);
console.log('PASS: moving targets, shooting, ammunition, cooldown, armored monsters, burrow exposure, breaches, campaign rewards, saves and secret routes.');
