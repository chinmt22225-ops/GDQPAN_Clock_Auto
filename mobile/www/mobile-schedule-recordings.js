/* 1.4.18: local recordings & merged audio storage, schedule assignment, and Settings storage manager. */
(() => {
  'use strict';
  const fixedIds = new Set(Array.from({ length: 10 }, (_, i) => 'sch_' + (i + 1)));
  const scheduleKey = 'gdqpan_schedules_k471_v1';
  let dbPromise;

  const cutoff = (now = Date.now()) => {
    const date = new Date(now);
    date.setHours(16, 30, 0, 0);
    if (+date <= now) date.setDate(date.getDate() + 1);
    return +date;
  };

  function normalize(entry, now) {
    if (fixedIds.has(entry.id)) return { ...entry };
    const created = entry.createdAt || (entry.expiresAt ? entry.expiresAt - 86400000 : now);
    const expiresAt = entry.dailyCutoff ? entry.expiresAt : cutoff(created);
    const next = new Date(now);
    const [h, m] = (entry.time || '00:00').split(':').map(Number);
    next.setHours(h, m, 0, 0);
    if (+next <= now) next.setDate(next.getDate() + 1);
    return {
      ...entry,
      createdAt: created,
      expiresAt,
      dailyCutoff: true,
      triggerAt: entry.triggerAt || +next,
      isUserAdded: true,
      days: []
    };
  }

  const db = () => dbPromise ||= new Promise((resolve, reject) => {
    const request = indexedDB.open('GDQPAN_Saved_Recordings', 1);
    request.onupgradeneeded = () => request.result.createObjectStore('recordings', { keyPath: 'id' });
    request.onsuccess = () => resolve(request.result);
    request.onerror = () => reject(request.error);
  });

  async function transaction(mode, action) {
    const database = await db();
    return new Promise((resolve, reject) => {
      const tx = database.transaction('recordings', mode);
      const request = action(tx.objectStore('recordings'));
      tx.oncomplete = () => resolve(request.result);
      tx.onabort = () => reject(tx.error || new Error('Không thể lưu bản thu.'));
      tx.onerror = () => reject(tx.error);
    });
  }

  async function probeDuration(blob) {
    if (!blob?.size) return 0;
    try {
      const Ctx = window.AudioContext || window.webkitAudioContext;
      if (Ctx) {
        const ctx = new Ctx();
        try {
          const decoded = await ctx.decodeAudioData(await blob.arrayBuffer());
          return Number.isFinite(decoded.duration) ? decoded.duration : 0;
        } finally {
          await ctx.close().catch(() => {});
        }
      }
    } catch {}
    return new Promise(resolve => {
      try {
        const url = URL.createObjectURL(blob);
        const audio = new Audio();
        const done = value => {
          URL.revokeObjectURL(url);
          resolve(Number.isFinite(value) ? value : 0);
        };
        const timer = setTimeout(() => done(0), 2000);
        audio.onloadedmetadata = () => { clearTimeout(timer); done(audio.duration); };
        audio.onerror = () => { clearTimeout(timer); done(0); };
        audio.src = url;
      } catch {
        resolve(0);
      }
    });
  }

  function sanitizeFileName(name) {
    return String(name || 'am-thanh').trim().replace(/[\\/:*?"<>|]/g, '_').replace(/\s+/g, '_') || 'am-thanh';
  }

  function formatDuration(sec) {
    const total = Math.max(0, Math.round(Number(sec) || 0));
    const m = Math.floor(total / 60);
    const s = total % 60;
    return String(m).padStart(2, '0') + ':' + String(s).padStart(2, '0');
  }

  function formatBytes(bytes) {
    const size = Number(bytes) || 0;
    if (size < 1024) return size + ' B';
    if (size < 1024 * 1024) return (size / 1024).toFixed(0) + ' KB';
    return (size / (1024 * 1024)).toFixed(2) + ' MB';
  }

  const recordings = {
    list: async () => {
      const entries = await transaction('readonly', store => store.getAll());
      return (entries || [])
        .map(r => ({
          ...r,
          kind: r.kind === 'merged' ? 'merged' : 'recorded',
          size: r.size || r.blob?.size || 0,
          duration: Number(r.duration) || 0
        }))
        .sort((a, b) => (b.createdAt || 0) - (a.createdAt || 0));
    },
    get: id => transaction('readonly', store => store.get(id)),
    async save(blob, name, kind = 'recorded', duration = null) {
      const cleanName = String(name || '').trim().slice(0, 120);
      if (!cleanName || !blob?.size) throw Error('Tên và dữ liệu âm thanh không được để trống.');
      const resolvedDuration = (typeof duration === 'number' && Number.isFinite(duration))
        ? duration
        : await probeDuration(blob);
      const record = {
        id: crypto.randomUUID(),
        name: cleanName,
        kind: kind === 'merged' ? 'merged' : 'recorded',
        blob,
        size: blob.size,
        duration: resolvedDuration,
        createdAt: Date.now()
      };
      await transaction('readwrite', store => store.put(record));
      document.dispatchEvent(new Event('gdq-recordings-changed'));
      return record;
    },
    async rename(id, name) {
      const record = await recordings.get(id);
      const cleanName = String(name || '').trim().slice(0, 120);
      if (!record || !cleanName) throw Error('Vui lòng nhập tên bản ghi hợp lệ.');
      record.name = cleanName;
      await transaction('readwrite', store => store.put(record));
      document.dispatchEvent(new Event('gdq-recordings-changed'));
      return record;
    },
    async remove(id) {
      await transaction('readwrite', store => store.delete(id));
      document.dispatchEvent(new Event('gdq-recordings-changed'));
    }
  };

  async function resolveCleanBaseSound(action, scheduleId = null) {
    const fixedSound = scheduleId ? StorageManager.getFixedScheduleSound(scheduleId) : undefined;
    const targetAction = fixedSound || action;
    if (targetAction && targetAction !== 'Thông báo khác') {
      const custom = await StorageManager.getCustomAudio(targetAction);
      if (custom?.blob?.size) return custom.blob;
      if (AudioEngine.DEFAULT_SOUND_MAP[targetAction]) {
        const response = await fetch(AudioEngine.DEFAULT_SOUND_MAP[targetAction]);
        if (!response.ok) throw Error('Không đọc được âm hiệu mặc định.');
        return await response.blob();
      }
    }
    return null;
  }

  async function compose(action, id, scheduleId = null) {
    const record = await recordings.get(id);
    if (!record) throw Error('Bản âm thanh đã bị xóa. Vui lòng chọn lại.');
    const base = await resolveCleanBaseSound(action, scheduleId);
    if (!base) {
      return new File([record.blob], 'ghep-' + sanitizeFileName(record.name) + '.wav', {
        type: record.blob.type || 'audio/wav'
      });
    }
    const context = new (window.AudioContext || window.webkitAudioContext)();
    try {
      const buffers = [];
      for (const blob of [base, record.blob].filter(Boolean)) {
        buffers.push(await context.decodeAudioData(await blob.arrayBuffer()));
      }
      const rate = context.sampleRate;
      const channels = Math.max(...buffers.map(b => b.numberOfChannels));
      const frames = buffers.reduce((sum, b) => sum + b.length, 0);
      const data = new ArrayBuffer(44 + frames * channels * 2);
      const view = new DataView(data);
      const text = (offset, value) => [...value].forEach((c, i) => view.setUint8(offset + i, c.charCodeAt(0)));
      text(0, 'RIFF');
      view.setUint32(4, data.byteLength - 8, true);
      text(8, 'WAVE');
      text(12, 'fmt ');
      view.setUint32(16, 16, true);
      view.setUint16(20, 1, true);
      view.setUint16(22, channels, true);
      view.setUint32(24, rate, true);
      view.setUint32(28, rate * channels * 2, true);
      view.setUint16(32, channels * 2, true);
      view.setUint16(34, 16, true);
      text(36, 'data');
      view.setUint32(40, data.byteLength - 44, true);
      let offset = 44;
      for (const buffer of buffers) {
        for (let i = 0; i < buffer.length; i++) {
          for (let ch = 0; ch < channels; ch++) {
            const value = Math.max(-1, Math.min(1, buffer.getChannelData(Math.min(ch, buffer.numberOfChannels - 1))[i]));
            view.setInt16(offset, value < 0 ? value * 32768 : value * 32767, true);
            offset += 2;
          }
        }
      }
      return new File([data], 'ghep-' + sanitizeFileName(record.name) + '.wav', { type: 'audio/wav' });
    } finally {
      await context.close().catch(() => {});
    }
  }

  async function buildDirectFile(id) {
    const record = await recordings.get(id);
    if (!record) throw Error('Bản âm thanh đã bị xóa. Vui lòng chọn lại.');
    const prefix = record.kind === 'merged' ? 'ban-ghep-' : 'thu-am-';
    return new File([record.blob], prefix + sanitizeFileName(record.name) + '.wav', {
      type: record.blob.type || 'audio/wav'
    });
  }

  function askRecordingName(titleText, defaultName) {
    let dialog = document.getElementById('gdq-name-dialog');
    if (!dialog) {
      document.body.insertAdjacentHTML('beforeend', `
        <dialog id="gdq-name-dialog" class="mobile-review-dialog gdq-name-dialog" aria-labelledby="gdq-name-title">
          <h2 id="gdq-name-title">Lưu vào kho âm thanh</h2>
          <p id="gdq-name-subtitle">Đặt tên dễ nhớ để sử dụng cho lịch phát và quản lý trong Cài đặt.</p>
          <label for="gdq-name-input">Tên bản ghi</label>
          <input id="gdq-name-input" type="text" maxlength="120" autocomplete="off">
          <p id="gdq-name-error" class="gdq-name-error" hidden></p>
          <div class="mobile-review-actions">
            <button type="button" id="gdq-name-cancel" class="btn dark">Hủy</button>
            <button type="button" id="gdq-name-confirm" class="btn green">💾 Lưu lại</button>
          </div>
        </dialog>
      `);
      dialog = document.getElementById('gdq-name-dialog');
    }
    const titleEl = document.getElementById('gdq-name-title');
    const inputEl = document.getElementById('gdq-name-input');
    const errEl = document.getElementById('gdq-name-error');
    const btnCancel = document.getElementById('gdq-name-cancel');
    const btnConfirm = document.getElementById('gdq-name-confirm');
    titleEl.textContent = titleText;
    inputEl.value = defaultName || '';
    errEl.hidden = true;
    errEl.textContent = '';

    return new Promise(resolve => {
      let settled = false;
      const finish = value => {
        if (settled) return;
        settled = true;
        btnCancel.onclick = null;
        btnConfirm.onclick = null;
        dialog.removeEventListener('close', onClose);
        if (dialog.open) dialog.close();
        resolve(value);
      };
      const onClose = () => finish(null);
      btnCancel.onclick = () => finish(null);
      btnConfirm.onclick = () => {
        const val = inputEl.value.trim();
        if (!val) {
          errEl.textContent = 'Vui lòng nhập tên bản ghi.';
          errEl.hidden = false;
          inputEl.focus();
          return;
        }
        finish(val);
      };
      inputEl.onkeydown = e => {
        if (e.key === 'Enter') {
          e.preventDefault();
          btnConfirm.click();
        }
      };
      dialog.addEventListener('close', onClose);
      dialog.showModal();
      inputEl.focus();
      inputEl.select();
    });
  }

  function createSettingsStorageManager() {
    let filterKind = 'all';
    let editingId = null;
    let previewAudio = null;
    let previewId = null;
    let previewTimer = null;
    let activeContainer = null;

    function stopPreview() {
      if (previewTimer) {
        clearInterval(previewTimer);
        previewTimer = null;
      }
      if (previewAudio) {
        try {
          previewAudio.pause();
          if (previewAudio.src?.startsWith('blob:')) URL.revokeObjectURL(previewAudio.src);
          previewAudio.src = '';
        } catch {}
        previewAudio = null;
      }
      previewId = null;
    }

    function updateProgressUI(card, audio, totalSec) {
      const fill = card?.querySelector('.gdq-storage-progress-fill');
      const timeEl = card?.querySelector('.gdq-storage-play-time');
      if (!fill || !timeEl || !audio) return;
      const dur = Number.isFinite(audio.duration) && audio.duration > 0 ? audio.duration : (totalSec || 0);
      const cur = audio.currentTime || 0;
      const pct = dur > 0 ? Math.min(100, (cur / dur) * 100) : 0;
      fill.style.width = pct.toFixed(1) + '%';
      timeEl.textContent = formatDuration(cur) + ' / ' + formatDuration(dur);
    }

    async function render() {
      if (!activeContainer || !activeContainer.isConnected) {
        stopPreview();
        return;
      }
      const all = await recordings.list();
      const recordedCount = all.filter(r => r.kind === 'recorded').length;
      const mergedCount = all.filter(r => r.kind === 'merged').length;
      const totalBytes = all.reduce((sum, r) => sum + (r.size || 0), 0);
      const filtered = filterKind === 'all' ? all : all.filter(r => r.kind === filterKind);

      activeContainer.innerHTML = '';
      const wrapper = document.createElement('section');
      wrapper.className = 'gdq-storage-section';
      wrapper.id = 'gdq-settings-recordings-section';

      const header = document.createElement('div');
      header.className = 'gdq-storage-header';
      const titleWrap = document.createElement('div');
      const heading = document.createElement('h4');
      heading.textContent = '🗄 Lưu trữ Âm thanh Thu âm & Bản ghép';
      const sub = document.createElement('p');
      sub.className = 'gdq-storage-sub';
      sub.textContent = 'Quản lý các bản tự thu âm và bản ghép âm thanh dùng cho Lịch phát.';
      titleWrap.append(heading, sub);

      const summary = document.createElement('span');
      summary.className = 'gdq-storage-summary';
      summary.textContent = all.length + ' bản ghi · ' + formatBytes(totalBytes);
      header.append(titleWrap, summary);
      wrapper.append(header);

      const tabs = document.createElement('div');
      tabs.className = 'gdq-storage-filters';
      for (const [key, label] of [
        ['all', `Tất cả (${all.length})`],
        ['recorded', `🎙 Tự thu âm (${recordedCount})`],
        ['merged', `🔗 Ghép âm thanh (${mergedCount})`]
      ]) {
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'gdq-filter-pill' + (filterKind === key ? ' is-active' : '');
        btn.textContent = label;
        btn.onclick = () => { filterKind = key; render(); };
        tabs.append(btn);
      }
      wrapper.append(tabs);

      const listEl = document.createElement('div');
      listEl.className = 'gdq-storage-list';

      if (!filtered.length) {
        const empty = document.createElement('div');
        empty.className = 'gdq-storage-empty';
        empty.innerHTML = all.length
          ? '<p>Không có bản ghi nào trong mục lọc này.</p>'
          : '<p><b>Kho lưu trữ đang trống.</b></p><small>Vào mục <b>🎙 Phòng thu</b> để tự thu âm hoặc ghép âm thanh rồi bấm <b>💾 Lưu</b> để lưu trữ tại đây.</small>';
        listEl.append(empty);
      } else {
        for (const item of filtered) {
          const isPlayingThis = previewId === item.id && previewAudio && !previewAudio.paused;
          const isEditingThis = editingId === item.id;
          const card = document.createElement('article');
          card.className = 'gdq-storage-card' + (isPlayingThis ? ' is-playing' : '');
          card.dataset.recordId = item.id;

          const top = document.createElement('div');
          top.className = 'gdq-storage-card-top';
          const badge = document.createElement('span');
          badge.className = 'gdq-kind-badge ' + (item.kind === 'merged' ? 'is-merged' : 'is-recorded');
          badge.textContent = item.kind === 'merged' ? '🔗 Ghép âm thanh' : '🎙 Tự thu âm';

          const dateText = item.createdAt
            ? new Date(item.createdAt).toLocaleString('vi-VN', { hour: '2-digit', minute: '2-digit', day: '2-digit', month: '2-digit' })
            : '';
          const meta = document.createElement('span');
          meta.className = 'gdq-storage-meta';
          meta.textContent = [item.duration ? '⏱ ' + formatDuration(item.duration) : '', formatBytes(item.size), dateText].filter(Boolean).join(' · ');
          top.append(badge, meta);
          card.append(top);

          if (isEditingThis) {
            const editRow = document.createElement('div');
            editRow.className = 'gdq-storage-rename-row';
            const input = document.createElement('input');
            input.type = 'text';
            input.maxLength = 120;
            input.value = item.name;
            input.setAttribute('aria-label', 'Tên mới của bản ghi');
            const saveBtn = document.createElement('button');
            saveBtn.type = 'button';
            saveBtn.className = 'gdq-storage-btn is-primary';
            saveBtn.textContent = 'Lưu';
            saveBtn.onclick = async () => {
              try {
                await recordings.rename(item.id, input.value);
                editingId = null;
                window.showToast?.('✓ Đã đổi tên bản ghi.', 'success', 2200);
              } catch (e) {
                window.showToast?.(e.message, 'error');
              }
            };
            const cancelBtn = document.createElement('button');
            cancelBtn.type = 'button';
            cancelBtn.className = 'gdq-storage-btn';
            cancelBtn.textContent = 'Hủy';
            cancelBtn.onclick = () => { editingId = null; render(); };
            input.onkeydown = e => {
              if (e.key === 'Enter') { e.preventDefault(); saveBtn.click(); }
              if (e.key === 'Escape') { e.preventDefault(); cancelBtn.click(); }
            };
            editRow.append(input, saveBtn, cancelBtn);
            card.append(editRow);
            setTimeout(() => { input.focus(); input.select(); }, 20);
          } else {
            const title = document.createElement('div');
            title.className = 'gdq-storage-title';
            title.textContent = item.name;
            card.append(title);
          }

          if (isPlayingThis) {
            const prog = document.createElement('div');
            prog.className = 'gdq-storage-progress-wrap';
            prog.innerHTML = `<div class="gdq-storage-progress-bar"><div class="gdq-storage-progress-fill"></div></div><span class="gdq-storage-play-time">00:00 / ${formatDuration(item.duration)}</span>`;
            card.append(prog);
            updateProgressUI(card, previewAudio, item.duration);
          }

          const actions = document.createElement('div');
          actions.className = 'gdq-storage-actions';

          const playBtn = document.createElement('button');
          playBtn.type = 'button';
          playBtn.className = 'gdq-storage-btn ' + (isPlayingThis ? 'is-active' : 'is-primary');
          playBtn.textContent = isPlayingThis ? '⏹ Dừng' : '▶ Nghe thử';
          playBtn.onclick = async () => {
            if (isPlayingThis) {
              stopPreview();
              render();
              return;
            }
            stopPreview();
            try {
              const url = URL.createObjectURL(item.blob);
              const audio = new Audio(url);
              previewAudio = audio;
              previewId = item.id;
              audio.onended = () => { stopPreview(); render(); };
              audio.onerror = () => { stopPreview(); render(); window.showToast?.('Không thể phát bản âm thanh này.', 'error'); };
              await audio.play();
              await render();
              previewTimer = setInterval(() => {
                const currentCard = activeContainer?.querySelector(`[data-record-id="${item.id}"]`);
                if (!currentCard || !previewAudio) return;
                updateProgressUI(currentCard, previewAudio, item.duration);
              }, 200);
            } catch (e) {
              stopPreview();
              render();
              window.showToast?.(e.message || 'Không thể phát thử.', 'error');
            }
          };

          const renameBtn = document.createElement('button');
          renameBtn.type = 'button';
          renameBtn.className = 'gdq-storage-btn';
          renameBtn.textContent = '✏️ Đổi tên';
          renameBtn.onclick = () => { editingId = item.id; render(); };

          const downloadBtn = document.createElement('button');
          downloadBtn.type = 'button';
          downloadBtn.className = 'gdq-storage-btn';
          downloadBtn.textContent = '⬇ Tải về';
          downloadBtn.onclick = async () => {
            try {
              const fileName = sanitizeFileName(item.name) + '.wav';
              if (window.GdqSaveBlobToLocalFile) {
                const saved = await window.GdqSaveBlobToLocalFile(item.blob, fileName);
                if (saved) window.showToast?.('✓ Đã lưu tệp ' + fileName, 'success', 2500);
              } else {
                const a = document.createElement('a');
                a.href = URL.createObjectURL(item.blob);
                a.download = fileName;
                a.click();
              }
            } catch (e) {
              window.showToast?.(e.message || 'Không thể tải xuống.', 'error');
            }
          };

          const deleteBtn = document.createElement('button');
          deleteBtn.type = 'button';
          deleteBtn.className = 'gdq-storage-btn is-danger';
          deleteBtn.textContent = '🗑 Xóa';
          deleteBtn.onclick = async () => {
            if (!confirm(`Xóa bản ghi "${item.name}"?\n(Các lịch phát đã gán bản ghi này trước đó vẫn giữ bản sao âm thanh riêng.)`)) return;
            if (previewId === item.id) stopPreview();
            if (editingId === item.id) editingId = null;
            await recordings.remove(item.id);
            window.showToast?.('Đã xóa bản ghi khỏi kho lưu trữ.', 'info', 2200);
          };

          actions.append(playBtn, renameBtn, downloadBtn, deleteBtn);
          card.append(actions);
          listEl.append(card);
        }
      }

      wrapper.append(listEl);
      activeContainer.append(wrapper);
    }

    document.addEventListener('gdq-recordings-changed', () => {
      if (activeContainer?.isConnected) render().catch(console.warn);
    });

    const sheet = document.getElementById('modal-sheet');
    if (sheet) {
      new MutationObserver(() => {
        if (!sheet.classList.contains('active')) {
          stopPreview();
          editingId = null;
        }
      }).observe(sheet, { attributes: true, attributeFilter: ['class'] });
    }

    return {
      mount(container) {
        if (!container) return;
        activeContainer = container;
        editingId = null;
        render().catch(console.warn);
      },
      stopPreview
    };
  }

  const settingsManager = createSettingsStorageManager();

  window.GdqRecordings = {
    ...recordings,
    compose,
    mountSettingsManager: container => settingsManager.mount(container),
    open: () => {
      if (typeof window.openModalSheet === 'function') {
        window.openModalSheet('settings');
        setTimeout(() => document.getElementById('gdq-settings-recordings-section')?.scrollIntoView({ behavior: 'smooth', block: 'start' }), 120);
      }
    }
  };
  window.GdqDailySchedules = { cutoff, normalize };

  function init() {
    if (!window.GdqSchedule || !window.GdqMobile?.libraryReady) {
      setTimeout(init, 30);
      return;
    }

    const oldGet = StorageManager.getSchedules;
    const oldSave = StorageManager.saveSchedules;
    function clean(list, now = Date.now()) {
      return list.map(s => normalize(s, now)).filter(s => fixedIds.has(s.id) || s.expiresAt > now);
    }
    StorageManager.getSchedules = () => {
      const list = oldGet();
      const next = clean(list);
      if (JSON.stringify(list) !== JSON.stringify(next)) localStorage.setItem(scheduleKey, JSON.stringify(next));
      return next;
    };
    StorageManager.saveSchedules = list => oldSave(clean(list));

    let timer;
    function sweep() {
      clearTimeout(timer);
      let previous = [];
      for (const key of [scheduleKey, 'gdqpan_k471_temporary_schedules']) {
        try {
          const value = JSON.parse(localStorage.getItem(key) || '[]');
          if (Array.isArray(value)) previous.push(...value.filter(Boolean));
        } catch {}
      }
      const now = Date.now();
      for (const entry of previous) {
        if (!fixedIds.has(entry.id) && normalize(entry, now).expiresAt <= now) {
          StorageManager.deleteScheduleAudio(entry.id).catch(console.warn);
        }
      }
      StorageManager.getSchedules();
      window.GdqTemporarySchedules?.getSchedules();
      window.renderScheduleTable?.();
      window.GdqSchedule.render();
      window.GdqMobile.syncAlarms();
      timer = setTimeout(sweep, Math.max(1, cutoff() - Date.now() + 50));
    }
    document.addEventListener('visibilitychange', () => { if (!document.hidden) sweep(); });
    document.addEventListener('gdqpan-shared', sweep);
    sweep();

    // Studio: Save recorded audio into library
    const btnSaveRecorded = document.getElementById('btn-save-recorded');
    if (btnSaveRecorded) {
      btnSaveRecorded.title = 'Lưu bản tự thu âm vào kho lưu trữ trong Cài đặt';
      window.handleSaveRecorded = async () => {
        btnSaveRecorded.disabled = true;
        try {
          const blob = await VoiceRecorder.getWavBlob();
          if (!blob) throw Error('Chưa có bản thu âm.');
          const defaultName = 'Bản thu ' + new Date().toLocaleString('vi-VN', { hour: '2-digit', minute: '2-digit', day: '2-digit', month: '2-digit' });
          const name = await askRecordingName('Lưu bản tự thu âm', defaultName);
          if (!name) return;
          await recordings.save(blob, name, 'recorded');
          window.showToast('✓ Đã lưu bản tự thu âm vào Kho lưu trữ (quản lý trong Cài đặt).', 'success', 3200);
        } catch (e) {
          window.showToast(e.message, 'error');
        } finally {
          btnSaveRecorded.disabled = false;
        }
      };
    }

    // Studio: Save merged audio into library
    window.handleSaveMerged = async () => {
      const btn = document.getElementById('btn-save-merged');
      if (btn) btn.disabled = true;
      try {
        if (typeof window.buildMergedAudioData !== 'function') {
          throw Error('Chức năng ghép âm thanh chưa sẵn sàng.');
        }
        const result = await window.buildMergedAudioData();
        if (!result?.blob?.size) throw Error('Không tạo được dữ liệu bản ghép.');
        const defaultName = 'Bản ghép ' + new Date().toLocaleString('vi-VN', { hour: '2-digit', minute: '2-digit', day: '2-digit', month: '2-digit' });
        const name = await askRecordingName('Lưu bản ghép âm thanh', defaultName);
        if (!name) return;
        await recordings.save(result.blob, name, 'merged', result.duration);
        window.showToast('✓ Đã lưu bản ghép vào Kho lưu trữ (quản lý trong Cài đặt).', 'success', 3200);
      } catch (e) {
        window.showToast(e.message || 'Không thể lưu bản ghép.', 'error');
      } finally {
        if (btn) btn.disabled = false;
      }
    };

    window.GdqTemporarySchedules?.mount();

    // Schedule dialog: assign recorded or merged audio WITHOUT placing storage management inside Schedule.
    const audioDetails = document.querySelector('#mobile-schedule-fields .mobile-schedule-audio');
    const customFileRow = document.getElementById('sch-custom-file-row');
    if (audioDetails && customFileRow) {
      const pickerWrap = document.createElement('div');
      pickerWrap.className = 'gdq-sch-library-picker';
      pickerWrap.innerHTML = `
        <label class="gdq-sch-picker-label" for="gdq-schedule-recording">Chọn từ kho Tự thu âm / Ghép âm thanh</label>
        <select id="gdq-schedule-recording" class="gdq-recording-select"></select>
        <label id="gdq-schedule-compose-wrap" class="gdq-sch-compose-option" hidden>
          <input type="checkbox" id="gdq-schedule-compose">
          <span>Ghép thêm sau âm hiệu mặc định của hiệu lệnh</span>
        </label>
        <p class="gdq-sch-picker-hint">Tạo bản thu/ghép mới ở <b>Phòng thu</b>; quản lý lưu trữ tại <b>Cài đặt</b>.</p>
      `;
      customFileRow.before(pickerWrap);

      const select = document.getElementById('gdq-schedule-recording');
      const composeWrap = document.getElementById('gdq-schedule-compose-wrap');
      const composeCheck = document.getElementById('gdq-schedule-compose');
      const fileInput = document.getElementById('sch-audio-file-input');
      const fileNameEl = document.getElementById('sch-audio-file-name');
      const btnRemoveSchAudio = document.getElementById('btn-remove-sch-audio');

      let editedId = null;
      let kindMap = new Map();

      const updateComposeVisibility = () => {
        const hasChoice = !!select.value;
        composeWrap.hidden = !hasChoice;
        if (!hasChoice) composeCheck.checked = false;
      };

      const refreshSelect = async () => {
        const previous = select.value;
        const all = await recordings.list();
        kindMap = new Map(all.map(r => [r.id, r.kind]));
        select.replaceChildren(new Option('— Không chọn từ kho (dùng mặc định hoặc tệp từ máy) —', ''));

        const recordedItems = all.filter(r => r.kind === 'recorded');
        if (recordedItems.length) {
          const grp = document.createElement('optgroup');
          grp.label = '🎙 Tự thu âm';
          for (const r of recordedItems) grp.append(new Option(`🎙 ${r.name} (${formatDuration(r.duration)})`, r.id));
          select.append(grp);
        }

        const mergedItems = all.filter(r => r.kind === 'merged');
        if (mergedItems.length) {
          const grp = document.createElement('optgroup');
          grp.label = '🔗 Ghép âm thanh';
          for (const r of mergedItems) grp.append(new Option(`🔗 ${r.name} (${formatDuration(r.duration)})`, r.id));
          select.append(grp);
        }

        select.value = [...select.options].some(o => o.value === previous) ? previous : '';
        updateComposeVisibility();
      };

      document.addEventListener('gdq-recordings-changed', () => refreshSelect().catch(console.warn));
      refreshSelect().catch(console.warn);

      select.onchange = () => {
        if (select.value) {
          // Clear any stale manual file selection so there is no cross-source conflict.
          if (fileInput) fileInput.value = '';
          const selectedText = select.options[select.selectedIndex]?.textContent || 'Bản ghi đã chọn';
          if (fileNameEl) {
            fileNameEl.textContent = `🎧 Sẽ gán: ${selectedText}`;
            fileNameEl.style.color = '#0b5945';
            fileNameEl.style.fontWeight = 'bold';
          }
          if (btnRemoveSchAudio) btnRemoveSchAudio.style.display = 'inline-block';
          // Default to direct playback (user can optionally prepend default chime/action sound).
          composeCheck.checked = false;
        } else {
          window.handleClearSchAudioFile?.();
        }
        updateComposeVisibility();
      };

      if (fileInput) {
        fileInput.addEventListener('change', () => {
          if (fileInput.files?.[0]) {
            select.value = '';
            updateComposeVisibility();
          }
        });
      }

      const oldClear = window.handleClearSchAudioFile;
      window.handleClearSchAudioFile = function (...args) {
        select.value = '';
        updateComposeVisibility();
        return oldClear?.apply(this, args);
      };

      const oldEdit = window.editSchedule;
      const oldCancel = window.cancelEditSchedule;
      window.editSchedule = function (id) {
        editedId = id;
        select.value = '';
        updateComposeVisibility();
        return oldEdit.apply(this, arguments);
      };
      window.cancelEditSchedule = function () {
        editedId = null;
        select.value = '';
        updateComposeVisibility();
        return oldCancel.apply(this, arguments);
      };

      const save = document.getElementById('btn-add-schedule');
      let bypass = false;
      save.addEventListener('click', async event => {
        if (bypass) return;
        if (!fixedIds.has(editedId)) {
          const value = document.getElementById('sch-time-input').value;
          if (/^\d{2}:\d{2}$/.test(value)) {
            const now = Date.now();
            const target = new Date(now);
            const [h, m] = value.split(':').map(Number);
            target.setHours(h, m, 0, 0);
            if (+target <= now) target.setDate(target.getDate() + 1);
            if (+target >= cutoff(now)) {
              event.preventDefault();
              event.stopImmediatePropagation();
              window.showToast('Chọn giờ phát trước lần dọn lịch 16:30 kế tiếp.', 'error');
              return;
            }
          }
        }
        if (!select.value) return;

        event.preventDefault();
        event.stopImmediatePropagation();
        save.disabled = true;
        try {
          const action = document.getElementById('sch-action-select').value;
          const file = composeCheck.checked
            ? await compose(action, select.value, editedId)
            : await buildDirectFile(select.value);
          const transfer = new DataTransfer();
          transfer.items.add(file);
          fileInput.files = transfer.files;
          window.handleSchAudioFileSelected(fileInput);
          select.value = '';
          updateComposeVisibility();
          save.disabled = false;
          bypass = true;
          save.click();
          bypass = false;
        } catch (e) {
          window.showToast(e.message || 'Không thể gán âm thanh cho lịch.', 'error');
        } finally {
          save.disabled = false;
        }
      }, true);
    }
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
