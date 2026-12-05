import './style.css';

const $ = id => document.getElementById(id);
const state = {
  assets: [], clips: [], selectedClip: null, overlay: '', textColor: '#ffffff',
  filter: 'none', exporting: false
};
const video = $('sourceVideo'), image = $('sourceImage');
let toastTimer, audioContext, audioDestination, mediaSource;

function toast(message) {
  $('toast').textContent = message;
  $('toast').classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => $('toast').classList.remove('show'), 2600);
}

function snapshot() {
  return JSON.stringify({
    clips: state.clips.map(c => ({...c})),
    selectedClip: state.selectedClip,
    overlay: state.overlay,
    textColor: state.textColor,
    filter: state.filter
  });
}
function pushHistory() {
  const snap = snapshot();
  if (state.history[state.historyIndex] === snap) return;
  state.history = state.history.slice(0, state.historyIndex + 1);
  state.history.push(snap);
  if (state.history.length > 60) state.history.shift();
  state.historyIndex = state.history.length - 1;
  updateHistoryButtons();
}
function updateHistoryButtons() {
  $('undoBtn').disabled = state.historyIndex <= 0;
  $('redoBtn').disabled = state.historyIndex < 0 || state.historyIndex >= state.history.length - 1;
}
function restoreSnapshot(snap) {
  const data = JSON.parse(snap);
  state.clips = data.clips || [];
  state.selectedClip = data.selectedClip;
  state.overlay = data.overlay || '';
  state.textColor = data.textColor || '#ffffff';
  state.filter = data.filter || 'none';
  $('overlayText').value = state.overlay;
  $('textColor').value = state.textColor;
  $('filterSelect').value = state.filter;
  applyVisuals();
  const clip = selectedClip();
  if (clip && assetFor(clip)) selectClip(clip.id);
  else {
    state.selectedClip = null;
    stopPlayback();
    video.removeAttribute('src'); video.load();
    image.removeAttribute('src');
    video.style.display = image.style.display = 'none';
    $('emptyPreview').style.display = 'grid';
    $('clipName').textContent = 'No clip selected';
    renderTimeline(); renderAssets();
  }
  updateHistoryButtons();
}
function undo() {
  if (state.historyIndex <= 0) return;
  state.historyIndex--;
  restoreSnapshot(state.history[state.historyIndex]);
  toast('Undo');
}
function redo() {
  if (state.historyIndex >= state.history.length - 1) return;
  state.historyIndex++;
  restoreSnapshot(state.history[state.historyIndex]);
  toast('Redo');
}
function fmt(seconds) {
  if (!Number.isFinite(seconds)) seconds = 0;
  const m = Math.floor(seconds / 60), s = seconds % 60;
  return `${String(m).padStart(2,'0')}:${s.toFixed(1).padStart(4,'0')}`;
}
const assetFor = clip => state.assets.find(a => a.id === clip?.assetId);
const selectedClip = () => state.clips.find(c => c.id === state.selectedClip);
function clipDuration(c) { return Math.max(0, c.out - c.in); }
function timelineDuration() { return state.clips.reduce((sum,c) => sum + clipDuration(c), 0); }
function timelineOffset(id) {
  let offset = 0;
  for (const c of state.clips) { if (c.id === id) return offset; offset += clipDuration(c); }
  return 0;
}
function currentClipTime() {
  const c = selectedClip(); return c ? Math.max(0, video.currentTime - c.in) : 0;
}
function updateReadout() {
  const c = selectedClip();
  $('currentTime').textContent = fmt(video.currentTime);
  $('duration').textContent = c ? fmt(c.out) : '00:00.0';
  const total = timelineDuration();
  const offset = c ? timelineOffset(c.id) + currentClipTime() : 0;
  $('playhead').style.left = `${total ? Math.min(100, offset / total * 100) : 0}%`;
}
function showAsset(asset) {
  video.pause(); image.style.display = 'none'; video.style.display = 'none';
  $('emptyPreview').style.display = 'none';
  if (asset.type === 'video') {
    video.src = asset.url; video.style.display = 'block';
    video.onloadedmetadata = () => {
      $('previewResolution').textContent = `${video.videoWidth} × ${video.videoHeight}`;
      const c = selectedClip();
      if (c) video.currentTime = c.in;
      updateReadout();
    };
  } else if (asset.type === 'image') {
    image.src = asset.url; image.style.display = 'block';
    $('previewResolution').textContent = 'Still image';
  }
}
function selectClip(id) {
  const clip = state.clips.find(c => c.id === id);
  if (!clip) return;
  state.selectedClip = id;
  const asset = assetFor(clip);
  $('clipName').textContent = asset?.name || 'Missing media';
  $('trimStart').value = clip.in.toFixed(1);
  $('trimEnd').value = clip.out.toFixed(1);
  showAsset(asset);
  renderAssets(); renderTimeline(); updateReadout();
}
function addFiles(fileList) {
  [...fileList].forEach(file => {
    if (!file.type.startsWith('video/') && !file.type.startsWith('audio/') && !file.type.startsWith('image/')) return;
    const asset = { id: crypto.randomUUID(), file, url: URL.createObjectURL(file), type: file.type.split('/')[0], name: file.name, duration: 0 };
    state.assets.push(asset);
    if (asset.type === 'video' || asset.type === 'audio') {
      const probe = document.createElement('video');
      probe.preload = 'metadata'; probe.src = asset.url;
      probe.onloadedmetadata = () => {
        asset.duration = probe.duration || 0;
        if (asset.type === 'video') {
          const clip = { id: crypto.randomUUID(), assetId: asset.id, in: 0, out: asset.duration || 5 };
          state.clips.push(clip);
          if (!state.selectedClip) selectClip(clip.id);
        }
        renderAssets(); renderTimeline();
      };
    } else {
      const clip = { id: crypto.randomUUID(), assetId: asset.id, in: 0, out: 5 };
      state.clips.push(clip);
      if (!state.selectedClip) selectClip(clip.id);
    }
  });
  renderAssets(); renderTimeline();
}
function renderAssets() {
  const list = $('assetList'); list.innerHTML = '';
  if (!state.assets.length) { list.innerHTML = '<div class="empty-assets">Your imported files will appear here.</div>'; return; }
  state.assets.forEach(a => {
    const el = document.createElement('button');
    el.className = `asset-item ${assetFor(selectedClip())?.id === a.id ? 'selected' : ''}`;
    el.innerHTML = `<span class="asset-icon">${a.type === 'video' ? '▶' : a.type === 'audio' ? '♫' : '▧'}</span><span class="asset-info"><b></b><small>${a.type.toUpperCase()} ${a.duration ? '· '+fmt(a.duration) : ''}</small></span>`;
    el.querySelector('b').textContent = a.name;
    el.onclick = () => {
      const clip = state.clips.find(c => c.assetId === a.id);
      if (clip) selectClip(clip.id);
      else toast('Audio asset imported. Audio-track mixing is not included yet.');
    };
    list.appendChild(el);
  });
}
function renderTimeline() {
  const track = $('videoTrack'); track.innerHTML = '';
  if (!state.clips.length) {
    track.innerHTML = '<div class="track-empty">Import video or images to add clips</div>';
  } else {
    state.clips.forEach((clip, index) => {
      const asset = assetFor(clip);
      const el = document.createElement('button');
      el.className = `timeline-clip ${clip.id === state.selectedClip ? 'selected' : ''}`;
      el.draggable = true;
      el.style.width = `${Math.max(120, Math.min(270, clipDuration(clip) * 18))}px`;
      el.innerHTML = `<span>${asset?.type === 'image' ? '▧' : '▶'}</span><b></b><small>${fmt(clipDuration(clip))}</small>`;
      el.querySelector('b').textContent = `${index+1}. ${asset?.name || 'Media'}`;
      el.onclick = () => selectClip(clip.id);
      el.ondragstart = e => { e.dataTransfer.setData('text/plain', clip.id); e.dataTransfer.effectAllowed = 'move'; };
      el.ondragover = e => { e.preventDefault(); el.classList.add('drop-target'); };
      el.ondragleave = () => el.classList.remove('drop-target');
      el.ondrop = e => {
        e.preventDefault(); el.classList.remove('drop-target');
        const from = e.dataTransfer.getData('text/plain');
        const fromIndex = state.clips.findIndex(c => c.id === from);
        const toIndex = state.clips.findIndex(c => c.id === clip.id);
        if (fromIndex < 0 || toIndex < 0 || fromIndex === toIndex) return;
        pushHistory(); const [moved] = state.clips.splice(fromIndex,1); state.clips.splice(toIndex,0,moved);
        renderTimeline(); updateReadout();
      };
      track.appendChild(el);
    });
  }
  $('audioTrack').innerHTML = '<div class="track-empty">AUDIO · audio mixing and waveforms planned for the next engine upgrade</div>';
  updateReadout();
}
function applyVisuals() {
  video.style.filter = state.filter;
  image.style.filter = state.filter;
  $('textOverlay').textContent = state.overlay;
  $('textOverlay').style.color = state.textColor;
  $('textOverlay').style.display = state.overlay ? 'block' : 'none';
}
function stopPlayback() { video.pause(); $('playBtn').textContent = '▶'; }
function seekToClipStart(clip) {
  if (!clip) return;
  if (assetFor(clip)?.type === 'video') video.currentTime = clip.in;
  updateReadout();
}

