/* Macaque Trail: an original fictional frontier expedition simulation. */
(function (root) {
  'use strict';
  const ROUTES = {
    silverpine: {name:'Silverpine Crossing', distance:720, description:'Rolling grasslands, cedar valleys and snowy passes.', stops:[
      {mile:110,name:'Willow Ferry',terrain:'prairie'},{mile:238,name:'Copper Creek',terrain:'forest'},
      {mile:360,name:'Juniper Station',terrain:'forest'},{mile:505,name:'Eagle Summit',terrain:'mountains'},
      {mile:615,name:'Silver Lake',terrain:'forest'},{mile:720,name:'Silverpine Haven',terrain:'forest'}]},
    redmesa: {name:'Red Mesa Passage',distance:830,description:'Canyon country, scarce water and rich trading posts.',stops:[
      {mile:130,name:'Rustwater Depot',terrain:'desert'},{mile:260,name:'Painted Basin',terrain:'desert'},
      {mile:415,name:'Cottonwood Spring',terrain:'prairie'},{mile:555,name:'Coyote Ridge',terrain:'desert'},
      {mile:690,name:'Sunstone Outpost',terrain:'mountains'},{mile:830,name:'Red Mesa Settlement',terrain:'desert'}]},
    northstar: {name:'Northstar Ridge',distance:940,description:'Wild river country, long mountain stretches and heavy weather.',stops:[
      {mile:150,name:'Fernbank',terrain:'forest'},{mile:310,name:'Three Falls',terrain:'forest'},
      {mile:455,name:'Cloudline Camp',terrain:'mountains'},{mile:610,name:'Granite Fork',terrain:'mountains'},
      {mile:775,name:'Moon Lake',terrain:'forest'},{mile:940,name:'Northstar Valley',terrain:'prairie'}]}
  };
  // The supernatural routes are fictional bonus scenarios, revealed by trail rumors.
  ROUTES.hollow={name:'Hollow Lantern Run',distance:780,hidden:true,horror:'zombies',description:'The lanterns are still burning, but the towns are deserted. Undead encounters threaten your crew.',stops:[
      {mile:105,name:'Ashbell Watch',terrain:'forest'},{mile:230,name:'Quiet Mill',terrain:'forest'},
      {mile:375,name:'Black Lantern Camp',terrain:'prairie'},{mile:510,name:'Hollow Ferry',terrain:'forest'},
      {mile:650,name:'Dawnridge Post',terrain:'mountains'},{mile:780,name:'Sunbreak Sanctuary',terrain:'prairie'}]};
  ROUTES.moonfang={name:'Moonfang Pass',distance:860,hidden:true,horror:'werewolves',description:'Cross the moonlit highlands while a strange pack stalks the expedition.',stops:[
      {mile:135,name:'Pinewatch',terrain:'forest'},{mile:265,name:'Moonshadow Ford',terrain:'forest'},
      {mile:410,name:'Wolfpine Shelter',terrain:'mountains'},{mile:560,name:'Frostglass Ridge',terrain:'mountains'},
      {mile:710,name:'Silver Bell Station',terrain:'forest'},{mile:860,name:'Daybreak Valley',terrain:'prairie'}]};
  ROUTES.sandsea={name:'Whispering Sand Basin',distance:895,hidden:true,horror:'sandmaws',description:'Across a shattered salt desert, colossal armored burrowers hunt by vibration. Watch the shifting dunes.',stops:[
      {mile:120,name:'Saltglass Well',terrain:'desert'},{mile:270,name:'Broken Compass',terrain:'desert'},
      {mile:430,name:'Stillstone Camp',terrain:'desert'},{mile:590,name:'Thunder Flats',terrain:'desert'},
      {mile:740,name:'Iron Mesa',terrain:'mountains'},{mile:895,name:'Quietwater Haven',terrain:'desert'}]};
  const JOBS = {
    scout:{name:'Scout',description:'Better gathering and safer scouting.',cash:180,food:100,parts:3,medicine:3},
    mechanic:{name:'Mechanic',description:'Better repairs and a sturdier wagon.',cash:200,food:90,parts:6,medicine:3},
    trader:{name:'Trader',description:'More starting cash and cheaper supplies.',cash:320,food:90,parts:3,medicine:3},
    healer:{name:'Healer',description:'Stronger recovery and more medicine.',cash:170,food:100,parts:3,medicine:7}
  };
  const DIFFICULTIES={relaxed:{name:'Relaxed',risk:.65,cost:.82,health:0},standard:{name:'Standard',risk:1,cost:1,health:0},hardcore:{name:'Hardcore',risk:1.6,cost:1.25,health:6}};
  const PACES={cautious:{name:'Cautious',miles:14,wear:1.0,stress:0},steady:{name:'Steady',miles:22,wear:2.0,stress:1},hurried:{name:'Hurried',miles:32,wear:4.5,stress:3}};
  const RATIONS={generous:{name:'Generous',food:1.3,health:2,morale:3},normal:{name:'Normal',food:1,health:0,morale:0},lean:{name:'Lean',food:.65,health:-2,morale:-3}};
  const PEOPLE=['Rowan','Ada','Silas','Mara','Eli','Nora','Emmett','Wren'];
  const ITEMS={food:{name:'Food',unit:'lb',lot:20,price:12},water:{name:'Water',unit:'gal',lot:15,price:8},medicine:{name:'Medicine',unit:'kits',lot:1,price:16},parts:{name:'Spare parts',unit:'kits',lot:1,price:19},ammo:{name:'Ammunition',unit:'rounds',lot:12,price:8}};
  const CHEATS=['unlimitedSupplies','invincible','noWear','noHazards','doubleMiles','unlimitedAmmo'];
  const EVENTS={
    storm:{title:'Storm over the trail',text:'Thunder rolls across the valley. The ground is turning to mud.',choices:[['Shelter for a day','Another day of supplies, but the crew stays safer.'],['Press onward','Risk wagon damage and exhaustion.']]},
    ford:{title:'A swollen river',text:'Water rushes across the route. A ferry crew offers a safer passage.',choices:[['Pay the ferry ($25)','Use cash to cross with minimal risk.'],['Scout a shallow crossing','Risk some wagon wear; scouts have an advantage.']]},
    traveler:{title:'A traveler needs help',text:'A stranded traveler asks for food and water. They offer information in return.',choices:[['Share supplies (8 food, 4 water)','Gain morale and a useful trail tip.'],['Travel on','Keep your supplies.']]},
    shortcut:{title:'An old logging road',text:'The road cuts across the hills. Fresh ruts suggest it may be passable.',choices:[['Explore the shortcut','May save distance, but rough ground can damage the wagon.'],['Stay on the marked trail','Avoid the risk.']]},
    illness:{title:'Illness in camp',text:'One traveler is pale and feverish after a long day.',choices:[['Use one medicine kit','Treat the sick traveler.'],['Rest a day','Spend time and supplies on recovery.']]},
    salvage:{title:'Abandoned supply cache',text:'You find a weathered crate near a ruined cabin.',choices:[['Search carefully','A chance of useful gear or minor injury.'],['Leave it alone','Continue without risk.']]}
  };
  EVENTS.deadCamp={title:'The camp of the restless dead',text:'Figures drift among the deserted tents. A supply cart stands in the clearing.',choices:[['Bar the wagon and wait','Use one spare part to reinforce the wagon.'],['Circle through the woods','Gain distance but risk exhaustion and damage.']]};
  EVENTS.shamblingHorde={title:'A restless horde',text:'A crowd of undead silhouettes shuffles onto the trail. Your crew must get clear before nightfall.',choices:[['Abandon a food crate (12 lb)','Distract the creatures and slip past with less risk.'],['Take the rough escape trail','Protect provisions at the risk of wagon damage.']]};
  EVENTS.howlingPack={title:'Howls beyond the ridge',text:'A pack shadows your wagon from the dark pines. The moon is unusually bright.',choices:[['Light a decoy campfire','Use one spare part to build a safe shelter and wait.'],['Move through the night','Keep moving while the pack follows.']]};
  EVENTS.moonlitAttack={title:'The silver moon rises',text:'A werewolf blocks a narrow ravine, while distant silhouettes circle the wagon.',choices:[['Trade supplies for passage (8 food, 4 water)','Leave a diversion and guide the crew to safety.'],['Take the ridge trail','A difficult climb under the moon.']]};
  EVENTS.tremblingSands={title:'The ground is alive',text:'Rippled sand surrounds the wagon. A giant armored Sandmaw surfaces beside a wheel.',choices:[['Leave a rattling spare part','Spend one spare part on a moving decoy.'],['Escape to bare rock','Risk injuries and wagon damage.']]};
  EVENTS.burrowAmbush={title:'Beneath the salt crust',text:'A group of enormous burrowers is closing in. Their ridged crowns briefly appear above the sand.',choices:[['Abandon a food crate (12 lb)','Lure the creatures away while the wagon escapes.'],['Race across the basin','Save supplies, but risk a rough escape.']]};
  const CREATURE_EVENTS={zombies:['deadCamp','shamblingHorde'],werewolves:['howlingPack','moonlitAttack'],sandmaws:['tremblingSands','burrowAmbush']};
  const creatureEncounter=s=>Boolean(CREATURE_EVENTS[ROUTES[s.route]?.horror]?.includes(s.pending));
  const seenCreature=s=>!!s.creatureSeen||creatureEncounter(s);
  const clamp=(x,a,b)=>Math.min(b,Math.max(a,x));
  const round=x=>Math.round(x*10)/10;
  const count=s=>s.crew.filter(p=>p.health>0).length;
  const avg=s=>round(s.crew.reduce((v,p)=>v+p.health,0)/s.crew.length);
  const route=s=>ROUTES[s.route];
  const stop=s=>route(s).stops.find(p=>p.mile===s.mile && s.stops.includes(p.name));
  const next=s=>route(s).stops.find(p=>p.mile>s.mile);
  const terrain=s=>next(s)?.terrain||route(s).stops.at(-1).terrain;
  const daysInMonth=[31,28,31,30,31,30,31,31,30,31,30,31];
  function date(s) {let n=s.day-1, m=s.month-1, year=1848;while(n>=daysInMonth[m]){n-=daysInMonth[m];if(++m===12){m=0;year++;}}return {month:m+1,day:n+1,year};}
  function dateLabel(s){const d=date(s);return new Date(Date.UTC(d.year,d.month-1,d.day)).toLocaleDateString('en-US',{month:'short',day:'numeric',year:'numeric',timeZone:'UTC'});}
  function log(s,msg){s.log.unshift({day:s.day,message:msg});s.log=s.log.slice(0,100);}
  function rand(s){let x=s.rng>>>0;x^=x<<13;x^=x>>>17;x^=x<<5;s.rng=x>>>0||1;return s.rng/4294967296;}
  function random(s,a,b){return Math.floor(a+rand(s)*(b-a+1));}
  function heal(s,amount){for(const p of s.crew)if(p.health>0)p.health=clamp(round(p.health+amount),0,100);}
  function hurt(s,amount,one=false){
    if(s.cheats.invincible)return;
    const alive=s.crew.filter(p=>p.health>0);
    for(const p of one&&alive.length?[alive[random(s,0,alive.length-1)]]:alive){
      p.health=clamp(round(p.health-amount),0,100);
      if(p.health===0){p.condition='Lost';log(s,p.name+' could not continue the expedition.');}
      else if(p.health<40)p.condition='Critical';else if(p.health<70)p.condition='Weary';
    }
  }
  function healthLabels(s){for(const p of s.crew) p.condition=p.health===0?'Lost':p.health<40?'Critical':p.health<70?'Weary':'Well';}
  function spend(s,item,n){s[item]=round(Math.max(0,s[item]-n));}
  function gain(s,item,n){s[item]=round(Math.min(item==='cash'?1000000:10000,s[item]+n));}
  function morale(s,n){s.morale=clamp(round(s.morale+n),0,100);}
  function wear(s,n){if(!s.cheats.noWear)s.wagon=clamp(round(s.wagon-n),0,100);}
  function weather(s){
    let month=date(s).month,t=terrain(s);let r=rand(s);
    if((month>=11||month<=2||t==='mountains'&&month>=10)&&r<.55)return 'Snow';
    if(t==='desert'&&r<.58)return 'Heat';
    if(r<.17)return 'Rain';if(r<.24)return 'Storm';if(r<.39)return 'Cloudy';return 'Clear';
  }
  function check(s){
    healthLabels(s);
    if(!count(s)){s.result='lost';s.pending=null;log(s,'The expedition has ended.');}
    else if(s.mile>=route(s).distance){s.result='won';s.pending=null;log(s,'You reached '+route(s).stops.at(-1).name+'!');}
    return s;
  }
  function newGame(opts={}){
    const selected=JOBS[opts.job]?opts.job:'scout',difficulty=DIFFICULTIES[opts.difficulty]?opts.difficulty:'standard',r=ROUTES[opts.route]?opts.route:'silverpine';
    const crewSize=clamp(Math.floor(Number(opts.crew)||4),2,6),j=JOBS[selected],d=DIFFICULTIES[difficulty],name=String(opts.name||'Pathfinder').trim().slice(0,36)||'Pathfinder';
    const s={version:1,id:String(Date.now())+'-'+Math.floor(Math.random()*100000),name,route:r,job:selected,difficulty,month:clamp(Math.floor(Number(opts.month)||4),3,9),day:1,mile:0,pace:'steady',ration:'normal',wagon:selected==='mechanic'?100:92,morale:86,cash:Math.round(j.cash/d.cost),food:j.food+crewSize*15,water:80+crewSize*10,medicine:j.medicine,parts:j.parts,ammo:selected==='scout'?60:48,weather:'Clear',crew:[{name,health:100-d.health,condition:'Well'},...PEOPLE.filter(p=>p!==name).slice(0,crewSize-1).map(n=>({name:n,health:100-d.health,condition:'Well'}))],rng:(Number(opts.seed)>>>0)||((Math.random()*4294967295)>>>0)||1,cheats:Object.fromEntries(CHEATS.map(k=>[k,false])),cheated:false,pending:null,result:null,stops:[],log:[],gatherDay:0,events:0,tradeCount:0,rumors:[],creatureSeen:false};
    log(s,'Your crew gathers at the trailhead. Plan your supplies, set a pace and begin.');return s;
  }
  function tick(s,activity){
    if(s.result)return;
    s.day++;s.weather=weather(s);
    const n=count(s),r=RATIONS[s.ration],d=DIFFICULTIES[s.difficulty];
    const food=round(n*r.food),water=round(n*(s.weather==='Heat'?1.6:1)*(activity==='travel'&&s.pace==='hurried'?1.15:1));
    const shortFood=s.food<food&&!s.cheats.unlimitedSupplies,shortWater=s.water<water&&!s.cheats.unlimitedSupplies;
    if(!s.cheats.unlimitedSupplies){spend(s,'food',food);spend(s,'water',water);}
    if(shortFood){hurt(s,5*d.risk);morale(s,-6);log(s,'Food has run short. The crew is hungry.');}
    else if(r.health>0)heal(s,r.health);else if(r.health<0)hurt(s,-r.health);
    if(shortWater){hurt(s,11*d.risk);morale(s,-9);log(s,'Water has run short. Find water soon.');}
    morale(s,r.morale);
    if(activity==='rest'){heal(s,(s.job==='healer'?7:5)*(shortFood||shortWater ? .4 : 1));morale(s,5);}
    if(activity==='travel'){
      const p=PACES[s.pace],t=terrain(s),rough=t==='mountains'?1.5:t==='desert'?1.2:1;
      wear(s,p.wear*rough*(s.weather==='Storm'?1.7:1)*d.risk);
      if(p.stress)hurt(s,p.stress*(s.difficulty==='hardcore'?1.25:1));
      if(s.weather==='Snow'){hurt(s,2*d.risk);morale(s,-2);}
      if(s.weather==='Heat'&&s.pace==='hurried'){hurt(s,2*d.risk);morale(s,-2);}
    }
    if(s.morale<25)hurt(s,1.5);
    if(s.cheats.invincible)for(const p of s.crew)if(p.health>0)p.health=100;
    check(s);
  }
  function advance(s,days=1){
    if(s.result||s.pending)return;
    days=clamp(Math.floor(days)||1,1,7);
    for(let i=0;i<days;i++){
      if(s.result||s.pending)break;
      if(s.wagon<=0){log(s,'The wagon cannot move. Repair it or trade for parts.');break;}
      const from=s.mile,target=next(s);
      tick(s,'travel');if(s.result)break;
      let miles=PACES[s.pace].miles*(terrain(s)==='mountains'?.78:terrain(s)==='desert'?.87:1)*(s.weather==='Storm'?.65:s.weather==='Snow'?.7:1)*(s.wagon<25?.64:1)*(avg(s)<45?.75:1);
      if(s.cheats.doubleMiles)miles*=2;
      s.mile=Math.min(target.mile,from+Math.max(4,Math.round(miles)));
      if(s.mile===target.mile){s.stops.push(target.name);log(s,'Arrived at '+target.name+'. A trading post is available.');check(s);break;}
      log(s,'Traveled '+(s.mile-from)+' miles through '+terrain(s)+'.');
      if(!s.cheats.noHazards&&rand(s)<(route(s).horror ? .34 : .18)*DIFFICULTIES[s.difficulty].risk){
        const special=CREATURE_EVENTS[route(s).horror]||[];
        const keys=special.length&&rand(s)<.72?special:['storm','ford','traveler','shortcut','illness','salvage'];
        s.pending=keys[random(s,0,keys.length-1)];if(creatureEncounter(s))s.creatureSeen=true;s.events++;break;
      }
      check(s);
    }
  }
  function rest(s){if(s.result||s.pending)return;tick(s,'rest');log(s,'The crew rested and tended camp.');}
  function discover(s){
    const hidden=['hollow','moonfang','sandsea'].find(k=>!s.rumors.includes(k));
    if(hidden){s.rumors.push(hidden);log(s,'Discovered a strange route map: '+ROUTES[hidden].name+'. A hidden expedition is now available when you start a new journey.');}
  }
  function gather(s,kind){
    if(s.result||s.pending)return;
    if(!['forage','water','salvage'].includes(kind))return;
    tick(s,'gather');if(s.result)return;
    const bonus=s.job==='scout'?1.35:1,t=terrain(s);
    if(kind==='forage'){const n=Math.round(random(s,14,40)*bonus*(t==='desert'?.5:1));gain(s,'food',n);log(s,'Gathered '+n+' lb of wild provisions.');}
    if(kind==='water'){const n=Math.round(random(s,18,48)*bonus*(t==='desert'?.48:1));gain(s,'water',n);log(s,'Collected '+n+' gallons of water from safe sources.');}
    if(kind==='salvage'){if(rand(s)<.72){gain(s,'parts',1);log(s,'Salvaged usable wagon parts.');}else {gain(s,'cash',random(s,4,12));log(s,'Traded small found items for cash.');}discover(s);}
    if(!s.cheats.noHazards&&rand(s)<.12*DIFFICULTIES[s.difficulty].risk){hurt(s,5,true);log(s,'A minor accident injured a member of the gathering party.');}
    check(s);
  }
  function repair(s){if(s.result||s.pending||s.parts<1||s.wagon>=100)return false;spend(s,'parts',1);s.wagon=clamp(s.wagon+(s.job==='mechanic'?44:30),0,100);log(s,'Repaired the wagon. Condition: '+Math.round(s.wagon)+'%.');return true;}
  function treat(s,i){const p=s.crew[i];if(s.result||s.pending||s.medicine<1||!p||p.health<=0||p.health>=100)return false;spend(s,'medicine',1);p.health=clamp(p.health+(s.job==='healer'?45:30),0,100);healthLabels(s);log(s,'Treated '+p.name+' with a medicine kit.');return true;}
  function atMarket(s){return s.mile===0||!!stop(s);}
  function price(s,key){const item=ITEMS[key];return item?Math.max(1,Math.round(item.price*DIFFICULTIES[s.difficulty].cost*(s.job==='trader'?.8:1)*(terrain(s)==='desert'&&key==='water'?1.25:1))):0;}
  function trade(s,key,buy=true){
    if(s.result||s.pending||!atMarket(s)||!ITEMS[key])return false;
    const i=ITEMS[key],cost=price(s,key);
    if(buy){if(s.cash<cost||s[key]+i.lot>10000)return false;spend(s,'cash',cost);gain(s,key,i.lot);log(s,'Bought '+i.lot+' '+i.unit+' '+i.name.toLowerCase()+'.');}
    else {if(s[key]<i.lot)return false;spend(s,key,i.lot);gain(s,'cash',Math.floor(cost*.55));log(s,'Sold '+i.lot+' '+i.unit+' '+i.name.toLowerCase()+'.');}
    s.tradeCount++;return true;
  }
  function resolve(s,choice){
    const id=s.pending;if(!EVENTS[id]||![0,1].includes(choice))return false;if(creatureEncounter(s))s.creatureSeen=true;s.pending=null;
    if(id==='storm'){if(choice===0)rest(s);else {wear(s,10);hurt(s,4);log(s,'You pressed through the storm.');}}
    if(id==='ford'){
      if(choice===0){if(s.cash<25){s.pending=id;return false;}spend(s,'cash',25);log(s,'The ferry carried the crew safely across.');}
      else {if(rand(s)<(s.job==='scout'?.75:.52)){log(s,'You found a shallow crossing.');}else {wear(s,16);spend(s,'food',8);hurt(s,6,true);log(s,'The crossing cost some provisions and damaged the wagon.');}}
    }
    if(id==='traveler'&&choice===0){if(s.food<8||s.water<4){s.pending=id;return false;}spend(s,'food',8);spend(s,'water',4);morale(s,12);gain(s,'parts',1);log(s,'The grateful traveler shared parts and trail advice.');}
    if(id==='shortcut'&&choice===0){const target=next(s);if(rand(s)<.66&&target){const n=Math.min(target.mile-s.mile,random(s,8,28));s.mile+=n;log(s,'The shortcut saved '+n+' miles.');if(s.mile===target.mile){s.stops.push(target.name);log(s,'Arrived at '+target.name+'.');}}else{wear(s,12);log(s,'The old road was rough and did not save time.');}}
    if(id==='illness'){if(choice===0){if(s.medicine<1){s.pending=id;return false;}spend(s,'medicine',1);heal(s,10);log(s,'Medicine helped the crew recover.');}else rest(s);}
    if(id==='salvage'&&choice===0){if(rand(s)<.8){gain(s,'parts',1);gain(s,'food',12);log(s,'The crate held food and spare parts.');discover(s);}else{hurt(s,6,true);log(s,'A loose board injured a traveler.');}}
    if(id==='deadCamp'||id==='howlingPack'||id==='tremblingSands'){
      if(choice===0){if(s.parts<1){s.pending=id;return false;}spend(s,'parts',1);rest(s);morale(s,-3);log(s,'Your reinforced shelter held through the night.');}
      else {wear(s,id==='deadCamp'?15:11);hurt(s,7,true);morale(s,-8);log(s,'The escape left the crew shaken.');}
    }
    if(id==='shamblingHorde'||id==='burrowAmbush'){
      if(choice===0){if(s.food<12){s.pending=id;return false;}spend(s,'food',12);morale(s,-3);log(s,'The diversion worked. The crew escaped the creatures.');}
      else{wear(s,18);hurt(s,9,true);morale(s,-10);log(s,'You escaped the creatures by the rough trail.');}
    }
    if(id==='moonlitAttack'){
      if(choice===0){if(s.food<8||s.water<4){s.pending=id;return false;}spend(s,'food',8);spend(s,'water',4);morale(s,-4);log(s,'The pack fell behind as your crew crossed the ravine.');}
      else{wear(s,12);hurt(s,12,true);morale(s,-10);log(s,'The ridge route took a toll on the travelers.');}
    }
    if(choice===1&&['traveler','shortcut','salvage'].includes(id))log(s,'You chose the safer route onward.');
    check(s);return true;
  }
  function cheat(s,key,value){
    if(s.result)return false;
    if(CHEATS.includes(key)){s.cheats[key]=Boolean(value);if(value)s.cheated=true;log(s,'Developer option '+key+' '+(value?'enabled':'disabled')+'.');return true;}
    if(key==='resupply'){s.food=500;s.water=500;s.medicine=25;s.parts=25;s.ammo=120;s.cash=Math.min(1000000,s.cash+500);}
    else if(key==='heal'){for(const p of s.crew){p.health=100;p.condition='Well';}s.morale=100;}
    else if(key==='repair'){s.wagon=100;}
    else if(key==='cash'){gain(s,'cash',1000);}
    else if(key==='ammo'){gain(s,'ammo',120);}
    else if(key==='next'){const target=next(s);if(!target)return false;s.pending=null;s.mile=target.mile;s.stops.push(target.name);}
    else return false;
    s.cheated=true;log(s,'Sandbox command: '+key+'.');check(s);return true;
  }
  function migrate(s){
    // Existing 1.0 saves keep the original campaign data and receive starting ammo.
    if(s&&s.version===1&&s.cheats&&typeof s.cheats==='object'){
      if(!Object.hasOwn(s,'ammo'))s.ammo=48;
      if(!Object.hasOwn(s.cheats,'unlimitedAmmo'))s.cheats.unlimitedAmmo=false;
      if(!Object.hasOwn(s,'creatureSeen'))s.creatureSeen=Boolean(ROUTES[s.route]?.horror);
    }
    return s;
  }
  function canRange(s,mode){
    if(!s||s.result||(!s.cheats.unlimitedAmmo&&s.ammo<1))return false;
    if(mode==='wildlife')return !s.pending;
    const h=route(s).horror;
    if(['zombies','werewolves','sandmaws'].includes(mode))return h===mode&&seenCreature(s)&&!s.pending;
    if(mode==='defend-zombies')return h==='zombies'&&['deadCamp','shamblingHorde'].includes(s.pending);
    if(mode==='defend-werewolves')return h==='werewolves'&&['howlingPack','moonlitAttack'].includes(s.pending);
    if(mode==='defend-sandmaws')return h==='sandmaws'&&['tremblingSands','burrowAmbush'].includes(s.pending);
    return false;
  }
  function completeRange(s,mode,r){
    if(!canRange(s,mode)||!r||!['shots','hits','food','cash','breaches'].every(k=>Number.isInteger(r[k])&&r[k]>=0)||r.hits>r.shots||r.shots>120||r.breaches>40)return false;
    if(!s.cheats.unlimitedAmmo&&r.shots>s.ammo)return false;
    if(!s.cheats.unlimitedAmmo)spend(s,'ammo',r.shots);
    const defense=mode.startsWith('defend-'),wild=mode==='wildlife';
    if(!defense)tick(s,'gather');
    if(defense){s.creatureSeen=true;s.pending=null;}
    if(s.result)return true;
    if(wild){
      const reward=Math.min(110,r.food,r.hits*24);
      gain(s,'food',reward);morale(s,reward>0?3:-2);
      log(s,'Wildlife hunt: '+r.hits+' hits, '+reward+' lb of food returned to the wagon.');
    }else{
      const bounty=defense?0:Math.min(150,r.cash,r.hits*24);
      gain(s,'cash',bounty);
      const failures=Math.min(5,r.breaches+(r.retreat?2:0));
      if(failures){
        wear(s,failures*5);hurt(s,failures*3,true);morale(s,-failures*2);
        log(s,'Creatures reached the wagon. The crew escaped, but suffered some losses.');
      }else{morale(s,4);log(s,'The crew held the creatures back safely.');}
      log(s,(defense?'Wagon defense: ':'Creature hunt: ')+r.hits+' defeated'+(bounty?', $'+bounty+' bounty collected.':'.'));
    }
    check(s);return true;
  }
  function score(s){return Math.max(0,Math.round(s.mile*2+avg(s)*5+s.morale*2+s.wagon*2+s.cash*.3-s.day*3));}
  function validate(s){
    if(!s||s.version!==1||!ROUTES[s.route]||!JOBS[s.job]||!DIFFICULTIES[s.difficulty]||!PACES[s.pace]||!RATIONS[s.ration])return false;
    if(!Array.isArray(s.crew)||s.crew.length<2||s.crew.length>6||!s.crew.every(p=>p&&typeof p.name==='string'&&p.name.length<=36&&Number.isFinite(p.health)&&p.health>=0&&p.health<=100))return false;
    if(typeof s.name!=='string'||s.name.length>36||typeof s.id!=='string'||!Array.isArray(s.log)||s.log.length>100||!s.log.every(x=>x&&Number.isFinite(x.day)&&typeof x.message==='string'&&x.message.length<500)||!Array.isArray(s.stops)||!s.stops.every(x=>route(s).stops.some(p=>p.name===x)))return false;
    if(typeof s.creatureSeen!=='boolean')return false;
    if(!Array.isArray(s.rumors)||!s.rumors.every(k=>['hollow','moonfang','sandsea'].includes(k)))return false;
    if(!s.cheats||!CHEATS.every(k=>typeof s.cheats[k]==='boolean')||typeof s.cheated!=='boolean'||s.pending!==null&&!EVENTS[s.pending]||![null,'won','lost'].includes(s.result))return false;
    return ['day','month','mile','wagon','morale','cash','food','water','medicine','parts','ammo','rng','events','tradeCount'].every(k=>typeof s[k]==='number'&&Number.isFinite(s[k])&&s[k]>=0)&&s.day>=1&&s.day<=5000&&s.month>=3&&s.month<=9&&s.mile<=route(s).distance&&s.wagon<=100&&s.morale<=100&&s.rng>0&&s.rng<=4294967295&&s.cash<=1000000&&['food','water','medicine','parts','ammo'].every(k=>s[k]<=10000)&&['Clear','Cloudy','Rain','Storm','Snow','Heat'].includes(s.weather);
  }
  const api={ROUTES,JOBS,DIFFICULTIES,PACES,RATIONS,ITEMS,CHEATS,EVENTS,newGame,advance,rest,gather,repair,treat,trade,resolve,cheat,migrate,creatureEncounter,seenCreature,canRange,completeRange,score,validate,price,count,avg,route,next,stop,terrain,atMarket,dateLabel};
  if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.Trail=api;
})(typeof globalThis!=='undefined'?globalThis:this);
