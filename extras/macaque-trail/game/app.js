(()=>{
'use strict';
const E=window.Trail,$=id=>document.getElementById(id),AUTO='macaque-trail.autosave.v1',PREFIX='macaque-trail.slot.v1.',PREF='macaque-trail.options.v1';
let state=null,chosen='silverpine',prefs={theme:'light',sound:false,secrets:[],seen:[],retro:true},modalKind='',toastTimer=0,lastArt='',audio=null,saveError=false,activeRange=null,fitPending=false;
function el(tag,cls,text){const n=document.createElement(tag);if(cls)n.className=cls;if(text!==undefined)n.textContent=text;return n;}
function append(parent,...kids){for(const k of kids)parent.append(k);return parent;}
function button(text,fn,cls='button secondary',disabled=false){let n=el('button',cls,text);n.type='button';n.disabled=disabled;n.addEventListener('click',fn);return n;}
function store(key,value){try{localStorage.setItem(key,JSON.stringify(value));return true;}catch(e){return false;}}
function read(key){try{return JSON.parse(localStorage.getItem(key)||'null');}catch(e){return null;}}
function gameRead(key){const s=E.migrate(read(key));return E.validate(s)?s:null;}
function toast(text){$('toast').textContent=text;clearTimeout(toastTimer);toastTimer=setTimeout(()=>$('toast').textContent='',3500);}
function setPref(){document.documentElement.dataset.theme=prefs.theme;document.documentElement.dataset.retro=String(prefs.retro);$('retro-btn').setAttribute('aria-pressed',String(prefs.retro));$('theme-btn').setAttribute('aria-pressed',String(prefs.theme==='dark'));$('sound-btn').setAttribute('aria-pressed',String(prefs.sound));$('sound-btn').textContent=prefs.sound?'♫':'♪';store(PREF,prefs);}
function audioCue(type='default'){if(!prefs.sound)return;try{audio ||=new (window.AudioContext||window.webkitAudioContext)();if(audio.state==='suspended')audio.resume().catch(()=>{});const o=audio.createOscillator(),g=audio.createGain(),t=audio.currentTime;o.type='sine';o.frequency.setValueAtTime(type==='error'?180:type==='success'?523:330,t);o.frequency.exponentialRampToValueAtTime(type==='success'?784:205,t+.14);g.gain.setValueAtTime(.035,t);g.gain.exponentialRampToValueAtTime(.0001,t+.18);o.connect(g);g.connect(audio.destination);o.start(t);o.stop(t+.2);}catch(e){}}
function rememberEncounter(){if(state&&E.seenCreature(state)&&E.route(state).horror&&!prefs.seen.includes(state.route)){prefs.seen.push(state.route);store(PREF,prefs);}}
function saveAuto(){if(!state)return;rememberEncounter();for(const k of state.rumors||[])if(!prefs.secrets.includes(k)){prefs.secrets.push(k);store(PREF,prefs);toast('Secret route discovered: '+E.ROUTES[k].name);}routeCards();saveError=!store(AUTO,state);$('save-status').textContent=saveError?'Save unavailable':'Autosaved';if(saveError)$('save-status').title='Local storage is unavailable. Keep this window open while playing.';}
function format(n){return Number.isInteger(n)?String(n):n.toFixed(1);}
function menu(kind,title,build){modalKind=kind;$('modal').classList.toggle('range-dialog',kind==='range');$('modal-title').textContent=title;const b=$('modal-body');b.replaceChildren();build(b);if(!$('modal').open)$('modal').showModal();queueFit();}
function closeModal(){if(activeRange){activeRange.finish(true);return;}if($('modal').open)$('modal').close();modalKind='';}
$('modal-close').onclick=closeModal;$('modal').addEventListener('cancel',e=>{if(activeRange){e.preventDefault();activeRange.finish(true);}});$('modal').addEventListener('close',()=>{if(!$('modal').open){if(activeRange){activeRange.destroy();activeRange=null;}modalKind='';}});
function ask(title,text,yes,caption='Continue'){menu('confirm',title,b=>{b.append(el('p','',text));let actions=el('div','modal-actions');actions.append(button('Cancel',closeModal),button(caption,()=>{closeModal();yes();},'button primary'));b.append(actions);});}
function fillSelect(id,objects){const t=$(id);t.replaceChildren();for(const [key,o] of Object.entries(objects)){const n=el('option','',o.name);n.value=key;t.append(n);}}
fillSelect('role',E.JOBS);fillSelect('difficulty',E.DIFFICULTIES);fillSelect('pace',E.PACES);fillSelect('ration',E.RATIONS);
const descriptions={relaxed:'More forgiving weather and resource costs.',standard:'Balanced supplies and everyday risks.',hardcore:'Greater hazards, higher prices and tougher recovery.'};
function setupInfo(){$('role-info').textContent=E.JOBS[$('role').value].description;$('difficulty-info').textContent=descriptions[$('difficulty').value];}
$('role').onchange=$('difficulty').onchange=setupInfo;$('difficulty').value='standard';setupInfo();
function routeCards(){
 const list=$('routes');list.replaceChildren();
 for(const [k,r] of Object.entries(E.ROUTES)){
   if(r.hidden)continue;
   const n=button('',()=>{chosen=k;routeCards();artSetup();},'route-option');n.setAttribute('aria-pressed',String(chosen===k));n.append(el('strong','',r.name),el('span','distance',r.distance+' miles'),el('span','',r.description));list.append(n);
 }
 $('recovered-route').hidden=!prefs.secrets.length;
 $('selected-map').textContent=E.ROUTES[chosen].hidden?'Selected: '+E.ROUTES[chosen].name:'';
 queueFit();
}
$('maps-btn').onclick=()=>menu('maps','Recovered trail maps',b=>{
 b.append(el('p','','These unusual maps lead through uncharted country.'));
 for(const k of prefs.secrets){const r=E.ROUTES[k];const n=button('',()=>{chosen=k;closeModal();routeCards();artSetup();},'choice');n.append(el('strong','',r.name),el('small','',r.distance+' miles · Uncharted route'));b.append(n);}
});
function paintArt(canvas,terrain,weather,day,setup,horror){if(prefs.retro){TrailScene.stop(canvas);TrailRange.travelArt(canvas,terrain,!!horror&&horror!=='sandmaws',day);}else TrailScene.paint(canvas,terrain,weather,day,setup,horror==='sandmaws'?undefined:horror);}
function artSetup(){requestAnimationFrame(()=>paintArt($('setup-art'),E.ROUTES[chosen].stops[0].terrain,'Clear',1,true,undefined));}
routeCards();
function showSetup(){closeModal();chosen='silverpine';routeCards();$('setup').hidden=false;$('play').hidden=true;const saved=gameRead(AUTO);$('continue-btn').hidden=!saved;artSetup();queueFit();}
function startGame(){const begin=()=>{state=E.newGame({name:$('leader').value,crew:$('crew-size').value,job:$('role').value,difficulty:$('difficulty').value,month:$('month').value,route:chosen});if($('mode').value==='sandbox'){E.cheat(state,'unlimitedSupplies',true);E.cheat(state,'invincible',true);E.cheat(state,'noWear',true);E.cheat(state,'noHazards',true);E.cheat(state,'unlimitedAmmo',true);}showGame();saveAuto();toast('Expedition started. Trade at the trailhead before departing if needed.');audioCue('success');};if(gameRead(AUTO))ask('Begin a new expedition?','This replaces the autosave. Any manual save slots remain unchanged.',begin,'Start new journey');else begin();}
function showGame(){if(!state)return;closeModal();rememberEncounter();$('setup').hidden=true;$('play').hidden=false;lastArt='';render();window.scrollTo(0,0);if(state.pending)eventMenu();else if(state.result)outcome();}
$('start-btn').onclick=startGame;
$('continue-btn').onclick=()=>{const saved=gameRead(AUTO);if(saved){state=saved;showGame();}else toast('No readable autosave.');};
$('new-btn').onclick=()=>{if(state&&!$('play').hidden){saveAuto();showSetup();}else showSetup();};
$('home-link').onclick=e=>{e.preventDefault();$('new-btn').click();};
function progressBar(pct){const b=el('div','bar'),i=el('i',pct<35?'warn':'');i.style.width=Math.max(0,Math.min(100,pct))+'%';b.append(i);return b;}
function render(){
 if(!state)return;const s=state,r=E.route(s),next=E.next(s),here=E.stop(s),n=E.count(s);
 $('expedition-title').textContent=r.name;$('expedition-caption').textContent=s.name+'’s expedition · '+E.JOBS[s.job].name+' · '+E.DIFFICULTIES[s.difficulty].name;
 $('cheat-mark').hidden=!s.cheated;$('date').textContent=E.dateLabel(s);$('weather').textContent=s.weather;$('terrain').textContent=E.terrain(s);$('location').textContent=here?'Trading post':s.mile===0?'Trailhead':s.result==='won'?'Journey complete':'En route';
 $('destination').textContent=here?here.name:s.mile===0?'The trailhead':next?next.name:r.stops.at(-1).name;
 $('mileage').textContent=s.mile+' / '+r.distance+' mi';$('next-mile').textContent=next?(next.mile-s.mile)+' mi to '+next.name:'Expedition destination reached';
 const track=$('route-track');track.replaceChildren(el('div','route-line'));const fill=el('div','route-fill');fill.style.width=s.mile/r.distance*100+'%';track.append(fill);
 for(const p of [{mile:0,name:'Trailhead'},...r.stops]){let d=el('span','route-dot'+(s.mile>=p.mile?' done':''));d.style.left=p.mile/r.distance*100+'%';d.title=p.name+' · '+p.mile+' miles';track.append(d);}
 const current=el('span','route-dot current');current.style.left=s.mile/r.distance*100+'%';current.title='Current location · '+s.mile+' miles';track.append(current);
 const labels=$('route-labels');labels.replaceChildren();for(const p of [{name:'Trailhead'},...r.stops])labels.append(el('span','',p.name));
 const stats=$('stats');stats.replaceChildren();
 for(const [name,key,unit,symbol,low] of [['Food','food','lb','◈',s.food<n*4],['Water','water','gal','◒',s.water<n*4],['Cash','cash','','$',s.cash<20],['Medicine','medicine','kits','+',s.medicine<1],['Parts','parts','kits','⚙',s.parts<1],['Ammo','ammo','rds','•',s.ammo<12&&!s.cheats.unlimitedAmmo],['Wagon','wagon','%','▣',s.wagon<30]]){
   const b=el('div','stat'+(low?' low':'')),l=el('div','stat-label'),v=el('div','stat-value',key==='cash'?'$'+format(s[key]):key==='ammo'&&s.cheats.unlimitedAmmo?'∞':format(s[key]));l.append(el('span','stat-symbol',symbol),el('span','',name));if(unit)v.append(el('small','',unit));b.append(l,v);stats.append(b);
 }
 const crew=$('crew-list');crew.replaceChildren();$('crew-count').textContent=n+' / '+s.crew.length+' able to travel';
 s.crew.forEach((p,i)=>{const row=el('div','crew'),info=el('div');info.append(el('div','crew-name',p.name),el('div','crew-status',p.condition+' · '+Math.round(p.health)+'%'),progressBar(p.health));row.append(el('div','avatar',p.name.slice(0,1).toUpperCase()),info,button('Treat',()=>act(()=>E.treat(s,i),'Treatment applied.'),'button secondary',p.health===0||p.health>=100||s.medicine<1||!!s.result||!!s.pending));crew.append(row);});
 $('morale-val').textContent=Math.round(s.morale)+'%';$('morale-bar').style.width=s.morale+'%';$('morale-bar').className=s.morale<35?'warn':'';
 $('day-count').textContent='Day '+s.day;report($('report'),s.log.slice(0,2));$('pace').value=s.pace;$('ration').value=s.ration;
 const blocked=!!s.result||!!s.pending;
 $('pace').disabled=$('ration').disabled=$('travel-days').disabled=blocked;
 $('travel-btn').disabled=!!s.result||!s.pending&&s.wagon<=0;$('travel-btn').textContent=s.pending?'Resolve encounter →':s.result?'Expedition ended':'Travel onward →';
 $('rest-btn').disabled=$('gather-btn').disabled=blocked;$('repair-btn').disabled=blocked||s.parts<1||s.wagon>=100;$('trade-btn').disabled=blocked||!E.atMarket(s);$('cheats-btn').disabled=!!s.result;
 $('hunt-btn').disabled=!E.canRange(s,'wildlife');$('bounty-btn').hidden=!r.horror||!E.seenCreature(s);$('bounty-btn').textContent=r.horror==='sandmaws'?'Hunt Sandmaws':r.horror==='werewolves'?'Hunt werewolves':'Hunt zombies';$('bounty-btn').disabled=!E.canRange(s,r.horror);
 $('action-note').textContent=s.result?'Your expedition has ended. Start a new journey or load a saved game.':s.pending?'An encounter needs your decision.':s.ammo<1&&!s.cheats.unlimitedAmmo?'Out of ammunition. Buy rounds at a trading post.':s.wagon<=0?'The wagon is broken. Salvage spare parts, then repair it.':E.atMarket(s)?'Trade for provisions here or continue along the trail.':'Travel stops automatically for events and settlements.';
 $('advice').textContent=s.food<n*5?'Food is running low. Explore and gather provisions or trade at the next settlement.':s.water<n*5?'Water is running low. Collect water before traveling farther.':s.wagon<30?'The wagon is wearing down. Use a spare part to restore its condition.':E.avg(s)<70?'Slow your pace and camp for a day. Treat injured travelers with medicine.':E.terrain(s)==='desert'?'Keep extra water in dry country.':'Cautious travel reduces wagon wear. Generous rations improve health and morale.';
 const revealed=E.seenCreature(s)?r.horror:undefined;const artKey=[prefs.retro,revealed,E.terrain(s),s.weather,Math.floor(s.day/3),$('trail-art').clientWidth].join(':');if(lastArt!==artKey){lastArt=artKey;requestAnimationFrame(()=>{if(state===s&&!$('play').hidden)paintArt($('trail-art'),E.terrain(s),s.weather,s.day,false,revealed);});}queueFit();
}
function report(box,entries){box.replaceChildren();for(const entry of entries){const item=el('div','report-entry');item.append(el('time','', 'Day '+entry.day),el('p','',entry.message));box.append(item);}}
function act(fn,message=''){if(!state)return;const result=fn();if(result===false){toast('That action is unavailable.');audioCue('error');return false;}saveAuto();render();if(message)toast(message);audioCue();if(state.pending)eventMenu();else if(state.result)outcome();return true;}
$('pace').onchange=()=>{state.pace=$('pace').value;saveAuto();render();};$('ration').onchange=()=>{state.ration=$('ration').value;saveAuto();render();};
$('travel-btn').onclick=()=>{if(state.pending)eventMenu();else act(()=>E.advance(state,Number($('travel-days').value)));};
$('rest-btn').onclick=()=>act(()=>E.rest(state),'Camp rested.');
$('repair-btn').onclick=()=>act(()=>E.repair(state),'Wagon repaired.');
$('gather-btn').onclick=()=>menu('gather','Explore & gather',b=>{b.append(el('p','','Each expedition takes one day and uses food and water. Choose what your party will search for.'));for(const [k,name,desc]of [['forage','Gather provisions','Look for berries, roots and other edible plants.'],['water','Find fresh water','Collect water from safe rivers and springs.'],['salvage','Salvage useful gear','Search for spare wagon parts or small trade items.']]){let a=button('',()=>{closeModal();act(()=>E.gather(state,k));},'choice');a.append(el('strong','',name),el('small','',desc));b.append(a);}});
function market(){if(!state||!E.atMarket(state)||state.result||state.pending)return;menu('market','Trading post',b=>{b.append(el('p','','Available cash: $'+format(state.cash)+'. Supplies are priced by the lot. Selling pays 55% of the listed price.'));for(const [k,i]of Object.entries(E.ITEMS)){let row=el('div','market-row'),left=el('div'),right=el('div'),p=E.price(state,k);left.append(el('strong','',i.name),el('small','','In wagon: '+format(state[k])+' '+i.unit+' · '+i.lot+' per lot'));right.append(button('Buy $'+p,()=>{if(act(()=>E.trade(state,k,true)))market();},'button primary',state.cash<p),button('Sell $'+Math.floor(p*.55),()=>{if(act(()=>E.trade(state,k,false)))market();},'button secondary',state[k]<i.lot));row.append(left,right);b.append(row);}});}
$('trade-btn').onclick=market;
function openRange(mode,practice=false){
 const campaign=practice?null:state;
 if(!practice&&!E.canRange(campaign,mode)){toast('This hunt is unavailable. Check supplies or resolve the encounter.');return;}
 const terrain=mode.includes('sandmaws')?'desert':practice?(mode==='wildlife'?'forest':'mountains'):E.terrain(campaign);
 const options={mode,terrain,ammo:practice?48:campaign.ammo,unlimited:practice?false:campaign.cheats.unlimitedAmmo,difficulty:practice?'standard':campaign.difficulty,seed:Date.now()};
 menu('range',TrailRange.MODES[mode],b=>{
   activeRange=TrailRangeUI.start(b,options,result=>{
     activeRange=null;
     if(campaign&&state===campaign){E.completeRange(campaign,mode,result);saveAuto();render();}
     menu('range-result',mode.startsWith('defend-')?'Defense report':'Hunt report',box=>{
       const recap=el('div','range-summary');for(const [label,value]of [['Targets down',result.hits],['Shots fired',result.shots],['Food recovered',Math.min(110,result.food)+' lb'],['Bounty',mode.startsWith('defend-')?'—':'$'+Math.min(150,result.cash)],...(mode!=='wildlife'?[['Breaches',result.breaches],['Retreated',result.retreat?'Yes':'No']]:[])]){
         const item=el('div','stat');item.append(el('div','stat-label',label),el('div','stat-value',String(value)));recap.append(item);}
       box.append(recap,el('p','',practice?'Practice session — your campaign is unchanged.':mode==='wildlife'?'Hunting used one day of supplies. Recovered food and spent ammunition are saved.':'The result is saved. Check the trail report and crew condition.'));
       const actions=el('div','modal-actions');if(practice)actions.append(button('Play again',()=>openRange(mode,true)));actions.append(button(practice?'Finish practice':'Return to trail',()=>{closeModal();if(campaign?.result)outcome();},'button primary'));box.append(actions);
     });
   },audioCue);
 });
}
$('hunt-btn').onclick=()=>openRange('wildlife');$('bounty-btn').onclick=()=>openRange(E.route(state).horror);
$('arcade-btn').onclick=()=>menu('arcade','Practice range',b=>{
 b.append(el('p','','Practice your aim without affecting your saved journey.'));
 b.append(button(TrailRange.MODES.wildlife,()=>openRange('wildlife',true),'choice'));
 if(prefs.seen.length)b.append(button('Discovered encounters',()=>menu('discovered','Discovered encounters',box=>{
   for(const k of prefs.seen){const mode=E.ROUTES[k].horror;box.append(button(TrailRange.MODES[mode],()=>openRange(mode,true),'choice'));}
 }),'choice'));
});
function eventMenu(){if(!state?.pending)return;rememberEncounter();const id=state.pending,e=E.EVENTS[id];menu('event',e.title,b=>{b.append(el('p','',e.text));const defense=E.route(state).horror?'defend-'+E.route(state).horror:null;
 if(defense&&['deadCamp','shamblingHorde','howlingPack','moonlitAttack','tremblingSands','burrowAmbush'].includes(id)){const a=button('',()=>openRange(defense),'choice action-choice',!E.canRange(state,defense));a.append(el('strong','','Defend the wagon'),el('small','','Play the shooting encounter. Protect your crew with available ammunition.'));b.append(a);}
 e.choices.forEach(([title,description],i)=>{const unavailable=i===0&&((id==='ford'&&state.cash<25)||(id==='traveler'&&(state.food<8||state.water<4))||(id==='illness'&&state.medicine<1)||(['deadCamp','howlingPack','tremblingSands'].includes(id)&&state.parts<1)||(['shamblingHorde','burrowAmbush'].includes(id)&&state.food<12)||(id==='moonlitAttack'&&(state.food<8||state.water<4)));const a=button('',()=>{closeModal();act(()=>E.resolve(state,i));},'choice',unavailable);a.append(el('strong','',title),el('small','',description+(unavailable?' · Not enough supplies.':'')));b.append(a);});});}
function pageControls(box,index,total,callback){const row=el('div','modal-actions page-controls');row.append(button('Previous',()=>callback(index-1),'button secondary',index===0),el('span','page-counter',(index+1)+' / '+total),button('Next',()=>callback(index+1),'button secondary',index+1>=total));box.append(row);}
function journal(index=0){menu('journal','Trail journal',b=>{const entries=state.log.slice(index*5,index*5+5),box=el('div','report');report(box,entries);b.append(box);pageControls(b,index,Math.max(1,Math.ceil(state.log.length/5)),journal);});}
$('journal-btn').onclick=()=>journal();
function outcome(){if(!state?.result)return;menu('outcome',state.result==='won'?'Expedition completed':'Expedition ended',b=>{let o=el('div','outcome');o.append(el('h3','',state.result==='won'?'You reached '+E.route(state).stops.at(-1).name+'!':'The trail proved too difficult.'),el('p','',state.day+' days · '+state.mile+' miles · '+E.count(state)+' travelers remaining'),el('p','','Expedition score'),el('b','',String(E.score(state))),el('p','',state.cheated?'Sandbox run — cheats were used.':'Survival campaign — no cheats used.'));b.append(o);const actions=el('div','modal-actions');actions.append(button('View journal',()=>{$('journal-btn').click();}),button('New journey',showSetup,'button primary'));b.append(actions);audioCue(state.result==='won'?'success':'error');});}
function cheats(){if(!state||state.result)return;menu('cheats','Cheats & sandbox tools',b=>{b.append(el('p','','These options affect only your private single-player expedition. Using any cheat marks the run as a sandbox run.'));const descriptions={unlimitedSupplies:['Unlimited provisions','Food and water are not consumed during daily travel.'],invincible:['Invincible travelers','Living travelers stay healthy.'],noWear:['Indestructible wagon','Prevent all new damage to the wagon.'],noHazards:['No random hazards','Prevent new random encounters and gathering injuries.'],doubleMiles:['Double travel distance','Travel twice as far each day.'],unlimitedAmmo:['Unlimited ammunition','Hunt without spending rounds.']};for(const k of E.CHEATS){const row=el('div','cheat-row'),l=el('label'),check=el('input');check.type='checkbox';check.checked=state.cheats[k];check.id='cheat-'+k;l.htmlFor=check.id;l.append(el('strong','',descriptions[k][0]),el('small','',descriptions[k][1]));check.onchange=()=>{E.cheat(state,k,check.checked);saveAuto();render();};row.append(l,check);b.append(row);}const quick=el('div','cheat-buttons');for(const [k,label]of [['resupply','Full resupply'],['heal','Restore / revive crew'],['repair','Restore wagon'],['cash','Add $1,000'],['ammo','Add 120 rounds'],['next','Jump to next settlement']])quick.append(button(label,()=>{E.cheat(state,k);saveAuto();render();toast(label+' applied.');if(state.result)outcome();}));quick.append(button('Reveal secret expeditions',()=>{prefs.secrets=['hollow','moonfang','sandsea'];store(PREF,prefs);routeCards();toast('Unusual maps recovered. Look for Recovered trail maps when you start a new journey.');},'button secondary',prefs.secrets.length===3));b.append(quick);});}
$('cheats-btn').onclick=cheats;
function saves(){menu('saves','Save & load',b=>{b.append(el('p','','Your autosave updates after every action. Three manual save slots let you keep separate journeys.'));for(const [key,title]of [[AUTO,'Autosave'],...Array.from({length:3},(_,i)=>[PREFIX+(i+1),'Slot '+(i+1)])]){const data=gameRead(key),row=el('div','slot-row'),left=el('div'),right=el('div');left.append(el('strong','',title),el('small','',data?data.name+' · '+E.route(data).name+' · day '+data.day+' · '+data.mile+' mi':'Empty'));if(key!==AUTO){right.append(button('Save',()=>{const commit=()=>{if(store(key,state)){toast('Saved to '+title+'.');saves();}else toast('Could not write the save.');};if(data)ask('Overwrite '+title+'?','The journey in this manual slot will be replaced.',commit,'Overwrite');else commit();},'button secondary',!state));}right.append(button('Load',()=>{const load=()=>{const saved=gameRead(key);if(!saved){toast('Save is unreadable.');return;}state=saved;saveAuto();showGame();toast('Loaded '+title+'.');};if(state&&key!==AUTO)ask('Load '+title+'?','Your autosave will be replaced by this journey. Other manual slots are unchanged.',load,'Load journey');else load();},'button primary',!data));row.append(left,right);b.append(row);}});}
$('saves-btn').onclick=saves;
function guide(index=0){menu('help','Field guide',b=>{const items=[['Goal','Reach the final settlement with surviving travelers. Three initial fictional routes offer different terrain and distance. Rumors found while salvaging may reveal bonus expeditions.'],['Travel','Choose a pace, ration size and number of days. Travel stops for an encounter or trading post, so no important decision is skipped.'],['Survival','Food and water are consumed each day. Hungry, thirsty or exhausted travelers lose health. Rest, use medicine or choose a slower pace.'],['Wagon','Condition decreases while traveling. Use parts to repair it. If stranded, salvage gear or trade at a nearby post.'],['Trading','Trade only at the trailhead or a settlement. Explore and gather provisions or water anywhere between posts.'],['Cheats','Open Cheats to turn on invincibility, unlimited supplies, double travel distance and other sandbox features.'],['Saves','An autosave is written after each action. Use the three manual slots to keep backup journeys.'],['Hunting','Hunt for food. Buy ammunition at trading posts. Aim with pointer or arrows / WASD and click or Space to shoot. Hunting uses a day.'],['Controls','Tab moves between controls, Enter activates a selected button, and Escape closes a dialog. F11 toggles fullscreen in the desktop app.']];for(const [head,copy]of items.slice(index*3,index*3+3)){b.append(el('h3','',head),el('p','',copy));}pageControls(b,index,Math.ceil(items.length/3),guide);});}
$('help-btn').onclick=()=>guide();
const savedPrefs=read(PREF);if(savedPrefs){prefs.theme=savedPrefs.theme==='dark'?'dark':'light';prefs.sound=!!savedPrefs.sound;prefs.retro=savedPrefs.retro!==false;prefs.seen=Array.isArray(savedPrefs.seen)?[...new Set(savedPrefs.seen.filter(k=>['hollow','moonfang','sandsea'].includes(k)))]:[];prefs.secrets=Array.isArray(savedPrefs.secrets)?[...new Set(savedPrefs.secrets.filter(k=>['hollow','moonfang','sandsea'].includes(k)))]:[];}setPref();
$('retro-btn').onclick=()=>{prefs.retro=!prefs.retro;setPref();lastArt='';if($('play').hidden)artSetup();else render();};$('theme-btn').onclick=()=>{prefs.theme=prefs.theme==='dark'?'light':'dark';setPref();};$('sound-btn').onclick=()=>{prefs.sound=!prefs.sound;setPref();audioCue('success');};
function fitLayout(){fitPending=false;
 const stage=$('game-stage'),shell=$('game-shell'),dialog=$('modal');
 if(innerWidth>=620){
   const width=Math.min(1500,Math.max(980,stage.clientWidth));
   shell.style.setProperty('--fit-width',width+'px');
   const scale=Math.min(1,stage.clientWidth/Math.max(1,shell.offsetWidth),(stage.clientHeight-2)/Math.max(1,shell.offsetHeight));
   shell.style.setProperty('--fit-scale',String(Math.max(.1,scale)));
   if(dialog.open){const scale=Math.min(1,(innerWidth-20)/Math.max(1,dialog.offsetWidth),(innerHeight-20)/Math.max(1,dialog.offsetHeight));dialog.style.setProperty('--dialog-fit',String(Math.max(.1,scale)));}
 }else{shell.style.removeProperty('--fit-width');shell.style.removeProperty('--fit-scale');dialog.style.removeProperty('--dialog-fit');}
}
function queueFit(){if(!fitPending){fitPending=true;requestAnimationFrame(fitLayout);}}
const layoutObserver=new ResizeObserver(queueFit);layoutObserver.observe($('game-stage'));layoutObserver.observe($('game-shell'));layoutObserver.observe($('modal'));
let resizeTimer;window.addEventListener('resize',()=>{queueFit();clearTimeout(resizeTimer);resizeTimer=setTimeout(()=>{if($('play').hidden)artSetup();else{lastArt='';render();}},120);});
routeCards();showSetup();queueFit();
})();
