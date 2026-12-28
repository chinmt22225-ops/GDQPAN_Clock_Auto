(() => {
  'use strict';
  const storageKey = 'gdqpan_k471_temporary_schedules';
  const sounds = ['Báo thức', 'Tập hợp', 'Điểm danh', 'Ăn', 'Ngủ'];
  const format = new Intl.DateTimeFormat('vi-VN', {
    hour: '2-digit', minute: '2-digit', day: '2-digit', month: '2-digit',
  });
  let expiryTimer;

  function read(now = Date.now()) {
    let stored;
    try { stored = JSON.parse(localStorage.getItem(storageKey)); } catch {}
    if (!Array.isArray(stored)) return [];
    const active = stored.filter(Boolean).map(entry => window.GdqDailySchedules
      ? window.GdqDailySchedules.normalize(entry, now) : entry).filter(entry => entry.expiresAt > now);
    if (JSON.stringify(active) !== JSON.stringify(stored)) localStorage.setItem(storageKey, JSON.stringify(active));
    return active;
  }

  function getSchedules(now = Date.now()) {
    const owner = window.GdqAccount?.temporaryScheduleOwner;
    if (!owner) return [];
    return read(now).filter(entry => entry.owner === owner).map(({ owner, ...schedule }) => schedule);
  }

  window.GdqTemporarySchedules = { getSchedules, mount };

  // Existing temporary entries remain visible and cancellable after unifying creation.
  function mount() {
    const toolbar=document.querySelector('.mobile-schedule-toolbar');
    if(!toolbar||document.getElementById('k471-temp-section'))return;
    toolbar.insertAdjacentHTML('afterend','<section id="k471-temp-section" hidden aria-label="Giờ tạm đã lưu"><h3>Giờ tạm đã lưu</h3><div id="k471-temp-list"></div></section>');
    function render(){
      clearTimeout(expiryTimer);
      const entries=getSchedules(),list=document.getElementById('k471-temp-list');
      document.getElementById('k471-temp-section').hidden=!entries.length;list.replaceChildren();
      for(const entry of entries){
        const row=document.createElement('div');row.className='k471-temp-row';
        const label=document.createElement('span');label.textContent=format.format(entry.triggerAt)+' · '+entry.action+' · Tự xóa lúc '+format.format(entry.expiresAt);
        const remove=document.createElement('button');remove.type='button';remove.className='btn';remove.textContent='Hủy';remove.setAttribute('aria-label','Hủy giờ tạm '+format.format(entry.triggerAt));
        remove.onclick=async()=>{if(window.GdqAccount?.blocked)return;localStorage.setItem(storageKey,JSON.stringify(read().filter(s=>s.id!==entry.id)));await StorageManager.deleteScheduleAudio(entry.id);render();await window.GdqMobile.syncAlarms();};
        row.append(label,remove);list.append(row);
      }
      const expiresAt=Math.min(...entries.map(e=>e.expiresAt));
      if(Number.isFinite(expiresAt))expiryTimer=setTimeout(render,Math.max(1,expiresAt-Date.now()+20));
    }
    document.addEventListener('gdqpan-runtime',render);
    document.addEventListener('visibilitychange',()=>{if(!document.hidden)render();});
    render();
    window.GdqTemporarySchedules.render=render;
  }
})();