$('mediaInput').addEventListener('change', e => addFiles(e.target.files));
document.querySelectorAll('.tool').forEach(btn => btn.addEventListener('click', () => {
  document.querySelectorAll('.tool').forEach(b => b.classList.toggle('active', b === btn));
  ['media','text','filters','audio'].forEach(p => $(`${p}Panel`).classList.toggle('hidden', p !== btn.dataset.panel));
  const titles = {media:['Media','Import clips to start editing'],text:['Text','Add a title overlay'],filters:['Filters','Adjust the look of your video'],audio:['Audio','Manage audio assets']};
  $('panelTitle').textContent = titles[btn.dataset.panel][0]; $('panelSubtitle').textContent = titles[btn.dataset.panel][1];
}));
$('playBtn').onclick = async () => {
  const c = selectedClip(); if (!c) return toast('Select a timeline clip first.');
  if (assetFor(c)?.type !== 'video') return toast('Image clips are still images. Select a video clip to play.');
  if (video.paused) {
    if (video.currentTime < c.in || video.currentTime >= c.out) video.currentTime = c.in;
    try { await video.play(); $('playBtn').textContent = 'Ⅱ'; } catch { toast('Playback could not start. Tap play again.'); }
  } else stopPlayback();
};
$('restartBtn').onclick = () => seekToClipStart(selectedClip());
$('muteBtn').onclick = () => { video.muted = !video.muted; $('muteBtn').style.opacity = video.muted ? '.45' : '1'; };
video.addEventListener('timeupdate', () => {
  const c = selectedClip();
  if (c && video.currentTime >= c.out) { stopPlayback(); video.currentTime = c.out; }
  updateReadout();
});
video.addEventListener('ended', stopPlayback);
$('applyTrimBtn').onclick = () => {
  const c = selectedClip(), start = Number($('trimStart').value), end = Number($('trimEnd').value);
  if (!c) return toast('Select a timeline clip first.');
  if (start < 0 || end <= start || end > (assetFor(c)?.duration || Infinity)) return toast('Enter a valid trim range.');
  pushHistory(); c.in = start; c.out = end; seekToClipStart(c); renderTimeline(); toast('Clip trim applied.');
};
$('applyTextBtn').onclick = () => {
  pushHistory(); state.overlay = $('overlayText').value; state.textColor = $('textColor').value;
  applyVisuals(); toast('Text overlay applied to preview and export.');
};
$('filterSelect').onchange = e => { pushHistory(); state.filter = e.target.value; applyVisuals(); };
$('splitBtn').onclick = () => {
  const c = selectedClip(); if (!c) return toast('Select a timeline clip first.');
  if (assetFor(c)?.type !== 'video') return toast('Select a video clip to split.');
  const splitAt = video.currentTime;
  if (splitAt <= c.in + .1 || splitAt >= c.out - .1) return toast('Move the playhead inside the clip before splitting.');
  const right = { id: crypto.randomUUID(), assetId: c.assetId, in: splitAt, out: c.out };
  c.out = splitAt;
  state.clips.splice(state.clips.findIndex(x => x.id === c.id)+1, 0, right);
  renderTimeline(); selectClip(right.id); toast('Clip split into two timeline segments.');
};
$('removeBtn').onclick = () => {
  const c = selectedClip(); if (!c) return toast('Select a clip first.');
  const index = state.clips.findIndex(x => x.id === c.id);
  state.clips.splice(index,1); state.selectedClip = null; stopPlayback();
  video.removeAttribute('src'); video.load(); image.removeAttribute('src');
  video.style.display = image.style.display = 'none'; $('emptyPreview').style.display = 'grid';
  $('clipName').textContent = 'No clip selected';
  const next = state.clips[Math.min(index, state.clips.length-1)] || state.clips[index-1];
  if (next) selectClip(next.id); else { renderAssets(); renderTimeline(); }
  toast('Timeline clip removed.');
};
$('newProjectBtn').onclick = () => {
  if (!confirm('Start a new project? Imported media and timeline clips will be removed from this session.')) return;
  state.assets.forEach(a => URL.revokeObjectURL(a.url));
  pushHistory(); state.assets = []; state.clips = []; state.selectedClip = null; state.overlay = '';
  stopPlayback(); video.removeAttribute('src'); video.load(); image.removeAttribute('src');
  video.style.display = image.style.display = 'none'; $('emptyPreview').style.display = 'grid';
  $('textOverlay').style.display = 'none'; renderAssets(); renderTimeline();
  state.history=[];state.historyIndex=-1;pushHistory(); toast('New project created.');
};
$('saveProjectBtn').onclick = () => {
  const data = {
    app: 'CutCut Video Editor', version: 3, overlay: state.overlay, textColor: state.textColor,
    filter: state.filter, selectedClip: state.selectedClip,
    assets: state.assets.map(a => ({name:a.name,type:a.type,duration:a.duration})),
    clips: state.clips.map(c => ({id:c.id, assetName:assetFor(c)?.name, in:c.in, out:c.out}))
  };
  const blob = new Blob([JSON.stringify(data,null,2)], {type:'application/json'});
  const url = URL.createObjectURL(blob), link = document.createElement('a');
  link.href = url; link.download = 'cutcut-project-v3.json'; link.click(); setTimeout(()=>URL.revokeObjectURL(url),1000);
  toast('Project saved. Use Open to relink its original media files.');
};
$('openProjectBtn').onclick = () => $('projectInput').click();
$('projectInput').onchange = async e => {
  const file = e.target.files?.[0]; if (!file) return;
  try {
    const data = JSON.parse(await file.text());
    if (data.app !== 'CutCut Video Editor' || !Array.isArray(data.clips)) throw new Error('Invalid CutCut project file');
    state.pendingProject = data;
    $('relinkInput').click();
  } catch (err) { toast(err.message || 'Could not open project file.'); }
  e.target.value = '';
};
$('relinkInput').onchange = e => {
  const files = [...(e.target.files || [])];
  const data = state.pendingProject; state.pendingProject = null;
  if (!data) return;
  if (!files.length) { toast('No media selected. Project was not opened.'); return; }
  state.assets.forEach(a => URL.revokeObjectURL(a.url));
  state.assets = []; state.clips = []; state.selectedClip = null;
  const byName = new Map();
  files.forEach(file => {
    const type = file.type.split('/')[0];
    const asset = {id:crypto.randomUUID(),file,url:URL.createObjectURL(file),type,name:file.name,duration:0};
    state.assets.push(asset); byName.set(file.name,asset);
  });
  const pending = data.clips.slice();
  let probes = 0;
  state.assets.forEach(asset => {
    if (asset.type === 'video' || asset.type === 'audio') {
      probes++;
      const probe = document.createElement('video'); probe.preload='metadata'; probe.src=asset.url;
      probe.onloadedmetadata = () => {
        asset.duration = probe.duration || 0;
        if (--probes === 0) finishRestore();
      };
      probe.onerror = () => { if (--probes === 0) finishRestore(); };
    } else asset.duration = 5;
  });
  function finishRestore() {
    const missing = [];
    pending.forEach(saved => {
      const asset = byName.get(saved.assetName);
      if (!asset) { missing.push(saved.assetName); return; }
      state.clips.push({id:crypto.randomUUID(),assetId:asset.id,in:Number(saved.in)||0,out:Number(saved.out)||asset.duration||5});
    });
    state.overlay = data.overlay || ''; state.textColor = data.textColor || '#ffffff'; state.filter = data.filter || 'none';
    $('overlayText').value=state.overlay; $('textColor').value=state.textColor; $('filterSelect').value=state.filter;
    applyVisuals(); renderAssets(); renderTimeline();
    if (state.clips.length) selectClip(state.clips[0].id);
    state.history=[];state.historyIndex=-1;pushHistory();
    toast(missing.length ? `Project opened. Missing media: ${missing.join(', ')}` : 'Project opened successfully.');
  }
  if (probes === 0) finishRestore();
  e.target.value = '';
};
$('undoBtn').onclick = undo;
$('redoBtn').onclick = redo;
document.addEventListener('keydown', e => {
  const tag = document.activeElement?.tagName;
  const typing = ['INPUT','TEXTAREA','SELECT'].includes(tag);
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase()==='z' && !typing) { e.preventDefault(); undo(); }
  else if ((e.ctrlKey || e.metaKey) && (e.key.toLowerCase()==='y' || (e.shiftKey && e.key.toLowerCase()==='z')) && !typing) { e.preventDefault(); redo(); }
  else if (e.key===' ' && !typing) { e.preventDefault(); $('playBtn').click(); }
  else if ((e.key==='Delete' || e.key==='Backspace') && !typing) { e.preventDefault(); $('removeBtn').click(); }
});
$('exportBtn').onclick = () => {
  if (!state.clips.length) return toast('Add at least one clip to the timeline first.');
  $('exportModal').classList.remove('hidden');
};
$('closeExport').onclick = () => $('exportModal').classList.add('hidden');

