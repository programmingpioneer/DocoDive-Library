/* Studio navigation and existing guarded workflow forms. */
(() => {
  'use strict';
  const toggles=[...document.querySelectorAll('[data-studio-menu-toggle],#studio-menu')];
  const sidebar=document.getElementById('studio-sidebar'),shell=document.querySelector('.studio-shell'),scrim=document.querySelector('.studio-menu-scrim'),mobile=matchMedia('(max-width:767px)');
  const close=sidebar?.querySelector('[data-studio-drawer-close]');
  let opener;
  const open=()=>document.body.classList.contains('studio-menu-open');
  function setNavigation(expanded,restore=false){
    const active=expanded&&mobile.matches;document.body.classList.toggle('studio-menu-open',active);
    toggles.forEach(toggle=>toggle.setAttribute('aria-expanded',String(active)));
    if(sidebar){sidebar.inert=mobile.matches&&!active;if(active){sidebar.setAttribute('role','dialog');sidebar.setAttribute('aria-modal','true');}else{sidebar.removeAttribute('role');sidebar.removeAttribute('aria-modal');}}
    if(shell)shell.inert=active;
    if(active)(close || sidebar?.querySelector('a'))?.focus({preventScroll:true});else if(restore)opener?.focus({preventScroll:true});
  }
  toggles.forEach(toggle=>toggle.addEventListener('click',()=>{opener=toggle;setNavigation(!open());}));
  [close,scrim].forEach(button=>button?.addEventListener('click',()=>setNavigation(false,true)));
  mobile.addEventListener('change',()=>setNavigation(false));setNavigation(false);
  sidebar?.addEventListener('click',event=>{
    const link=event.target.closest('a[href]');
    if(!open()||!link||link.pathname!==location.pathname||link.search!==location.search||!link.hash)return;
    setNavigation(false);
    document.getElementById(link.hash.slice(1))?.focus({preventScroll:true});
  });
  const menus=[...document.querySelectorAll('.studio-account details')];
  menus.forEach(menu=>menu.addEventListener('toggle',()=>{if(menu.open)menus.filter(other=>other!==menu).forEach(other=>{other.open=false;});}));
  document.addEventListener('click',event=>menus.forEach(menu=>{if(menu.open&&!menu.contains(event.target))menu.open=false;}));
  document.addEventListener('keydown',event=>{
    if(event.key==='Escape'){
      if(open()){event.preventDefault();setNavigation(false,true);}
      else menus.forEach(menu=>{if(menu.open){menu.open=false;menu.querySelector('summary')?.focus();}});
    }
    if(event.key!=='Tab'||!open()||!sidebar)return;
    const targets=[...sidebar.querySelectorAll('a[href],button:not([disabled]),[tabindex="0"]')].filter(el=>el.getClientRects().length);
    const first=targets[0],last=targets[targets.length-1];
    if(event.shiftKey&&document.activeElement===first){event.preventDefault();last?.focus();}else if(!event.shiftKey&&document.activeElement===last){event.preventDefault();first?.focus();}
  });
  document.querySelectorAll('[data-icon]').forEach(el=>{
    const name=/^[a-z-]+$/.test(el.dataset.icon)?el.dataset.icon:'info',svg=document.createElementNS('http://www.w3.org/2000/svg','svg'),use=document.createElementNS('http://www.w3.org/2000/svg','use');
    svg.setAttribute('class','studio-icon');svg.setAttribute('viewBox','0 0 24 24');svg.setAttribute('aria-hidden','true');use.setAttribute('href','#studio-icon-'+name);svg.append(use);el.replaceChildren(svg);
  });
  document.querySelectorAll('table').forEach(table=>{const headings=[...table.querySelectorAll('thead th')].map(el=>el.textContent.trim());table.querySelectorAll('tbody tr').forEach(row=>[...row.cells].forEach((cell,i)=>{cell.dataset.label=headings[i]||'';}));});
  document.addEventListener('submit',async event=>{
    const form=event.target;
    if(!form.matches('[data-confirm],.studio-json')||form.dataset.confirmed==='true')return;
    event.preventDefault();if(form.dataset.submitting==='true')return;form.dataset.submitting='true';
    const feedback=typeof toast!=='undefined'?toast:null;
    if(form.dataset.confirm){const accepted=feedback?await feedback.confirm(form.dataset.confirm,{title:'Confirm action',confirmText:'Confirm',type:'danger'}):window.confirm(form.dataset.confirm);if(!accepted){delete form.dataset.submitting;return;}}
    if(!form.matches('.studio-json')){form.dataset.confirmed='true';delete form.dataset.submitting;form.requestSubmit(event.submitter);return;}
    const button=event.submitter;
    const formError=form.querySelector('[data-studio-form-error]');
    if(formError)formError.hidden=true;
    const stop=window.DocoDiveBusy?.start(button);
    form.setAttribute('aria-busy','true');
    try{
      if(!navigator.onLine)throw Error('You are offline. Reconnect and retry.');
      const fields=new FormData(form,button),options=form.dataset.json==='true'?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(Object.fromEntries(fields))}:{method:'POST',body:fields};
      const response=await fetch(form.action,options);
      if (response.redirected || response.status === 401) throw Error('Your workspace session expired. Sign in and retry.');
      const data = await response.json().catch(() => ({}));
      if (!response.ok || data.success !== true || data.error) {
        const fallback = response.status === 403 ? 'Permission or confirmation expired. Reload the page and retry.'
          : response.status === 404 ? 'This record is no longer available.' : 'Unable to save. Please retry.';
        throw Error(data.error || fallback);
      }
      feedback?.success(data.message || 'Saved.');
      location.reload();
    }catch(error){
      const message=error.message||'Unable to save. Please retry.';
      if(formError){formError.textContent=message;formError.hidden=false;formError.focus();}
      else if(feedback)feedback.error(message);
      else window.alert(message);
    }
    finally{delete form.dataset.submitting;form.removeAttribute('aria-busy');stop?.();}
  });
  window.addEventListener('pageshow',()=>{setNavigation(false);document.querySelectorAll('[data-confirmed],[data-submitting]').forEach(form=>{delete form.dataset.confirmed;delete form.dataset.submitting;});});
})();
