// Data Seeker · Jordan Holmes · See LICENSE for terms.
(function(root) {
  'use strict';
  const num=(x,low,high,label)=>{
    if (!Number.isFinite(x) || x<low || x>high) throw Error('Check '+label+'.');
    return x;
  };
  function estimate(system, s) {
    const watts=num(s.watts,0,5000,'real wall watts');
    const volts=num(s.volts,80,260,'RMS voltage');
    const pf=num(s.pf,0.01,1,'true power factor');
    const hours=num(s.hours,0,8760,'duration');
    const eta=num(s.eta,0.01,1,'AC to DC efficiency');
    const va=watts/pf, amps=va/volts, dc=watts*eta;
    // An internal rail is not an external adapter. Do not allocate its whole PSU to one lead.
    const single=system.dcV!==null && system.id!=='minisforum-ms-s1-max';
    const output=single ? dc/system.dcV : null;
    const beyond=(system.watts!==null && dc>system.watts) ||
      (output!==null && system.dcA!==null && output>system.dcA);
    return {amps,va,dc,loss:watts-dc,kwh:watts*hours/1000,
      output:beyond?null:output,beyond};
  }

  function transfer(system,s){
    const gb=num(s.gb,0,1e6,'file size');
    const fraction=num(s.payload,.01,1,'network efficiency');
    const link=s.link==null?system.lan:num(s.link,0.001,10000,'network speed');
    const speed=link==null?null:link*fraction/8;
    const disk=s.disk==null?null:num(s.disk,.001,1e5,'storage throughput');
    const rate=speed==null?null:disk===null?speed:Math.min(disk,speed);
    return {link,rate,seconds:gb===0?0:rate===null?null:gb/rate,
      memorySeconds:gb===0?0:system.bw===null?null:gb/system.bw};
  }

  // Trapezoidal integration between measured samples. No extrapolation to idle time.
  function integrate(csv){
    if(typeof csv!=='string'||csv.length>200000)throw Error('Use up to 200,000 characters.');
    const rows=csv.trim().split(/\r?\n/);
    if(rows[0].trim().toLowerCase() === 'seconds,volts,amps,pf') rows.shift();
    if(rows.length<2 || rows.length>4000)throw Error('Use 2–4,000 readings.');
    let prev=null,first=0,joules=0,peak=0,maxA=0;
    for(const line of rows){
      const parts=line.split(',').map(v=>v.trim());
      if(parts.length!==4 || parts.some(v=>!/^\d+(?:\.\d+)?$/.test(v)))throw Error('Use four decimal numbers per line.');
      const [sec,v,a,pf]=parts.map(Number);
      num(sec,0,1e10,'timestamp');num(v,80,260,'RMS volts');
      num(a,0,100,'RMS amps');num(pf,0,1,'power factor');
      const w=v*a*pf;
      if(prev){
        if(sec<=prev.sec)throw Error('Time must increase on every row.');
        joules+=(w+prev.w)*(sec-prev.sec)/2;
      } else first=sec;
      peak=Math.max(peak,w);maxA=Math.max(maxA,a);
      prev={sec,w};
    }
    return {samples:rows.length,seconds:prev.sec-first,kwh:joules/3600000,
            average:joules/(prev.sec-first),peak,maxA};
  }
  const api={estimate,transfer,integrate};
  if(typeof module!=='undefined') module.exports=api;
  else root.SeekerHardware=api;
})(globalThis);
