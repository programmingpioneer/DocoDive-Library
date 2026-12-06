/* Local appearance and honest loading states. No network requests or account writes. */
(() => {
  'use strict';
  function init(){
    const root=document.documentElement;
    let choice=['light','dark'].includes(root.dataset.themeChoice)?root.dataset.themeChoice:'light';
    const controls=Array.from(document.querySelectorAll('[data-theme-toggle]'));
    const feedback=document.createElement('span');feedback.className='experience-sr-only';feedback.setAttribute('role','status');feedback.setAttribute('aria-live','polite');document.body.append(feedback);
    function apply(theme,persist=false){
      root.dataset.bsTheme=theme;root.style.colorScheme=theme;
      controls.forEach(button=>{const label='Switch to '+(theme==='dark'?'light':'dark')+' mode';button.setAttribute('aria-label',label);button.setAttribute('title',label);button.setAttribute('aria-pressed',String(theme==='dark'));});
      if(persist){choice=theme;root.dataset.themeChoice=theme;try{window.localStorage.setItem('docodive_theme',theme);feedback.textContent=(theme==='dark'?'Dark':'Light')+' mode is on.';}catch(error){feedback.textContent=(theme==='dark'?'Dark':'Light')+' mode is on for this page. Your browser could not save this preference.';}}
      document.dispatchEvent(new CustomEvent('docodive:themechange',{detail:{theme}}));
    }
    apply(choice);
    controls.forEach(button=>button.addEventListener('click',()=>apply(root.dataset.bsTheme==='dark'?'light':'dark',true)));
    window.addEventListener('storage',event=>{if(event.key!=='docodive_theme')return;choice=['light','dark'].includes(event.newValue)?event.newValue:'light';root.dataset.themeChoice=choice;apply(choice);});

    const loader=document.getElementById('page-loader');
    function hidePage(){
      if(loader){loader.hidden=true;loader.classList.add('hidden');loader.classList.remove('is-active','is-leaving');}
      root.dataset.siteReady='true';
    }
    // The server-rendered page is ready once deferred initialization runs.
    hidePage();
    window.addEventListener('pageshow',event=>{
      if(!event?.persisted)return;
      hidePage();
      try{
        const saved=window.localStorage.getItem('docodive_theme');
        choice=['light','dark'].includes(saved)?saved:'light';root.dataset.themeChoice=choice;
        apply(choice);
      }catch(error){/* Keep this page's current choice when storage is unavailable. */}
    });

    // Only cover art gets an image placeholder; photos, logos and PDF pages stay intact.
    document.querySelectorAll('.shelf-card img,.book-card img,.pdf-card img,.book-cover img').forEach(image=>{
      if(image.complete)return;
      const parent=image.parentElement;if(!parent)return;
      parent.classList.add('experience-image-loading');
      const done=()=>parent.classList.remove('experience-image-loading');
      image.addEventListener('load',done,{once:true});image.addEventListener('error',done,{once:true});
    });
  }
  window.DocoDiveLoading={
    fill(container,options={}){
      if(!container)return ()=>{};
      const shell=document.createElement('div');shell.className='skeleton-fragment';shell.setAttribute('aria-hidden','true');
      if (options.layout === 'book-preview') {
        shell.className = 'shared-preview-layout shared-preview-skeleton';
        shell.innerHTML = `
          <div class="shared-preview-cover skeleton-block"></div>
          <div class="shared-preview-content">
            <span class="skeleton-block skeleton-title"></span>
            <span class="skeleton-block skeleton-line skeleton-line-short"></span>
            <div class="shared-preview-meta">${'<span class="skeleton-block"></span>'.repeat(2)}</div>
            <div class="sk-lines">${'<span class="skeleton-block skeleton-line"></span>'.repeat(3)}</div>
            <div class="shared-preview-actions">${'<span class="skeleton-block"></span>'.repeat(4)}</div>
            <div class="shared-preview-reviews"><span class="skeleton-block skeleton-line skeleton-line-short"></span></div>
          </div>`;
        container.replaceChildren(shell);
        container.setAttribute('aria-busy', 'true');
        return () => container.removeAttribute('aria-busy');
      }
      const count=Math.min(6,Math.max(1,Number(options.rows)||3));
      for(let i=0;i<count;i++){
        const row=document.createElement('div');row.className='skeleton-row';
        const visual=document.createElement('span');visual.className='skeleton-block skeleton-row-icon';
        const lines=document.createElement('span');lines.className='skeleton-row-lines';
        for(let j=0;j<2;j++){const line=document.createElement('span');line.className='skeleton-block skeleton-line';lines.append(line);}
        row.append(visual,lines);shell.append(row);
      }
      container.replaceChildren(shell);container.setAttribute('aria-busy','true');
      return ()=>container.removeAttribute('aria-busy');
    }
  };
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init,{once:true});else init();
})();
