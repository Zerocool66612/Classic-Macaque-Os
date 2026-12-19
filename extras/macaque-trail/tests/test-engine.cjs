const assert=require('node:assert/strict');
const E=require('../game/engine.js');
const make=(opts={})=>E.newGame({seed:42,...opts});
let s=make();assert(E.validate(s));assert.equal(s.crew.length,4);assert.equal(s.name,'Pathfinder');assert(E.atMarket(s));let old=s.cash;assert(E.trade(s,'food'));assert(s.cash<old);assert.equal(s.food,180);assert(E.trade(s,'food',false));
const initial={food:s.food,water:s.water,wagon:s.wagon};E.advance(s,1);assert(s.mile>0);assert(s.food<initial.food);assert(s.water<initial.water);assert(s.wagon<initial.wagon);assert(E.validate(s));assert(!E.atMarket(s));assert.equal(E.trade(s,'water'),false);
s.pending=null;s.wagon=25;assert(E.repair(s));assert(s.wagon>25);s.crew[0].health=50;assert(E.treat(s,0));assert(s.crew[0].health>50);
s.pending='ford';s.cash=0;assert.equal(E.resolve(s,0),false);assert.equal(s.pending,'ford');assert(E.resolve(s,1));assert.equal(s.pending,null);
s.pending='traveler';s.food=0;assert.equal(E.resolve(s,0),false);assert(E.resolve(s,1));
s=make();E.cheat(s,'unlimitedSupplies',true);E.cheat(s,'noWear',true);E.cheat(s,'invincible',true);E.cheat(s,'noHazards',true);E.cheat(s,'doubleMiles',true);assert(s.cheated);const food=s.food,water=s.water,wagon=s.wagon;E.advance(s,1);assert.equal(s.food,food);assert.equal(s.water,water);assert.equal(s.wagon,wagon);assert(s.mile>30);assert(s.crew.every(p=>p.health===100));assert.equal(s.pending,null);
E.cheat(s,'cash');assert(s.cash>=1000);while(!s.result)E.cheat(s,'next');assert.equal(s.result,'won');assert.equal(s.mile,E.route(s).distance);assert(E.validate(s));assert(E.score(s)>0);
for(const route of Object.keys(E.ROUTES))for(const difficulty of Object.keys(E.DIFFICULTIES)){
  let g=make({route,difficulty,job:'mechanic'});E.cheat(g,'unlimitedSupplies',true);E.cheat(g,'noWear',true);E.cheat(g,'invincible',true);E.cheat(g,'noHazards',true);let steps=0;
  while(!g.result&&steps++<150){E.advance(g,7);assert(E.validate(g));}
  assert.equal(g.result,'won',route+' '+difficulty);
}
s=make({crew:2,difficulty:'hardcore'});s.food=0;s.water=0;while(!s.result&&s.day<50){if(s.pending)E.resolve(s,1);else E.rest(s);}assert.equal(s.result,'lost');assert(E.validate(s));assert(!E.validate({...s,wagon:-10}));assert(!E.validate({...s,route:'not-a-route'}));assert(!E.validate({...s,crew:[]}));assert(!E.validate({...s,log:[{day:1,message:123}]}));
console.log('PASS: trade, supplies, hazards, repairs, treatment, cheats, all eighteen route/difficulty combinations, failure and save validation.');
let horror=make({route:'hollow'});assert(E.ROUTES.hollow.hidden);assert(E.ROUTES.moonfang.hidden);
let discover=make();E.gather(discover,'salvage');assert.deepEqual(discover.rumors,['hollow']);E.gather(discover,'salvage');assert.deepEqual(discover.rumors,['hollow','moonfang']);
horror.pending='shamblingHorde';let before=horror.food;assert(E.resolve(horror,0));assert.equal(horror.food,before-12);
horror=make({route:'moonfang'});horror.pending='moonlitAttack';before=horror.wagon;assert(E.resolve(horror,1));assert(horror.wagon<before);
console.log('PASS: secret route discovery and original supernatural encounter branches.');
