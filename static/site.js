const metronome = document.querySelector('.metronome');
if (metronome) {
  const off = metronome.querySelector('input');
  let context;
  let tick;
  let beat;

  const stop = () => {
    beat?.stop();
    beat = null;
    metronome.classList.remove('playing');
  };

  const play = async (tempo) => {
    stop();
    if (!tempo) return;
    context ??= new AudioContext();
    // An iPhone's silent switch mutes Web Audio, though not a video, unless the page says this is playback.
    if (navigator.audioSession) navigator.audioSession.type = 'playback';
    context.resume();
    tick ??= fetch(metronome.dataset.tick)
      .then((reply) => (reply.ok ? reply.arrayBuffer() : Promise.reject(new Error(reply.status))))
      .then((bytes) => context.decodeAudioData(bytes));
    const sound = await tick;
    stop();
    if (Number(metronome.querySelector(':checked').value) !== tempo) return;
    // One beat of the app's tick, looped: the audio clock keeps the tempo, where a timer would drift.
    const length = Math.round((context.sampleRate * 60) / tempo);
    const buffer = context.createBuffer(1, length, context.sampleRate);
    buffer.copyToChannel(sound.getChannelData(0).subarray(0, length), 0);
    beat = new AudioBufferSourceNode(context, { buffer, loop: true });
    beat.connect(context.destination);
    beat.start();
    metronome.style.setProperty('--beat', `${60 / tempo}s`);
    metronome.classList.add('playing');
  };

  const silence = () => {
    off.checked = true;
    stop();
  };

  off.checked = true;
  metronome.addEventListener('change', (event) => {
    play(Number(event.target.value)).catch(() => {
      tick = null;
      silence();
    });
  });
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) silence();
  });
}

const modes = document.querySelector('.modes');
if (modes && matchMedia('(prefers-reduced-motion: no-preference)').matches) {
  const choices = [...modes.querySelectorAll('input')];
  let pass;
  // Once, when the picture comes into view, each mode shows in turn and it ends where it began.
  // Three changes 1.6 s apart end inside the 5 s WCAG 2.2.2 allows motion that nobody started.
  const seen = new IntersectionObserver(
    ([picture]) => {
      if (!picture.isIntersecting) return;
      seen.disconnect();
      let left = choices.length;
      pass = setInterval(() => {
        choices[(choices.findIndex((choice) => choice.checked) + 1) % choices.length].checked = true;
        left -= 1;
        if (!left) clearInterval(pass);
      }, 1600);
    },
    { threshold: 0.5 },
  );
  seen.observe(modes.querySelector('.swap'));
  modes.addEventListener('change', () => {
    seen.disconnect();
    clearInterval(pass);
  });
}
