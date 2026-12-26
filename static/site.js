const player = document.querySelector('.player');
if (player) {
  const video = player.querySelector('video');
  const button = player.querySelector('button');
  const show = () => button.setAttribute('aria-pressed', String(!video.paused));

  // The browser's own controls are laid out for square corners, and the phone's round ones cut them off.
  video.controls = false;
  // The button has the movie's name. VoiceOver would read it twice.
  video.setAttribute('aria-hidden', 'true');
  button.hidden = false;
  button.addEventListener('click', () => { if (video.paused) video.play().catch(show); else video.pause(); });
  video.addEventListener('play', show);
  video.addEventListener('pause', show);
  // Loading again brings the poster back.
  video.addEventListener('ended', () => { video.load(); show(); });
}

const metronome = document.querySelector('.metronome');
if (metronome) {
  const off = metronome.querySelector('input');
  // An audio element, as the movie is. Web Audio is muted by an iPhone's silent switch and held back in other ways the movie's sound is not.
  const audio = new Audio();
  audio.loop = true;
  const seconds = 120;
  let wav;

  // The app's tick at the tempo for two minutes, under the tick file's own 44-byte header. A whole number of beats, so the loop keeps time.
  const clip = (tempo) => {
    const rate = new DataView(wav).getUint32(24, true);
    const out = new Uint8Array(44 + rate * seconds * 2);
    out.set(new Uint8Array(wav, 0, 44));
    const sizes = new DataView(out.buffer);
    sizes.setUint32(4, out.length - 8, true);
    sizes.setUint32(40, out.length - 44, true);
    const tick = new Int16Array(wav, 44);
    const beats = new Int16Array(out.buffer, 44);
    for (let beat = 0; beat < (tempo * seconds) / 60; beat += 1) beats.set(tick, Math.round((beat * rate * 60) / tempo));
    return URL.createObjectURL(new Blob([out], { type: 'audio/wav' }));
  };

  const silence = () => {
    off.checked = true;
    audio.pause();
    metronome.classList.remove('playing');
  };

  off.checked = true;
  // Loaded before a tap, so the tap itself can start the sound: Safari refuses one that starts later.
  fetch(metronome.dataset.tick)
    .then((reply) => (reply.ok ? reply.arrayBuffer() : Promise.reject(new Error(reply.status))))
    .then((bytes) => {
      wav = bytes;
    })
    .catch(() => {});
  metronome.addEventListener('change', (event) => {
    const tempo = Number(event.target.value);
    audio.pause();
    metronome.classList.remove('playing');
    URL.revokeObjectURL(audio.src);
    if (!tempo) return;
    if (!wav) {
      silence();
      return;
    }
    audio.src = clip(tempo);
    metronome.style.setProperty('--beat', `${60 / tempo}s`);
    audio.play().catch(() => {
      if (audio.paused) silence();
    });
  });
  audio.addEventListener('playing', () => metronome.classList.add('playing'));
  audio.addEventListener('pause', () => {
    if (audio.paused) silence();
  });
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) silence();
  });
}