function waitEvent(target, event, timeout=10000) {
  return new Promise((resolve,reject) => {
    const timer=setTimeout(()=>{cleanup();reject(new Error(`${event} timed out`));},timeout);
    const ok=()=>{cleanup();resolve();}, bad=()=>{cleanup();reject(new Error('Media could not be decoded'));};
    function cleanup(){clearTimeout(timer);target.removeEventListener(event,ok);target.removeEventListener('error',bad);}
    target.addEventListener(event,ok,{once:true}); target.addEventListener('error',bad,{once:true});
  });
}
$('startExport').onclick = async () => {
  if (state.exporting) return;
  if (!state.clips.length) return toast('Timeline is empty.');
  if (!window.MediaRecorder || !HTMLCanvasElement.prototype.captureStream) return toast('Use a recent Chrome or Edge browser for export.');
  state.exporting = true; $('startExport').disabled = true; $('exportProgress').classList.remove('hidden');
  stopPlayback();
  const firstVideoAsset = state.clips.map(assetFor).find(a=>a?.type==='video');
  if (!firstVideoAsset) { state.exporting=false; $('startExport').disabled=false; return toast('Add at least one video clip to export.'); }
  const probe = document.createElement('video'); probe.preload='metadata'; probe.src=firstVideoAsset.url;
  try { await waitEvent(probe,'loadedmetadata'); } catch { state.exporting=false; $('startExport').disabled=false; return toast('Could not read video dimensions.'); }
  const width = Number($('exportQuality').value), ratio = probe.videoWidth / probe.videoHeight || 16/9;
  const height = Math.max(2,Math.round(width/ratio/2)*2);
  const canvas=document.createElement('canvas'); canvas.width=width; canvas.height=height;
  const ctx=canvas.getContext('2d'); const canvasStream=canvas.captureStream(30);
  try {
    if (!audioContext) {
      audioContext = new AudioContext();
      mediaSource = audioContext.createMediaElementSource(video);
      audioDestination = audioContext.createMediaStreamDestination();
      mediaSource.connect(audioDestination); mediaSource.connect(audioContext.destination);
    }
    await audioContext.resume();
  } catch {}
  const audioTracks = audioDestination?.stream.getAudioTracks() || [];
  const stream = new MediaStream([...canvasStream.getVideoTracks(), ...audioTracks]);
  const mime = MediaRecorder.isTypeSupported('video/webm;codecs=vp9,opus') ? 'video/webm;codecs=vp9,opus' : 'video/webm';
  const recorder = new MediaRecorder(stream,{mimeType:mime,videoBitsPerSecond:width>=3840?18000000:width>=1920?8000000:4500000});
  const chunks=[]; recorder.ondataavailable=e=>{if(e.data.size)chunks.push(e.data);};
  const clips = state.clips.map(c=>({...c,asset:assetFor(c)}));
  const total = clips.reduce((s,c)=>s+clipDuration(c),0);
  let rendered=0, raf=0, cancelled=false;
  function drawFrame() {
    ctx.fillStyle='#000'; ctx.fillRect(0,0,width,height);
    if (video.readyState>=2 && video.videoWidth) {
      ctx.save(); ctx.filter=state.filter==='none'?'none':state.filter;
      const scale=Math.min(width/video.videoWidth,height/video.videoHeight);
      const dw=video.videoWidth*scale,dh=video.videoHeight*scale;
      ctx.drawImage(video,(width-dw)/2,(height-dh)/2,dw,dh);ctx.restore();
    }
    if(state.overlay){
      const fs=Math.max(28,Math.round(width*.045));ctx.font=`700 ${fs}px Arial`;ctx.textAlign='center';ctx.textBaseline='bottom';
      ctx.lineWidth=Math.max(2,fs/12);ctx.strokeStyle='rgba(0,0,0,.8)';ctx.fillStyle=state.textColor;
      ctx.strokeText(state.overlay,width/2,height*.9,width*.85);ctx.fillText(state.overlay,width/2,height*.9,width*.85);
    }
  }
  async function renderSequence() {
    try {
      drawFrame();
      for (let i=0;i<clips.length;i++) {
        const c=clips[i];
        if(c.asset.type==='image'){
          const img=new Image(); img.src=c.asset.url; await img.decode();
          const start=performance.now(), duration=clipDuration(c)*1000;
          while(performance.now()-start<duration){
            ctx.fillStyle='#000';ctx.fillRect(0,0,width,height);
            const scale=Math.min(width/img.naturalWidth,height/img.naturalHeight);
            const dw=img.naturalWidth*scale,dh=img.naturalHeight*scale;
            ctx.save();ctx.filter=state.filter==='none'?'none':state.filter;ctx.drawImage(img,(width-dw)/2,(height-dh)/2,dw,dh);ctx.restore();
            if(state.overlay){const fs=Math.max(28,Math.round(width*.045));ctx.font=`700 ${fs}px Arial`;ctx.textAlign='center';ctx.textBaseline='bottom';ctx.fillStyle=state.textColor;ctx.fillText(state.overlay,width/2,height*.9,width*.85);}
            rendered=(rendered+(1/30)); $('progressFill').style.width=`${Math.min(99,rendered/total*100)}%`;
            $('progressText').textContent=`Rendering clip ${i+1} of ${clips.length}`;
            await new Promise(r=>setTimeout(r,33));
          }
        } else {
          video.pause(); video.src=c.asset.url; video.load();
          await waitEvent(video,'loadedmetadata');
          await new Promise((resolve,reject)=>{
            if(video.readyState>=2) return resolve();
            video.addEventListener('canplay',resolve,{once:true});video.addEventListener('error',reject,{once:true});
          });
          video.currentTime=c.in;
          await new Promise(resolve=>{const f=()=>resolve();video.addEventListener('seeked',f,{once:true});setTimeout(resolve,700);});
          await video.play();
          while(video.currentTime < c.out && !video.ended){
            drawFrame();
            rendered=Math.min(total,rendered+1/30);
            $('progressFill').style.width=`${Math.min(99,rendered/total*100)}%`;
            $('progressText').textContent=`Rendering clip ${i+1} of ${clips.length}`;
            await new Promise(r=>setTimeout(r,33));
          }
          video.pause();
        }
      }
      recorder.stop();
    } catch(err) {
      console.error(err);
      if(recorder.state!=='inactive') recorder.stop();
      toast('Export stopped: '+(err.message||'render error'));
    }
  }
  recorder.onstop=()=>{
    cancelAnimationFrame(raf);canvasStream.getTracks().forEach(t=>t.stop());
    const blob=new Blob(chunks,{type:'video/webm'}),url=URL.createObjectURL(blob);
    const link=document.createElement('a');link.href=url;link.download='cutcut-export.webm';link.click();
    setTimeout(()=>URL.revokeObjectURL(url),15000);
    $('progressFill').style.width='100%';$('progressText').textContent='Export complete';
    $('startExport').disabled=false;$('startExport').textContent='Export again';state.exporting=false;
    toast('Timeline exported as WebM.');
    const c=selectedClip();if(c)selectClip(c.id);
  };
  recorder.start(250);
  await renderSequence();
};
document.addEventListener('dragover',e=>e.preventDefault());
document.addEventListener('drop',e=>{e.preventDefault();if(e.dataTransfer.files.length)addFiles(e.dataTransfer.files);});
applyVisuals();

state.history=[]; state.historyIndex=-1; pushHistory();
