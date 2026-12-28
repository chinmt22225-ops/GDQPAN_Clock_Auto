const fs = require('node:fs');
const path = require('node:path');

module.exports = function (root) {
  const file = path.join(root, 'assets', 'account.js');
  let source = fs.readFileSync(file, 'utf8').replace(/\r\n/g, '\n');

  if (!source.includes('const localCompositions=[];')) {
    const before = "  await backupOriginal();\n  current();\n  for(const f of data.files.filter(f=>f.kind!=='studio')){const id=base+'|'+f.id;if(!await cache('files',id))await cache('files',null,{id,blob:await api('/files/'+f.id,'GET',null,true)});files.push({...f,blob:(await cache('files',id)).blob});}\n  // Download every referenced file before replacing the active local dataset.\n  current();applying=true;applyOwner=epoch;\n  try{\n    await applyFiles(files);\n    current();\n    if(Array.isArray(data.schedules) && data.schedules.length > 0){\n      StorageManager.saveSchedules(data.schedules);\n    }\n";
    const after = "  await backupOriginal();\n  current();\n  // A device-local recording composition must survive foreground/server refresh.\n  // Only retain it within an already authenticated background session; a new\n  // login must never inherit another account's local overrides.\n  const localCompositions=[];\n  if(background){\n    const local=StorageManager.getSchedules(),database=await rawDB();\n    try{\n      const records=await new Promise((resolve,reject)=>{const request=database.transaction('schedule_audio','readonly').objectStore('schedule_audio').getAll();request.onsuccess=()=>resolve(request.result);request.onerror=()=>reject(request.error);});\n      for(const record of records){\n        const schedule=local.find(s=>String(s.id)===String(record.scheduleId));\n        if(schedule?.hasCustomAudio&&record.blob?.size)\n          localCompositions.push({schedule,file:{kind:'schedule_audio',key:String(record.scheduleId),name:record.fileName||'custom_audio.wav',blob:record.blob}});\n      }\n    }finally{database.close();}\n    current();\n  }\n  for(const f of data.files.filter(f=>f.kind!=='studio')){const id=base+'|'+f.id;if(!await cache('files',id))await cache('files',null,{id,blob:await api('/files/'+f.id,'GET',null,true)});files.push({...f,blob:(await cache('files',id)).blob});}\n  // Download every referenced file before replacing the active local dataset.\n  current();applying=true;applyOwner=epoch;\n  try{\n    // Explicit server audio for the same ID remains authoritative. Otherwise\n    // preserve the saved local composition instead of clearing it as stale.\n    const sharedAudioIds=new Set(files.filter(f=>f.kind==='schedule_audio').map(f=>String(f.key)));\n    const retained=localCompositions.filter(item=>!sharedAudioIds.has(String(item.schedule.id)));\n    await applyFiles([...files,...retained.map(item=>item.file)]);\n    current();\n    if(data.schedules.length>0||retained.length){\n      const next=data.schedules.length?[...data.schedules]:StorageManager.getSchedules();\n      for(const item of retained){\n        const index=next.findIndex(s=>String(s.id)===String(item.schedule.id));\n        if(index>=0)next[index]={...next[index],hasCustomAudio:true,customAudioName:item.file.name};\n        else next.push({...item.schedule,hasCustomAudio:true,customAudioName:item.file.name});\n      }\n      StorageManager.saveSchedules(next);\n    }\n";
    if (!source.includes(before)) throw Error('Cannot locate account audio synchronization');
    source = source.replace(before, after);
  } else {
    // Update previously patched R5 condition so both recorded and merged audio survive refresh.
    source = source.replace(
      "if(schedule?.hasCustomAudio&&record.blob?.size&&record.fileName?.startsWith('ghep-'))",
      "if(schedule?.hasCustomAudio&&record.blob?.size)"
    );
    source = source.replace(
      "localCompositions.push({schedule,file:{kind:'schedule_audio',key:String(record.scheduleId),name:record.fileName,blob:record.blob}});",
      "localCompositions.push({schedule,file:{kind:'schedule_audio',key:String(record.scheduleId),name:record.fileName||'custom_audio.wav',blob:record.blob}});"
    );
  }

  source = source.replace(/version:'1\.[\d.]+'/g, "version:'1.4.17'");
  fs.writeFileSync(file, source);
};
