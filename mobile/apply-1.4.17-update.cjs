const fs = require('node:fs');
const path = require('node:path');

function replaceExact(source, target, replacement, label) {
  if (!source.includes(target)) {
    throw Error('Cannot locate target block: ' + label);
  }
  return source.replace(target, replacement);
}

function apply(root = path.join(__dirname, 'www')) {
  const file = path.join(root, 'index.html');
  let html = fs.readFileSync(file, 'utf8').replace(/\r\n/g, '\n');

  html = html.replace('if (s.triggerAt || fixedSound) {', 'if ((s.triggerAt || fixedSound) && !s.hasCustomAudio) {');
  html = html.replaceAll('sau 24h', 'lúc 16:30').replaceAll('sau 24 giờ', 'lúc 16:30').replaceAll('sau 24 tiếng', 'lúc 16:30');

  // A cancelled native range gesture must not block time updates across tracks.
  if (!html.includes('// R4: release cancelled scrubbing')) {
    html = replaceExact(html, '  function resetSeekBar() {', '  function resetSeekBar() {\n    isUserScrubbing = false; // R4: release cancelled scrubbing', 'resetSeekBar');
    const marker = "    slider.addEventListener('change', finishSeek);";
    html = replaceExact(
      html,
      marker,
      `    const cancelSeek = () => {
      isUserScrubbing = false;
      updateSeekBarUI(AudioEngine.getPlaybackInfo());
    };
    for (const event of ['pointercancel', 'touchcancel', 'lostpointercapture', 'blur']) {
      slider.addEventListener(event, cancelSeek);
    }
    window.addEventListener('pointerup', finishSeek);
    window.addEventListener('touchend', finishSeek);
    window.addEventListener('blur', cancelSeek);
    document.addEventListener('visibilitychange', cancelSeek);
    window.GdqPlaybackUI = { refresh: updateSeekBarUI };
` + marker,
      'playback seek handlers'
    );
  }

  if (!html.includes('src="mobile-schedule-recordings.js"')) {
    html = html.replace('</body>', '<script src="mobile-schedule-recordings.js"></script></body>');
  }
  if (!html.includes('src="temporary-schedules.js"')) {
    html = html.replace('<script src="mobile-schedule-recordings.js">', '<script src="temporary-schedules.js"></script><script src="mobile-schedule-recordings.js">');
  }
  if (!html.includes('src="mobile-icons.js"')) {
    html = html.replace('</body>', '<script src="mobile-icons.js"></script></body>');
  }

  // R6: Remove AI voice across Studio, Schedule, Settings; single-pass audio playback without loops;
  // add Merge save-to-library button and Settings recording storage slot.
  if (!html.includes('<!-- R6: no-ai-no-loop -->')) {
    html = html.replace('<script src="mobile-speech.js"></script>', '');

    // 1. Studio panel: remove TTS tab, make Tự Thu Âm default active, remove repeat selects, add save merged button.
    const studioStart = '      <!-- 5. Thông báo khác & Phòng thu / Ghép âm thanh -->';
    const recordStart = '          <!-- TAB 2: TỰ THU ÂM (VOICE RECORDER) -->\n          <div id="tab-pane-record" class="tab-content">';
    const sIdx = html.indexOf(studioStart);
    const rIdx = html.indexOf(recordStart, sIdx);
    if (sIdx < 0 || rIdx < 0) throw Error('Cannot locate Studio TTS tab block');
    html = html.slice(0, sIdx) + `      <!-- 5. Phòng thu & Ghép âm thanh --><!-- R6: no-ai-no-loop -->
      <section class="panel">
        <div class="panel-header">
          <div style="display:flex;align-items:center;gap:8px;">
            <span class="panel-icon">🎙</span> PHÒNG THU
          </div>
        </div>
        <div class="panel-body" style="display:flex;flex-direction:column;gap:8px;">
          <!-- 2 TABS -->
          <div class="panel-tabs">
            <button type="button" class="panel-tab active" data-tab="record" onclick="switchNoticeTab('record')">🎙 Tự Thu Âm</button>
            <button type="button" class="panel-tab" data-tab="merge" onclick="switchNoticeTab('merge')">🔗 Ghép Âm Thanh</button>
          </div>

          <!-- TAB 1: TỰ THU ÂM (VOICE RECORDER) -->
          <div id="tab-pane-record" class="tab-content active">` + html.slice(rIdx + recordStart.length);

    html = replaceExact(
      html,
      `              <div class="tts-row" style="margin-top:6px;">
                <label style="font-size:12px;font-weight:700;display:flex;align-items:center;gap:6px;flex:1;">
                  Chế độ phát lặp:
                  <select id="record-repeat-select" style="flex:1;padding:5px;border-radius:5px;border:1px solid #cbd5d1;font-size:12px;">
                    <option value="1">Phát 1 lần</option>
                    <option value="2">Lặp 2 lần</option>
                    <option value="3">Lặp 3 lần</option>
                    <option value="loop">Lặp liên tục</option>
                  </select>
                </label>
              </div>

`,
      '',
      'record repeat select'
    );

    html = replaceExact(
      html,
      `                <div style="display:flex;gap:14px;font-size:11.5px;font-weight:600;margin-bottom:8px;flex-wrap:wrap;">
                  <label style="cursor:pointer;"><input type="radio" name="merge-body-type" value="uploaded" checked onchange="toggleMergeBodyType()"> 📁 Tải file âm thanh từ máy</label>
                  <label style="cursor:pointer;"><input type="radio" name="merge-body-type" value="recorded" onchange="toggleMergeBodyType()"> 🎙 Bản tự thu âm (Tab Thu Âm)</label>
                  <label style="cursor:pointer;"><input type="radio" name="merge-body-type" value="tts" onchange="toggleMergeBodyType()"> 📝 Đọc văn bản (TTS)</label>
                </div>

                <!-- Lựa chọn 1: Tải tệp từ máy -->
                <div id="merge-body-file-wrap" style="display:flex;gap:8px;align-items:center;margin-top:4px;flex-wrap:wrap;">
                  <input type="file" id="merge-body-file-input" accept="audio/*" style="display:none;" onchange="handleMergeBodyFile(this)">
                  <button type="button" class="btn blue" style="font-size:11px;padding:4px 10px;" onclick="document.getElementById('merge-body-file-input').click()">📁 Chọn tệp từ máy (.mp3, .wav, .m4a)...</button>
                  <span id="merge-body-file-name" style="font-size:11px;color:#555;font-style:italic;">Chưa chọn tệp</span>
                  <button type="button" id="btn-remove-merge-body" class="btn red" style="display:none;font-size:10.5px;padding:2px 6px;" onclick="handleClearMergeBodyFile()" title="Hủy tệp âm thanh đã chọn">✕ Hủy</button>
                </div>

                <!-- Lựa chọn 2: TTS -->
                <div id="merge-tts-input-wrap" style="display:none;margin-top:4px;">
                  <div style="display:flex;gap:6px;align-items:center;">
                    <input type="text" id="merge-tts-text" placeholder="Nhập câu thông báo cần ghép nối..." style="flex:1;padding:6px 9px;border:1px solid #cbd5d1;border-radius:5px;font-size:11.5px;" oninput="toggleMergeTtsCancelBtn()">
                    <button type="button" id="btn-cancel-merge-tts" class="btn red" style="display:none;font-size:10.5px;padding:4px 8px;white-space:nowrap;" onclick="handleClearMergeTtsDraft()" title="Hủy câu văn bản nháp">✕ Hủy</button>
                  </div>
                </div>

                <!-- Lựa chọn 3: Bản thu âm Tab 2 -->`,
      `                <div style="display:flex;gap:14px;font-size:11.5px;font-weight:600;margin-bottom:8px;flex-wrap:wrap;">
                  <label style="cursor:pointer;"><input type="radio" name="merge-body-type" value="uploaded" checked onchange="toggleMergeBodyType()"> 📁 Tải file âm thanh từ máy</label>
                  <label style="cursor:pointer;"><input type="radio" name="merge-body-type" value="recorded" onchange="toggleMergeBodyType()"> 🎙 Bản tự thu âm (Tab Thu Âm)</label>
                </div>

                <!-- Lựa chọn 1: Tải tệp từ máy -->
                <div id="merge-body-file-wrap" style="display:flex;gap:8px;align-items:center;margin-top:4px;flex-wrap:wrap;">
                  <input type="file" id="merge-body-file-input" accept="audio/*" style="display:none;" onchange="handleMergeBodyFile(this)">
                  <button type="button" class="btn blue" style="font-size:11px;padding:4px 10px;" onclick="document.getElementById('merge-body-file-input').click()">📁 Chọn tệp từ máy (.mp3, .wav, .m4a)...</button>
                  <span id="merge-body-file-name" style="font-size:11px;color:#555;font-style:italic;">Chưa chọn tệp</span>
                  <button type="button" id="btn-remove-merge-body" class="btn red" style="display:none;font-size:10.5px;padding:2px 6px;" onclick="handleClearMergeBodyFile()" title="Hủy tệp âm thanh đã chọn">✕ Hủy</button>
                </div>

                <!-- Lựa chọn 2: Bản thu âm Tab Thu Âm -->`,
      'merge body TTS option'
    );

    html = replaceExact(
      html,
      `                <!-- Lặp lại & Thao tác -->
                <div style="display:flex;gap:6px;align-items:center;margin-top:4px;flex-wrap:wrap;">
                  <label style="font-size:11.5px;font-weight:700;display:flex;align-items:center;gap:4px;">
                    Lặp:
                    <select id="merge-repeat-select" style="padding:5px;border:1px solid #cbd5d1;border-radius:5px;font-size:11px;">
                      <option value="1">1 lần</option>
                      <option value="2">2 lần</option>
                      <option value="3">3 lần</option>
                      <option value="loop">Lặp liên tục</option>
                    </select>
                  </label>
                  <button type="button" class="btn green" style="flex:1;padding:6px 8px;font-size:11.5px;" onclick="handlePlayMerged()">▶ PHÁT BẢN GHÉP</button>
                  <button type="button" class="btn dark" style="padding:6px 8px;font-size:11.5px;" onclick="handleExportMergedWav()">⬇ XUẤT .WAV</button>
                </div>`,
      `                <!-- Thao tác phát & lưu bản ghép -->
                <div style="display:flex;gap:6px;align-items:center;margin-top:4px;flex-wrap:wrap;">
                  <button type="button" class="btn green" style="flex:1;padding:6px 8px;font-size:11.5px;" onclick="handlePlayMerged()">▶ PHÁT BẢN GHÉP</button>
                  <button type="button" id="btn-save-merged" class="btn blue" style="padding:6px 10px;font-size:11.5px;" onclick="handleSaveMerged()" title="Lưu bản ghép vào kho lưu trữ trong ứng dụng">💾 LƯU BẢN GHÉP</button>
                  <button type="button" class="btn dark" style="padding:6px 8px;font-size:11.5px;" onclick="handleExportMergedWav()">⬇ XUẤT .WAV</button>
                </div>`,
      'merge repeat select'
    );

    // 2. Schedule input: remove AI text field
    html = replaceExact(
      html,
      '            <input type="text" id="sch-text-input" placeholder="Nội dung riêng (tùy chọn)" style="flex:1.5;padding:6px;border:1px solid #cbd5d1;border-radius:5px;font-size:12px;">\n',
      '',
      'sch-text-input'
    );

    // 3. Foreground checkSchedule: no TTS, consistent custom/default sound precedence, play once
    html = replaceExact(
      html,
      `        const fixedSound = StorageManager.getFixedScheduleSound(s.id);
        if ((s.triggerAt || fixedSound) && !s.hasCustomAudio) {
          const soundKey = fixedSound || s.action;
          const soundPath = AudioEngine.DEFAULT_SOUND_MAP[soundKey] || AudioEngine.DEFAULT_SOUND_MAP['Báo thức'];
          try {
            await AudioEngine.playAudioUrl(soundPath, s.action);
          } catch (e) {
            if (typeof AudioEngine !== 'undefined') await AudioEngine.triggerActionSound(s.action || 'Báo thức');
          }
          if (s.text && typeof TTSEngine !== 'undefined') {
            await TTSEngine.speakWithChime(s.text, settings);
          }
        } else if (s.hasCustomAudio) {
          const rec = await StorageManager.getScheduleAudio(s.id);
          if (rec && rec.blob && typeof AudioEngine !== 'undefined') {
            await AudioEngine.playAudioBlob(rec.blob, rec.fileName || s.action);
          } else if (typeof AudioEngine !== 'undefined') {
            await AudioEngine.triggerActionSound(s.action);
          }
        } else if (s.action === 'Thông báo khác') {
          const content = s.text || StorageManager.getSavedText() || 'Thông báo tự động theo thời gian biểu.';
          if (typeof TTSEngine !== 'undefined') {
            await TTSEngine.speakWithChime(content, settings);
          }
        } else {
          // 1. Phát âm thanh hiệu lệnh từ Sound/ hoặc Synthesizer
          if (typeof AudioEngine !== 'undefined') {
            await AudioEngine.triggerActionSound(s.action);
          }
          if (abortFlag) break;

          // 2. Nếu có nội dung thông báo hoặc mẫu văn bản, phát tiếp giọng đọc
          // Chỉ đọc giọng nói nếu người dùng có chủ động nhập nội dung thông báo riêng (s.text)
          const speechText = s.text;
          if (speechText && typeof TTSEngine !== 'undefined') {
            await new Promise((r) => {
              scheduleGapResolve = r;
              scheduleGapTimer = setTimeout(() => {
                scheduleGapTimer = null;
                scheduleGapResolve = null;
                r();
              }, 800);
            });
            if (abortFlag) break;
            await TTSEngine.speak(speechText, settings);
          }
        }`,
      `        const fixedSound = StorageManager.getFixedScheduleSound(s.id);
        if (s.hasCustomAudio) {
          const rec = await StorageManager.getScheduleAudio(s.id);
          if (rec && rec.blob && typeof AudioEngine !== 'undefined') {
            await AudioEngine.playAudioBlob(rec.blob, rec.fileName || s.action);
          } else if (typeof AudioEngine !== 'undefined') {
            await AudioEngine.triggerActionSound(fixedSound || s.action);
          }
        } else if (s.action !== 'Thông báo khác' && typeof AudioEngine !== 'undefined') {
          const soundKey = fixedSound || s.action;
          await AudioEngine.triggerActionSound(soundKey);
        }`,
      'checkSchedule audio only'
    );

    // 4. switchNoticeTab: only record & merge
    html = replaceExact(
      html,
      `    const panes = {
      tts: document.getElementById('tab-pane-tts'),
      record: document.getElementById('tab-pane-record'),
      merge: document.getElementById('tab-pane-merge')
    };`,
      `    const panes = {
      record: document.getElementById('tab-pane-record'),
      merge: document.getElementById('tab-pane-merge')
    };`,
      'switchNoticeTab panes'
    );

    // 5. triggerEmergency: play siren once and stop, no TTS voice
    html = replaceExact(
      html,
      `    if (session !== currentPlaybackSession) return;

    // 2. Tiếp theo phát thông báo khẩn tuần tự (không dùng setTimeout ngầm)
    const customText = (document.getElementById('tts-input-desktop')?.value || 
                        document.getElementById('quick-tts-mobile')?.value || '').trim();
    const alertMsg = customText || 'Thông báo khẩn cấp. Đề nghị toàn thể đơn vị khẩn trương cơ động thực hiện nhiệm vụ theo quy định.';

    showPlaybackBar('📢 THÔNG BÁO KHẨN CẤP (LỜI NÓI)');
    await TTSEngine.speak(alertMsg, {
      region: currentRegionVoice,
      rate: 1.05,
      volume: 1.0
    });
    if (session === currentPlaybackSession) {`,
      `    if (session === currentPlaybackSession) {`,
      'triggerEmergency no TTS'
    );

    // 6. handlePlayRecorded: play once without repeat/loop
    html = replaceExact(
      html,
      `    const repeatTimes = document.getElementById('record-repeat-select')?.value || '1';
    handleStopAll();
    const session = ++currentPlaybackSession;

    StorageManager.addLog('Phát bản thu âm', \`Lặp: \${repeatTimes}\`);
    showPlaybackBar('Bản tự thu âm');
    await AudioEngine.playWithRepeat(async () => {
      if (session !== currentPlaybackSession) return;
      await AudioEngine.playAudioBlob(blob, 'Ban_thu_am');
    }, repeatTimes);`,
      `    handleStopAll();
    const session = ++currentPlaybackSession;

    StorageManager.addLog('Phát bản thu âm');
    showPlaybackBar('Bản tự thu âm');
    await AudioEngine.playAudioBlob(blob, 'Ban_thu_am');`,
      'handlePlayRecorded single pass'
    );

    // Export saveBlobToLocalFile for Settings storage download button
    html = replaceExact(
      html,
      '  window.handleSaveRecorded = async function () {',
      '  window.GdqSaveBlobToLocalFile = saveBlobToLocalFile;\n\n  window.handleSaveRecorded = async function () {',
      'export GdqSaveBlobToLocalFile'
    );

    // 7. handlePlayMerged: always 1 pass, no loop, no TTS
    html = replaceExact(
      html,
      `      const repeatTimes = document.getElementById('merge-repeat-select')?.value || '1';`,
      `      const repeatTimes = '1';`,
      'handlePlayMerged single pass'
    );

    // 8. Schedule rendering & CRUD: remove s.text display & require audio for "Thông báo khác"
    html = replaceExact(
      html,
      `<td data-label="Nội dung"><b>\${escapeHtml(s.action)}</b>\${customBadge}\${expireBadge}\${s.text ? \`<br><small style="color:#666;">"\${escapeHtml(s.text)}"</small>\` : ''}</td>`,
      `<td data-label="Nội dung"><b>\${escapeHtml(s.action)}</b>\${customBadge}\${expireBadge}</td>`,
      'renderScheduleTable desktop cell'
    );
    html = replaceExact(
      html,
      `<small style="color:#666;">\${escapeHtml(s.text || 'Lệnh mặc định')}\${expireTag}</small>`,
      `<small style="color:#666;">\${s.hasCustomAudio ? 'Âm thanh riêng' : 'Lệnh mặc định'}\${expireTag}</small>`,
      'renderScheduleTable mobile cell'
    );

    html = replaceExact(
      html,
      `    const text = (textInput?.value || '').trim();

    const schedules = StorageManager.getSchedules();`,
      `    const text = '';
    const schedules = StorageManager.getSchedules();
    const existingEditing = editingScheduleId ? schedules.find(s => s.id === editingScheduleId) : null;
    const willHaveAudio = !!currentSchAudioFile || (!!existingEditing?.hasCustomAudio && !document.getElementById('sch-audio-file-name')?.textContent.includes('Chưa chọn'));
    if (actionSelect?.value === 'Thông báo khác' && !willHaveAudio) {
      window.showToast('⚠️ Vui lòng chọn tệp âm thanh hoặc bản thu/ghép cho mục "Thông báo khác".', 'warning', 3500);
      return;
    }`,
      'handleAddSchedule no text & custom audio guard'
    );

    html = replaceExact(
      html,
      `          <input type="text" id="m-sch-txt" class="voice-test-input" placeholder="Nội dung thông báo riêng (nếu có)" style="width:100%;margin-bottom:8px;">\n`,
      '',
      'modal schedule m-sch-txt'
    );

    // 9. Settings Modal: remove AI voice settings, add Recording Storage Management slot prominently at top
    html = replaceExact(
      html,
      `      <div style="display:flex;flex-direction:column;gap:14px;">
        <div style="background:#eef4f1;padding:12px;border-radius:10px;">`,
      `      <div style="display:flex;flex-direction:column;gap:14px;">
        <div id="settings-recordings-storage-slot"></div>
        <div style="background:#eef4f1;padding:12px;border-radius:10px;">`,
      'settings modal top storage slot'
    );
    html = replaceExact(
      html,
      `        <div style="background:#eef4f1;padding:12px;border-radius:10px;">
          <h4 style="font-size:13px;color:var(--primary-dark);margin-bottom:8px;">🎙 Cấu hình Giọng đọc & Quy trình Thông báo</h4>
          <label style="display:flex;align-items:center;gap:8px;font-size:12.5px;margin-bottom:8px;cursor:pointer;">
            <input type="checkbox" id="set-chime" \${settings.chimeBeforeSpeech !== false ? 'checked' : ''}>
            <span>Đổ chuông hiệu quân sự "Tùng tùng tùng" trước khi đọc thông báo</span>
          </label>
          <div style="display:flex;align-items:center;gap:10px;font-size:12.5px;margin-bottom:8px;">
            <span>Số lần lặp lại nội dung:</span>
            <select id="set-repeat" class="tts-select" style="max-width:120px;">
              <option value="1" \${settings.repeatTimes === 1 ? 'selected' : ''}>1 lần</option>
              <option value="2" \${settings.repeatTimes === 2 ? 'selected' : ''}>2 lần</option>
            </select>
          </div>
          <div style="margin-top:10px;border-top:1px dashed #cbd5d1;padding-top:10px;">
            <label style="font-size:12.5px;font-weight:700;display:block;margin-bottom:4px;">Kết nối Giọng đọc AI Online (Tùy chọn):</label>
            <div style="display:flex;gap:8px;">
              <select id="set-tts-provider" class="tts-select" style="max-width:130px;">
                <option value="offline" \${settings.ttsProvider === 'offline' ? 'selected' : ''}>Offline thiết bị</option>
                <option value="ai_fpt" \${settings.ttsProvider === 'ai_fpt' ? 'selected' : ''}>FPT.AI</option>
              </select>
              <input type="text" id="set-api-key" class="voice-test-input" placeholder="Nhập API Key nếu dùng AI" value="\${escapeHtml(settings.apiKey || '')}">
            </div>
          </div>
        </div>`,
      ``,
      'settings modal AI section removal'
    );

    html = replaceExact(
      html,
      `    window.GdqAccount?.mountSettings(modalContent);`,
      `    window.GdqAccount?.mountSettings(modalContent);
    window.GdqRecordings?.mountSettingsManager?.(document.getElementById('settings-recordings-storage-slot'));`,
      'mountSettingsManager call'
    );

    html = replaceExact(
      html,
      `    settings.chimeBeforeSpeech = document.getElementById('set-chime')?.checked !== false;
    settings.repeatTimes = parseInt(document.getElementById('set-repeat')?.value || '1', 10);
    settings.ttsProvider = document.getElementById('set-tts-provider')?.value || 'offline';
    settings.apiKey = (document.getElementById('set-api-key')?.value || '').trim();`,
      '',
      'saveSystemSettings AI fields'
    );

    html = replaceExact(
      html,
      `          <li>Tự động điểm chuông và đọc hiệu lệnh 9 chế độ sinh hoạt nề nếp trong ngày.</li>
          <li>Đọc văn bản thông báo bằng giọng AI Neural 3 miền (Bắc - Trung - Nam, Nam/Nữ).</li>
          <li>Bộ trộn âm thanh số chuyên nghiệp (Digital Audio Mixer): Ghép nhạc nền khi đọc thông báo AI và thu âm trực tiếp.</li>`,
      `          <li>Tự động phát hiệu lệnh 9 chế độ sinh hoạt nề nếp trong ngày theo đúng thời lượng âm thanh.</li>
          <li>Phòng thu âm trực tiếp và ghép nối nhiều đoạn âm thanh thành bản phát hoàn chỉnh.</li>`,
      'renderAboutModal AI text'
    );
  }

  fs.writeFileSync(file, html);
  require('./patch-account-recordings.cjs')(root);
}

module.exports = apply;
if (require.main === module) apply(process.argv[2]);
