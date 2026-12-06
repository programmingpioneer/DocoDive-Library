/* One graph per page. Pure SVG, exact data table, no chart-library request. */
(() => {
  'use strict';
  function series(item) {
    if (!item || typeof item.key!=='string' || typeof item.label!=='string' || !Array.isArray(item.labels) || !Array.isArray(item.values) || item.labels.length!==item.values.length || item.labels.length>90 || item.labels.some(label=>typeof label!=='string') || item.values.some(value=>typeof value!=='number'||!Number.isFinite(value))) throw Error('Invalid recorded chart data.');
    return {key:item.key,label:item.label,labels:item.labels.slice(),values:item.values.slice()};
  }
  function geometry(values,width,height) {
    const left=48,right=Math.max(80,width-12),top=16,bottom=height-40;
    const low=Math.min(0,...values),high=Math.max(0,...values),range=high-low||1;
    const y=value=>bottom-((value-low)/range)*(bottom-top);
    const baseline=y(0),step=(right-left)/Math.max(1,values.length);
    return {left,right,top,bottom,baseline,low,high:high===low?1:high,bars:values.map((value,index)=>({x:left+index*step+step*.15,y:Math.min(y(value),baseline),width:Math.max(.5,step*.7),height:Math.max(2,Math.abs(y(value)-baseline))}))};
  }
  function comparison(views) {
    const selected=['signups','uploads'].map(key=>views.find(view=>view.key===key));
    if(selected.some(view=>!view || view.labels.some(date=>!/^\d{4}-\d{2}-\d{2}$/.test(date))))return null;
    const labels=[...new Set(selected.flatMap(view=>view.labels))].sort();
    if(labels.length>90)return null;
    const lines=selected.map(view=>{
      const recorded=new Map(view.labels.map((label,i)=>[label,view.values[i]]));
      return {label:view.label,values:labels.map(label=>recorded.get(label)??null)};
    });
    return {key:'comparison',label:'Registrations + uploads',labels,lines,
      values:labels.map((_,i)=>Math.max(...lines.map(line=>line.values[i]??0)))};
  }
  if (typeof module==='object' && module.exports) module.exports={series,geometry,comparison};
  if (typeof document==='undefined') return;
  const ns='http://www.w3.org/2000/svg';
  const node=(name,attrs={},text)=>{const n=document.createElementNS(ns,name);Object.entries(attrs).forEach(([k,v])=>n.setAttribute(k,String(v)));if(text!==undefined)n.textContent=text;return n;};
  document.querySelectorAll('[data-studio-chart]').forEach(section=>{
    const metric=section.querySelector('[data-chart-metric]'),period=section.querySelector('[data-chart-period]'),svg=section.querySelector('svg.studio-chart-svg'),plot=section.querySelector('.studio-chart-plot'),skeleton=section.querySelector('.studio-chart-skeleton'),message=section.querySelector('.studio-chart-message'),retry=section.querySelector('[data-chart-retry]'),rows=section.querySelector('[data-chart-rows]'),status=section.querySelector('[data-chart-status]'),tip=section.querySelector('.studio-chart-tooltip');
    const headings=section.querySelector('[data-chart-headings]'),legend=section.querySelector('[data-chart-legend]');
    let views=[],controller,visit=0,focused=0;
    const say=(text,failed=false)=>{svg.setAttribute('hidden','');skeleton.hidden=true;message.hidden=false;message.querySelector('[data-chart-message]').textContent=text;retry.hidden=!failed;plot.setAttribute('aria-busy','false');tip.hidden=true;if(legend)legend.hidden=true;section.dataset.chartState=failed?'error':'empty';};
    function draw() {
      const view=views.find(v=>v.key===metric.value);svg.replaceChildren();rows.replaceChildren();tip.hidden=true;
      if(!view)return;
      svg.setAttribute('aria-label',view.label+' for the selected '+period.value+'-day period. Arrow keys move between recorded values.');
      if(!view.values.length){say('No retained records for this view and period. Try another view or a longer period.');status.textContent='No recorded data.';return;}
      message.hidden=true;skeleton.hidden=true;svg.removeAttribute('hidden');plot.setAttribute('aria-busy','false');section.dataset.chartState='ready';
      const lines=view.lines||[view];
      if(legend){
        headings.replaceChildren();
        ['UTC date',...lines.map(line=>line.label)].forEach(label=>{
          const heading=document.createElement('th');heading.scope='col';heading.textContent=label;headings.append(heading);
        });
        legend.replaceChildren();
        lines.forEach((line,index)=>{
          const item=document.createElement('li');item.dataset.series=index;item.textContent=line.label;legend.append(item);
        });
        legend.hidden=false;
      }
      view.labels.forEach((label,i)=>{
        const tr=document.createElement('tr'),th=document.createElement('th');th.scope='row';th.textContent=label;tr.append(th);
        lines.forEach(line=>{
          const td=document.createElement('td');td.textContent=line.values[i]===null?'No retained record':line.values[i].toLocaleString();tr.append(td);
        });
        rows.append(tr);
      });
      const width=Math.max(220,plot.clientWidth),height=plot.clientHeight||240,g=geometry(view.values,width,height);svg.setAttribute('viewBox',`0 0 ${width} ${height}`);
      for(const v of [...new Set([g.low,(g.low+g.high)/2,g.high])]){
        const y=g.bottom-(v-g.low)/(g.high-g.low||1)*(g.bottom-g.top);
        svg.append(node('line',{x1:g.left,x2:g.right,y1:y,y2:y,class:'studio-chart-axis'}));
        svg.append(node('text',{x:g.left-8,y:y+5,'text-anchor':'end',class:'studio-chart-axis-label'},Intl.NumberFormat(undefined,{notation:'compact',maximumFractionDigits:1}).format(v)));
      }
      const lineChart=section.dataset.chartStyle==='line';
      const xAt=i=>g.bars[i].x+g.bars[i].width/2;
      const yAt=value=>g.bottom-(value-g.low)/(g.high-g.low)*(g.bottom-g.top);
      if(lineChart)lines.forEach((line,curve)=>{
        let coordinates=[];
        function drawSegment(){
          if(coordinates.length>1){
            const path=coordinates.map(([x,y],i)=>`${i?'L':'M'}${x} ${y}`).join(' ');
            svg.append(node('path',{d:`${path} V${g.baseline} H${coordinates[0][0]} Z`,class:'workspace-chart-area','data-series':curve,'aria-hidden':'true'}));
            svg.append(node('path',{d:path,class:'workspace-chart-line','data-series':curve,'aria-hidden':'true'}));
          }
          coordinates=[];
        }
        line.values.forEach((value,i)=>{if(value===null)drawSegment();else coordinates.push([xAt(i),yAt(value)]);});
        drawSegment();
      });
      const readings=view.labels.flatMap((date,i)=>lines.map((line,curve)=>({date,i,curve,label:line.label,value:line.values[i]})).filter(row=>row.value!==null));
      const points=[];focused=Math.min(focused,readings.length-1);
      readings.forEach(({date,i,curve,label:seriesLabel,value},index)=>{
        const bar=g.bars[i],label=date+': '+(view.lines?seriesLabel+' · ':'')+value.toLocaleString();
        const point=node('g',{class:'studio-chart-point','data-series':curve,tabindex:index===focused?'0':'-1',role:'img','aria-label':label});
        point.append(node('title',{},label));
        if(lineChart){
          const [cx,cy]=[xAt(i),yAt(value)];
          point.append(node('circle',{cx,cy,r:10,class:'workspace-chart-target'}),node('circle',{cx,cy,r:view.values.length>25?2:4,class:'workspace-chart-dot'}));
        }else point.append(node('rect',{...bar,class:'studio-chart-bar'}));
        const reveal=()=>{tip.textContent=label;tip.hidden=false;};
        point.addEventListener('mouseenter',reveal);point.addEventListener('mouseleave',()=>{tip.hidden=true;});
        point.addEventListener('focus',()=>{focused=index;points.forEach((p,n)=>p.setAttribute('tabindex',n===index?'0':'-1'));reveal();});
        point.addEventListener('blur',()=>{tip.hidden=true;});
        point.addEventListener('keydown',event=>{let next;if(event.key==='ArrowRight')next=Math.min(points.length-1,index+1);else if(event.key==='ArrowLeft')next=Math.max(0,index-1);else if(event.key==='Home')next=0;else if(event.key==='End')next=points.length-1;else return;event.preventDefault();points[next]?.focus({preventScroll:true});});
        points.push(point);svg.append(point);
      });
      const stride=Math.max(1,Math.ceil(view.labels.length/Math.max(2,Math.floor(width/120))));
      view.labels.forEach((label,i)=>{if(i%stride && i!==view.labels.length-1)return;const x=g.bars[i].x+g.bars[i].width/2;if(i===view.labels.length-1&&i%stride&&i%stride<stride*.7)return;const short=/^\d{4}-\d\d-\d\d$/.test(label)?label.slice(5):label.slice(0,12)+(label.length>12?'…':'');svg.append(node('text',{x,y:height-12,'text-anchor':'middle',class:'studio-chart-axis-label'},short));});
      status.textContent=readings.length+' recorded '+(readings.length===1?'value':'values')+'. Use arrow keys on the graph or open exact data.';
    }
    async function load() {
      controller?.abort();controller=new AbortController();const token=++visit,previous=metric.value;
      const requestController = controller;
      plot.setAttribute('aria-busy','true');section.dataset.chartState='loading';svg.setAttribute('hidden','');message.hidden=true;skeleton.hidden=false;tip.hidden=true;metric.disabled=true;status.textContent='Loading recorded insights…';rows.replaceChildren();
      const requestTimeout = setTimeout(() => requestController.abort(), 12000);
      const params=new URLSearchParams({page:section.dataset.studioChart,days:period.value});if(section.dataset.userId)params.set('user_id',section.dataset.userId);
      try {
        const response=await fetch('/admin-studio/api/page-chart?'+params,{signal:controller.signal,credentials:'same-origin',headers:{Accept:'application/json'}});
        if(token!==visit)return;
        if(response.redirected || response.status===401)throw Error('Your Studio session has expired. Sign in again to load insights.');
        if(!response.ok)throw Error(response.status===403?'You do not have access to these insights.':'Insights are temporarily unavailable. Please retry.');
        const data=await response.json();if(token!==visit)return;
        if(!data || !Array.isArray(data.metrics) || !data.metrics.length || typeof data.note!=='string')throw Error('Insights could not be read. Please retry.');
        views=data.metrics.map(series);
        const overview=legend&&comparison(views);
        if(overview)views.unshift(overview);
        metric.replaceChildren();views.forEach(view=>{const option=document.createElement('option');option.value=view.key;option.textContent=view.label;metric.append(option);});
        if(views.some(view=>view.key===previous))metric.value=previous;
        metric.disabled=false;section.querySelector('.studio-chart-description').textContent=typeof data.description==='string'?data.description:'';section.querySelector('[data-chart-note]').textContent=data.note;focused=0;draw();
      } catch(error) {if(token!==visit)return;views=[];say(error instanceof Error && error.name!=='AbortError' ? error.message : 'Insights took too long. Please retry.',true);status.textContent='Insights unavailable.';} finally { clearTimeout(requestTimeout); }
    }
    metric.addEventListener('change',()=>{focused=0;draw();});period.addEventListener('change',load);retry.addEventListener('click',load);
    if(typeof ResizeObserver!=='undefined')new ResizeObserver(()=>{if(section.dataset.chartState==='ready')draw();}).observe(plot);
    const disclosure = section.closest('.workspace-insights');
    if (disclosure && !disclosure.open) {
      disclosure.addEventListener('toggle', function startChart() {
        if (!disclosure.open) return;
        disclosure.removeEventListener('toggle', startChart);
        load();
      });
    } else load();
  });
})();
