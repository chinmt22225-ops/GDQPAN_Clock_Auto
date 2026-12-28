/* Inline vector icons: independent of CSS mask and emoji font support. */
(() => {
  'use strict';
  const icons = {"home": "<svg fill='currentColor' aria-hidden='true' focusable='false' class='gdq-svg-icon' xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'><path d='M2 11 12 2l10 9-2 2-2-2v11h-5v-7h-3v7H5V11l-1 2z'/></svg>", "daily": "<svg fill='currentColor' aria-hidden='true' focusable='false' class='gdq-svg-icon' xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'><path d='M3 8h5l10-5v18L8 16H3zM5 17h4l2 6H7zM20 7c4 2 4 8 0 10V7z'/></svg>", "audio": "<svg fill='currentColor' aria-hidden='true' focusable='false' class='gdq-svg-icon' xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'><path d='M9 3v13a4 4 0 1 0 2 3V7l9 2v9a4 4 0 1 0 2 3V5z'/></svg>", "custom": "<svg fill='currentColor' aria-hidden='true' focusable='false' class='gdq-svg-icon' xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'><path fill='none' stroke='currentColor' stroke-width='3' stroke-linecap='round' stroke-linejoin='round' d='m5 19 14-14M9 5h10v10'/></svg>", "studio": "<svg fill='currentColor' aria-hidden='true' focusable='false' class='gdq-svg-icon' xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'><rect x='8' y='1' width='8' height='14' rx='4'/><path fill='none' stroke='currentColor' stroke-width='2' stroke-linecap='round' d='M5 10v2a7 7 0 0 0 14 0v-2M12 19v4M8 23h8'/></svg>", "schedule": "<svg fill='currentColor' aria-hidden='true' focusable='false' class='gdq-svg-icon' xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'><path fill='none' stroke='currentColor' stroke-width='2' stroke-linecap='round' d='M5 5h14a2 2 0 0 1 2 2v13a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2ZM7 2v6M17 2v6M3 11h18M7 15h2m3 0h2m3 0h1M7 18h2m3 0h2'/></svg>", "more": "<svg fill='currentColor' aria-hidden='true' focusable='false' class='gdq-svg-icon' xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'><path fill='none' stroke='currentColor' stroke-width='3' stroke-linecap='round' d='M4 5h16M4 12h16M4 19h16'/></svg>"};
  const icon = name => {
    const template=document.createElement('template');
    template.innerHTML=icons[name]||icons.home;
    return template.content.firstElementChild;
  };
  function init(){
    if(!window.GdqMobile?.libraryReady){setTimeout(init,30);return;}
    const style=document.createElement('style');
    style.textContent=`.gdq-svg-icon{width:26px;height:27px;flex:none;display:block;pointer-events:none}
      .mobile-nav button span{background:transparent!important;mask:none!important;-webkit-mask:none!important;display:inline-flex;align-items:center;justify-content:center}
      .mobile-page-heading::before,.mobile-quick button span::before,.mobile-next>small::before{content:none!important;display:none!important}
      .mobile-page-heading>.gdq-svg-icon{color:#087748;width:27px;height:29px}
      .mobile-quick button span>.gdq-svg-icon{width:24px;height:24px}
      .mobile-next>small>.gdq-svg-icon{color:#12835b}`;
    document.head.append(style);
    for(const button of document.querySelectorAll('.mobile-nav button')){
      const span=button.querySelector('span');span.replaceChildren(icon(button.dataset.page));span.setAttribute('aria-hidden','true');
    }
    for(const button of document.querySelectorAll('.mobile-quick [data-destination]')){
      const span=button.querySelector('span');if(span){span.replaceChildren(icon(button.dataset.destination));span.setAttribute('aria-hidden','true');}
    }
    const next=document.querySelector('.mobile-next>small');if(next)next.prepend(icon('daily'));
    const heading=document.getElementById('mobile-heading');
    const refresh=()=>{if(!heading.querySelector('.gdq-svg-icon'))heading.prepend(icon(window.GdqMobile.getPage()));};
    new MutationObserver(refresh).observe(heading,{childList:true});refresh();
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();
