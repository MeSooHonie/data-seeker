// Data Seeker · Jordan Holmes · See LICENSE for terms.
(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const token = document.documentElement.dataset.session;
  const desktop = !!token;
  const fmt = n => n.toLocaleString('en-CA',{maximumFractionDigits:3});
  function size(n) {
    const i = n ? Math.min(5,Math.max(0,Math.floor(Math.log10(n)/3))) : 0;
    return fmt(n/1000**i)+' '+['B','kB','MB','GB','TB','PB'][i];
  }
  function text(id,t) { $(id).textContent=t; }
  function element(type,c,t) {
    const node=document.createElement(type);
    node.className=c;
    if (t!==undefined) node.textContent=t;
    return node;
  }
  function announce(id,t,error=false) {
    text(id,t); $(id).classList.toggle('warning',error);
  }
  async function api(method, data={}) {
    const response=await fetch('/api/'+method, {method:'POST',mode:'same-origin',redirect:'error',
      headers:{'Content-Type':'application/json','X-Data-Seeker':token},body:JSON.stringify(data)});
    const obj=await response.json();
    if (!response.ok) throw Error(obj.error || 'Cannot reach the desktop studio.');
    return obj;
  }

  // A static family of projected, tilted ellipses with a shared focal point.
  const svg=$('orbit');
  function draw(type,attrs) {
    const e=document.createElementNS('http://www.w3.org/2000/svg',type);
    for (const [k,v] of Object.entries(attrs)) e.setAttribute(k,v);
    svg.append(e);return e;
  }
  for(let i=0;i<25;i++){
    const rx=182-4.1*i, ry=73-1.54*i, rot=-15+5.55*i;
    const transform='rotate('+rot+' 251 124)';
    draw('ellipse',{cx:251,cy:124,rx,ry,transform,fill:'none',stroke:'#78efc3','stroke-width':0.87,opacity:0.26+i*.016});
    if (i%4===0) {
      const angle=i*1.85+.1;
      draw('circle',{cx:251+rx*Math.cos(angle),cy:124+ry*Math.sin(angle),r:3.5,transform,fill:i%8?'#f6b96a':'#c6ffde'});
    }
  }
  for(const r of [27,19,8]) draw('circle',{cx:251,cy:124,r,fill:r===8?'#ffce83':'#102523',stroke:r===8?'#ffe4aa':'#73ceae'});
  draw('path',{d:'M9 124h208M285 124h183',stroke:'#639987','stroke-dasharray':'3 6'});
  draw('text',{x:350,y:217,fill:'#8ab9a8','font-size':'10','font-family':'monospace'}).textContent='JH / DS—01';

  let selected=Seeker.sample, index=null, packet=null, version=0, planVersion=0, busy=false;
  function clearPacket(msg='') {
    version++; packet=null; $('packet').hidden=true; $('preview').open=false;
    $('sources').replaceChildren(); text('prompt','');
    text('copy','Copy model prompt');announce('searchNote',msg);
  }
  function counts(stats) {
    index=stats;
    text('nFiles', stats ? fmt(stats.files) : '—');
    text('nChunks',stats ? fmt(stats.chunks) : '—');
    text('nBytes',stats ? size(stats.bytes) : '—');
  }
  function freeze(on) {
    busy=on;
    for(const id of ['brief','build','upload','restore','all','speak','ask','askMic','query']) $(id).disabled=on;
  }
  function showPlan(plan) {
    text('cap',size(plan.budget_bytes));
    announce('parseMsg', 'Topic · '+plan.topic);
  }
  async function parse() {
    const current=++planVersion;
    const request=$('brief').value;
    try {
      const p=desktop ? await api('plan',{request}) : Seeker.request(request);
      if (current===planVersion) showPlan(p);
    } catch(e) {
      if (current!==planVersion) return;
      text('cap','—');announce('parseMsg',e.message,true);
    }
  }
  function invalid() {
    counts(null);clearPacket('Build the new selection before searching.');
    announce('note',desktop ? 'The previous index is unchanged until a build succeeds.' :
      selected===Seeker.sample ? 'Sample notes selected.' : selected.length+' selected files.');
  }
  let debounce;
  $('brief').addEventListener('input',()=>{
    planVersion++;invalid();clearTimeout(debounce);debounce=setTimeout(parse,350);
  });
  $('all').onchange=invalid;
  $('query').oninput=()=>clearPacket('Search again to refresh the evidence.');
  function render(data) {
    if (!data.sources.length) {
      announce('searchNote','No matching passages. Try a keyword in the source text or broaden the brief.');
      return;
    }
    packet=data;
    announce('searchNote', data.sources.length+' cited '+(data.sources.length===1?'passage':'passages')+
      ' · '+fmt([...data.prompt].length)+' prompt characters');
    data.sources.forEach((row,i)=>{
      const card=element('details','source');
      const title=element('summary','');
      title.append(element('b','sid',row.id),element('bdi','path',row.path),
        element('span','lines','L'+row.start+(row.start===row.end?'':'–'+row.end)));
      card.append(title,element('p','excerpt',row.text));card.open=i===0;
      $('sources').append(card);
    });
    text('prompt',data.prompt);$('packet').hidden=false;
  }
  async function search() {
    const question=$('query').value.trim();
    clearPacket();
    if (!index) return announce('searchNote','Build a library first.');
    if (!question) return announce('searchNote','Enter a question or keywords.');
    const v=version;
    announce('searchNote','Ranking passages…');
    try {
      const data=desktop ? await api('search',{question}) : Seeker.search(index,question);
      if (v===version) render(data);
    } catch(e) { if(v===version) announce('searchNote',e.message,true); }
  }

  async function build() {
    if(busy) return;
    freeze(true);planVersion++;clearTimeout(debounce);
    clearPacket();counts(null);
    announce('note','Building the index. Keep this page open…');
    const request=$('brief').value, all=$('all').checked;
    try {
      const p=desktop ? await api('plan',{request}) : Seeker.request(request);
      showPlan(p);
      const stats=desktop ? await api('build',{request,all}) : Seeker.build(selected,p,all);
      counts(stats);
      const skipped=Object.entries(stats.skipped||{}).map(([k,v])=>k.replaceAll('_',' ')+' '+v);
      const label=desktop ? 'Local index ready. '+stats.reused+' files reused. '+skipped.join(' · ') :
        (selected===Seeker.sample?'Sample notes':'Selected files')+' · '+stats.files+' of '+selected.length+' indexed in memory.';
      announce('note',label);
      if (!stats.files) announce('searchNote','No files matched this topic. Change the brief or include all files.');
      else await search();
    } catch(e) {
      announce('note',e.message,true);
    } finally { freeze(false); }
  }

  $('build').onclick=build;
  $('askForm').onsubmit=e=>{e.preventDefault();if(!busy)search();};
  $('upload').onclick=()=>$('files').click();
  $('restore').onclick=()=>{
    selected=Seeker.sample;
    $('brief').value=$('brief').defaultValue;
    $('query').value=$('query').defaultValue;
    $('all').checked=false;
    build();
  };
  $('files').onchange=async e=>{
    const files=Array.from(e.target.files);e.target.value='';
    if(!files.length) return;
    freeze(true);
    try {
      if(files.length>50 || files.reduce((n,f)=>n+f.size,0)>5e6) throw Error('Select up to 50 files, 5 MB total.');
      if(new Set(files.map(f=>f.name)).size!==files.length) throw Error('Use unique filenames for unambiguous citations.');
      const next=[];
      for(const f of files) {
        if(f.name.startsWith('.') || !/\.(md|txt|rst)$/i.test(f.name)) throw Error('Choose .txt, .md or .rst files only.');
        const data=new TextDecoder('utf-8',{fatal:true}).decode(await f.arrayBuffer());
        if (data.includes('\0')) throw Error('A selected file contains binary data.');
        next.push({path:f.name,text:data});
      }
      selected=next;invalid();
      announce('note',next.length+' selected. Edit the brief or include all files, then build.');
    }catch(err){announce('note',err.message+' Selection unchanged.',true);}
    finally{freeze(false);}
  };
  $('copy').onclick=async()=>{
    const p=packet;if(!p) return;
    try { await navigator.clipboard.writeText(p.prompt); if(p===packet) text('copy','Copied ✓'); }
    catch {
      if(p!==packet) return;
      $('preview').open=true;
      const range=document.createRange();range.selectNodeContents($('prompt'));
      const selection=window.getSelection();selection.removeAllRanges();selection.addRange(range);
      announce('searchNote','Copy the selected prompt below.');
    }
  };
  function saveJSON(name,value) {
    const a=element('a','');a.download=name;
    a.href=URL.createObjectURL(new Blob([JSON.stringify(value,null,2)],{type:'application/json'}));
    document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),20000);
  }
  $('download').onclick=()=>{if(packet)saveJSON('data-seeker-evidence.json',packet);};

  let microphone;
  function dictate(id) {
    const alertId=id==='brief'?'speechNote':'searchNote';
    const fallback='On-device speech is unavailable here. Type or use your keyboard’s dictation.';
    if (microphone) {microphone.stop();return;}
    try {
      const Recognition=window.SpeechRecognition||window.webkitSpeechRecognition;
      if (!Recognition || !('processLocally' in Recognition.prototype)) throw Error();
      const r=new Recognition();
      r.processLocally=true;
      if (r.processLocally!==true) throw Error();
      r.lang='en-US';r.continuous=false;r.interimResults=false;
      r.onresult=e=>{
        if (busy) return;
        $(id).value=e.results[0][0].transcript.trim();
        $(id).dispatchEvent(new Event('input'));
        announce(alertId, 'Check the transcript before continuing.');
      };
      r.onerror=()=>announce(alertId,fallback);
      r.onend=()=>{
        microphone=null;
        if ($(alertId).textContent.startsWith('Listening')) announce(alertId,'No transcript. Try again or type.');
      };
      r.start();microphone=r;announce(alertId,'Listening on device… Press again to stop.');
    } catch { microphone=null;announce(alertId,fallback); }
  }
  $('speak').onclick=()=>dictate('brief');$('askMic').onclick=()=>dictate('query');

  function traffic(job) {
    const hit=Number($('hot').value);
    text('hotRate',fmt(hit)+'%');
    const a=Seeker.sparse(job,hit);
    text('activeP',fmt(a.active)+'B');
    text('payload',a.feasible ? size(a.payload*1e9) : '—');
    text('transfer',a.feasible ? fmt(a.milliseconds)+' ms' : '—');
    text('target',a.feasible ? 'Need ≥ '+fmt(Math.ceil(a.minimumHit*100)/100)+'% hits to move at most '+fmt(a.target)+' GB.' : 'Outside this scenario’s memory allowance.');
    text('ceiling','Shared weights take '+fmt(a.shared)+' GB. Routed weights add '+fmt(a.routed)+' GB per step before caching. '+
      (a.feasible ? 'This assumes the working set fits and the rest of memory serves as a cache.' : 'This example needs enough free memory for both.'));
  }
  function model(){
    const inputs=['params','bits','ram','reserve','link','eff'].map($);
    try {
      if(inputs.some(i=>!i.value||!i.validity.valid)) throw Error('Check that all entries are within the displayed limits.');
      const job=Object.fromEntries(inputs.map(i=>[i.id,Number(i.value)]));
      const {total,available,missing,speed,seconds}=Seeker.weights(job);
      traffic(job);
      document.querySelectorAll('[data-b]').forEach(b=>b.setAttribute('aria-pressed',String(Number(b.dataset.b)===job.params)));
      $('estimate').hidden=false;text('mathError','');
      text('weight',fmt(total)+' GB');
      $('resident').style.width=100*Math.min(1,available/total)+'%';
      text('fits',fmt(Math.min(available,total))+' GB resident');
      text('missing',fmt(missing)+' GB short');
      text('floor',missing ? 'At '+fmt(speed)+' GB/s of payload, moving the missing weights takes at least '+
        fmt(seconds)+' seconds per full pass.' : 'Raw weights fit this allowance. Actual runtime needs may be higher.');
      text('equation', $('params').value+'B × '+$('bits').value+' bits ÷ 8 = '+fmt(total)+' GB');
    }catch(e){
      text('mathError',e.message);$('estimate').hidden=true;
      for(const id of ['activeP','payload','transfer','ceiling','hotRate','target']) text(id,'—');
    }
  }
  const defaults={params:300,bits:4,ram:128,reserve:16,link:10,eff:80};
  for(const id of Object.keys(defaults)) $(id).oninput=model;
  $('hot').oninput=model;
  document.querySelectorAll('[data-b]').forEach(b=>b.onclick=()=>{$('params').value=b.dataset.b;model();});
  $('reset').onclick=()=>{text('hwOrigin','');$('hot').value=90;for(const [k,v] of Object.entries(defaults)) $(k).value=v;model();};
  let timer;
  function trace(){
    const slots=+$('slots').value, step=+$('step').value;
    const {cache,hits,misses}=Seeker.replay(DS_TRACE,step,slots);
    const pair=DS_TRACE[step-1];
    text('slotsTxt',slots+' / 8');text('stepTxt',step+' / 32');
    $('experts').replaceChildren(...Array.from({length:8},(_,i)=>{
      const active=pair.includes(i), resident=cache.includes(i);
      const box=element('div','expert'+(active?' active':resident?' cached':''),'E'+i);
      box.title='Expert '+i+(active?' · routed':'')+(resident?' · cached':' · on disk');
      return box;
    }));
    text('hits',hits);text('misses',misses);text('reads',fmt(misses*DS_RUN.expert_bytes)+' B');
    text('route','Step '+step+' selected E'+pair.join(' and E')+'. Cached from oldest to newest · E'+cache.join(' → E')+'.');
    text('measured','Python reference run · 2 slots · '+DS_RUN.hits+' hits · '+DS_RUN.misses+
      ' loads · maximum absolute difference '+DS_RUN.max_error.toExponential(3)+' vs all eight experts in memory.');
  }
  function pause(){clearInterval(timer);timer=null;text('play','Play trace ▶');}
  $('slots').oninput=trace;$('step').oninput=()=>{pause();trace();};
  $('play').onclick=()=>{
    if(timer) return pause();
    if(+$('step').value===32) $('step').value=1;
    trace();text('play','Pause Ⅱ');
    timer=setInterval(()=>{ $('step').value=Number($('step').value)+1;trace();if(+$('step').value===32) pause(); },550);
  };
  const descriptions={
    drift:'The preferred region changes every 16 steps, with occasional detours.',
    scatter:'Each step starts from a randomly selected direction on the router.',
    mixed:'A recurring direction alternates with a scan across four other sectors.',
    sequential:'The router spends four steps in each sector before moving on.'
  };
  function compare(){
    const n=+$('capacity').value, key=$('pattern').value;
    const row=DS_COMPARE.results[key][n-1];
    text('workload',descriptions[key]);text('slotsUsed',n+' / 8');
    $('comparison').replaceChildren();
    for(const [id,label] of [['lru','Least recently used'],['frequency','Aged frequency'],
                             ['neural','Neural prediction'],['optimum','Offline minimum']]){
      const bar=element('div','policy '+id), track=element('div','rail'), fill=element('div','fill');
      fill.style.width=(100*row[id]/row.requests)+'%';
      track.append(fill);
      bar.append(element('span','',label),track,element('b','',row[id]));
      $('comparison').append(bar);
    }
    text('demand',row.requests);text('cacheHits',row.requests-row.neural);
    text('headroom',row.neural-row.optimum);
    const diff=row.lru-row.neural;
    const change=diff===0?'the same number of loads as':Math.abs(diff)+(diff>0?' fewer':' more')+' loads than';
    text('verdict','The neural rule used '+change+' recency. All three online policies produced identical layer outputs on this trace.');
  }
  $('capacity').oninput=compare;$('pattern').onchange=compare;
  function planMemory(){
    const gb=+$('systemRam').value;
    const slots=Math.floor((gb-22)/2.25);
    const row=DS_PLANS[slots-8];
    text('systemSize',gb+' GB');
    text('blockBudget',slots+' slots available · '+(gb-22)+' GB for experts');
    $('layerTiles').replaceChildren();
    row.allocation.forEach((count,i)=>{
      const tile=element('div','layerTile');
      tile.append(element('span','','Layer '+(i+1)),element('b','',count+' / 8'));
      $('layerTiles').append(tile);
    });
    text('plannedLoads',row.holdout);
    text('baselineLoads',row.balanced_holdout);
    const change=100*(row.holdout/row.balanced_holdout-1);
    text('loadDelta',(change>0?'+':'')+change.toFixed(1)+'%');
    const free=gb-22-row.allocation.reduce((a,b)=>a+b)*2.25;
    text('planSummary','The plan leaves '+free+' GB unassigned. The balanced slot counts for layers 1–8 are '+row.balanced.join(', ')+'.');
  }
  $('systemRam').oninput=planMemory;
  planMemory();
  DS_DECISION.resident_experts.forEach((id,i)=>{
    const keep=DS_DECISION.classical_bits[i]===1;
    const card=element('div',keep?'keep':'evict');
    card.append(element('span','','Expert '+id),element('b','',(100*DS_DECISION.qubo.gains[i]).toFixed(1)+'%'),
                element('small','',keep?'Keep':'Evict'));
    $('retained').append(card);
  });
  $('downloadMath').onclick=()=>saveJSON('data-seeker-placement.json',DS_DECISION);
  // All profiles and calculations are local. Data fields are rendered as text.
  const catalog=globalThis.DS_SYSTEMS, hw=globalThis.SeekerHardware;
  const display=(v,unit)=>v==null?'Unverified':fmt(v)+' '+unit;
  const currentSystem=()=>catalog.find(p=>p.id===$('hwPick').value);
  const detail=(label,value)=>{
    const node=element('div','');
    node.append(element('span','',label),element('b','',value));
    return node;
  };
  function amount(id,optional=false){
    const el=$(id);
    if(el.validity.badInput)throw Error('Complete the numeric entries.');
    if(optional && el.value==='')return null;
    if(!el.value || !el.validity.valid)throw Error('Check the range of each entry.');
    return el.valueAsNumber;
  }
  function electricity(){
    const system=currentSystem();
    const box=$('hwPath');
    box.replaceChildren();
    text('hwError','');
    try{
      const a=hw.estimate(system,{watts:amount('hwW'),volts:amount('hwV'),
        pf:amount('hwPF'),hours:amount('hwHours'),eta:amount('hwEta')/100});
      const marking=amount('hwMark',true);
      const alerts=[];
      if(marking!==null) alerts.push(a.amps>=marking?
        'Estimate meets or exceeds the entered cord rating. Do not rely on this setup.':
        'Below the entered marking for this example only. No safety clearance is implied.');
      if(a.beyond) alerts.push('Assumed output exceeds a listed limit. Check the supply label and load.');
      box.append(detail('AC line',display(a.amps,'A RMS')),detail('Conversion loss',display(a.loss,'W')),
        detail(a.output==null?'DC lead':'At '+system.dcV+' V DC',a.output==null?'Unavailable':display(a.output,'A')),
        detail('Apparent power',display(a.va,'VA')),detail('DC scenario',display(a.dc,'W')),
        detail('Wall energy',display(a.kwh,'kWh')));
      text('hwError',alerts.join(' '));
    }catch(err){text('hwError',err.message);}
  }

  function moveData(){
    const system=currentSystem();
    $('hwApply').disabled=true;
    try{
      const link=amount('hwLink',true);
      if(link===null && system.lan!==null)throw Error('Enter the link rate or reselect the system.');
      const a=hw.transfer(system,{gb:amount('hwGB'),link,payload:amount('hwEff')/100,disk:amount('hwDisk',true)});
      text('hwMem',a.memorySeconds==null?'Unknown':display(a.memorySeconds*1000,'ms'));
      text('hwRate',a.rate==null?'Unknown':display(a.rate,'GB/s'));
      text('hwSeconds',a.seconds==null?'Unknown':display(a.seconds,'s'));
      const eff=amount('hwEff');
      if(a.rate==null){
        text('hwTransferNote','No confirmed onboard link. Enter the actual connection speed to estimate a transfer.');
        return;
      }
      const effective=Math.min(link,a.rate*800/eff);
      let note=link===system.lan?'Using the documented Ethernet ceiling. ':'Using your link assumption. ';
      if(effective+1e-9<link)note+='Storage limits this path. The lab will use an equivalent link rate. ';
      text('hwTransferNote',note+'These are ideal byte-transfer times, excluding contention, protocol stalls and model compute.');
      $('hwApply').disabled=false;
      return {link:effective,eff};
    }catch(err){
      for(const id of ['hwMem','hwRate','hwSeconds'])text(id,'—');
      text('hwTransferNote',err.message);
    }
  }

  function showSystem(){
    const p=currentSystem();
    $('hwLink').value=p.lan??'';
    $('hwMark').value='';
    text('hwSupply',p.supply);text('hwCord',p.cord);text('hwName',p.name);text('hwNote',p.notes);
    $('hwOverview').replaceChildren(detail('Unified memory',p.ram+' GB'),
      detail('Peak bandwidth',display(p.bw,'GB/s')),detail('Ethernet',display(p.lan,'Gbit/s')),
      detail('Supply rating',p.watts===null?'See notes':display(p.watts,'W')));
    const labels={cpu:'Processor',gpu:'Accelerators',memory:'Memory bus',storage:'Storage',
      io:'Physical I/O',network:'Connectivity',chassis:'Enclosure',thermal:'Thermal limits'};
    const list=$('hwDetails');
    list.replaceChildren();
    for(const [key,label] of Object.entries(labels))
      list.append(element('dt','',label),element('dd','',p[key]));
    $('hwLinks').replaceChildren(...p.sources.map(s=>{
      const a=element('a','',s.label+' ↗');a.href=s.url;a.target='_blank';a.rel='noopener noreferrer';
      return a;
    }));
    electricity();moveData();
  }
  function families(){
    const key=$('hwFamily').value;
    const results=catalog.filter(p=>key==='all'||p.platform===key);
    $('hwPick').replaceChildren(...results.map(p=>new Option(p.name,p.id)));
    text('hwCount',results.length+' of '+catalog.length+' configuration profiles · 28 Dec 2026 · variants and regional SKUs included');
    showSystem();
  }
  $('hwFamily').onchange=families;$('hwPick').onchange=showSystem;
  $('hwSave').onclick=()=>saveJSON(currentSystem().id+'.json',currentSystem());
  for(const id of ['hwW','hwV','hwPF','hwEta','hwHours','hwMark']) $(id).oninput=electricity;
  for(const id of ['hwGB','hwLink','hwEff','hwDisk']) $(id).oninput=moveData;
  $('hwApply').onclick=()=>{
    const p=currentSystem(),a=moveData();
    if(!a)return;
    $('ram').value=p.ram;$('link').value=Number(a.link.toPrecision(12));$('eff').value=a.eff;
    text('hwOrigin','Starting profile · '+p.name+' · '+p.ram+' GB. Values below remain editable. The shortfall is recalculated from the current model.');
    model();location.hash='lab';
  };
  $('hwCsv').oninput=()=>text('hwLog','');
  $('hwCalc').onclick=()=>{
    try {
      const r=hw.integrate($('hwCsv').value);
      text('hwLog',r.samples+' samples over '+fmt(r.seconds)+' s · '+fmt(r.average)+' W average · '+
        fmt(r.peak)+' W peak · '+fmt(r.maxA)+' A peak sample · '+fmt(r.kwh*1000)+' Wh');
    } catch(err){text('hwLog',err.message);}
  };
  $('hwExample').onclick=()=>{
    $('hwCsv').value='seconds,volts,amps,pf\n0,120,1,0.95\n60,120,1.2,0.96\n120,120,1,0.95';
    text('hwLog','Synthetic example loaded. Choose Integrate samples to see the result.');
  };
  families();
  const views={hardware:['hardwareView','navHardware'],library:['library','navLibrary'],lab:['lab','navLab'],cache:['cacheLab','navCache']};
  function switchPage(){
    const key=location.hash.slice(1);
    const current=Object.hasOwn(views,key)?key:'library';
    for(const [view,[page,button]] of Object.entries(views)){
      $(page).hidden=view!==current;
      $(button).setAttribute('aria-pressed',String(view===current));
    }
    if(current!=='lab')pause();
    window.scrollTo(0,0);
  }
  for(const [key,[,button]] of Object.entries(views)) $(button).onclick=()=>{location.hash=key;};
  window.addEventListener('hashchange',switchPage);
  model();trace();compare();switchPage();

  if(desktop) {
    $('localInput').hidden=false;$('webInput').hidden=true;
    text('mode','Local desktop');text('sizeLabel','Index size');
    text('privacy','Budget caps the persistent SQLite file. Leave room for the temporary rollback journal. This is an unencrypted local copy. Rebuilding replaces the indexed selection for this folder.');
    text('intro','Index the selected folder, find evidence by line number and give your local model a source it can cite.');
    freeze(true);
    api('info').then(({name,stats})=>{
      text('folder',name);counts(stats);
      if(stats) {
        $('all').checked=!stats.topic;
        text('cap',size(stats.budget_bytes));
        text('parseMsg','Stored topic · '+(stats.topic||'all documents'));
        const mb=stats.budget_bytes/1e6;
        $('brief').value='Use '+mb+' MB to study '+(stats.topic||'all documents');
        announce('note','Loaded the last committed library for this folder.');
        search();
      } else {parse();announce('note','Review the brief, then build your local library.');}
    }).catch(err=>announce('note',err.message,true)).finally(()=>freeze(false));
  } else {
    text('privacy','No upload or model calls. The preview counts selected matching text bytes, not browser memory. Desktop limits the saved index file. Your browser may keep downloads, clipboard contents or form history.');
    build();
  }
})();
