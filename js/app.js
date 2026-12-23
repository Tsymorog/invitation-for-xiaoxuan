/* Private Dinner Invitation — interaction & audio
   No dependencies, no build step. */
(function () {
  "use strict";

  var root = document.documentElement;
  var envelopeStage = document.getElementById("envelopeStage");
  var envelopeImage = document.getElementById("envelopeImage");
  var sealButton = document.getElementById("sealButton");
  var invitationStage = document.getElementById("invitationStage");
  var audio = document.getElementById("bgMusic");
  var musicControl = document.getElementById("musicControl");
  var toast = document.getElementById("toast");
  var liveStatus = document.getElementById("liveStatus");

  var PHASE = { SEALED: "sealed", UNSEALING: "unsealing", OPEN: "open" };
  var MUSIC_ERROR_MESSAGE = "音乐暂时无法播放，可轻触音乐按钮重试";
  // Normal level tuned to the supplied, quieter piano master (decoded peak ~0.79).
  var TARGET_GAIN = 0.9;
  var LEGACY_VOLUME = 0.66;
  var OPEN_FADE_IN = 3.4;
  var RESUME_FADE_IN = 0.9;
  var PAUSE_FADE_OUT = 0.45;
  var ERROR_RETRY_FADE_IN = 1.5;

  var phase = PHASE.SEALED;
  var revealed = false;
  var pendingMusicError = false;
  var settleTimer = 0;
  var toastTimer = 0;

  var music = {
    state: "idle",
    token: 0,
    ctx: null,
    gain: null,
    source: null,
    useGraph: null,
    pauseTimer: 0,
    legacyFrame: 0
  };

  var MUSIC_LABELS = {
    idle: "播放背景音乐",
    playing: "暂停背景音乐",
    pausing: "继续播放背景音乐",
    paused: "继续播放背景音乐",
    error: "重试播放背景音乐"
  };

  function readMilliseconds(property, fallback) {
    var raw = window.getComputedStyle(root).getPropertyValue(property);
    var value = parseFloat(raw);
    return isFinite(value) && value > 0 ? value : fallback;
  }

  function setPhase(next) {
    phase = next;
    root.setAttribute("data-phase", next);
  }

  /* --------------------------------------------------------
     Initial reveal: wait for the envelope image and the two
     self-hosted fonts, then fade the still life in gently.
     -------------------------------------------------------- */
  function envelopeImageIsReady() {
    if (envelopeImage.complete) return Promise.resolve();
    return new Promise(function (resolve) {
      envelopeImage.addEventListener("load", resolve, { once: true });
      envelopeImage.addEventListener("error", resolve, { once: true });
    });
  }

  function revealEnvelope() {
    if (revealed) return;
    revealed = true;
    window.requestAnimationFrame(function () {
      root.classList.add("is-ready");
      sealButton.disabled = false;
      liveStatus.textContent = "邀约已备，请轻触火漆印章开启。";
    });
  }

  function prepareReveal() {
    var fontsReady = Promise.resolve();
    if (document.fonts && document.fonts.ready) {
      fontsReady = document.fonts.ready.catch(function () { return undefined; });
    }
    Promise.all([envelopeImageIsReady(), fontsReady]).then(revealEnvelope, revealEnvelope);
    // Never leave the still life hidden behind a stalled font or image request.
    window.setTimeout(revealEnvelope, 2600);
  }

  /* --------------------------------------------------------
     Sealed → unsealing → open
     -------------------------------------------------------- */
  function beginOpening() {
    if (phase !== PHASE.SEALED || sealButton.disabled) return;

    setPhase(PHASE.UNSEALING);
    sealButton.disabled = true;
    root.classList.remove("is-pressing");
    envelopeStage.inert = true;
    envelopeStage.setAttribute("aria-hidden", "true");
    invitationStage.scrollTop = 0;
    liveStatus.textContent = "火漆已启，正在展开这份邀约。";

    window.clearTimeout(settleTimer);
    settleTimer = window.setTimeout(finishOpening, readMilliseconds("--t-settle", 2500));

    // Keep this call inside the click task so mobile browsers grant audio playback.
    try {
      startMusicFromBeginning(OPEN_FADE_IN);
    } catch (error) {
      failMusic(error, music.token);
    }
  }

  function finishOpening() {
    if (phase !== PHASE.UNSEALING) return;
    setPhase(PHASE.OPEN);

    envelopeStage.inert = true;
    envelopeStage.setAttribute("aria-hidden", "true");
    invitationStage.scrollTop = 0;
    try {
      invitationStage.focus({ preventScroll: true });
    } catch (error) {
      try { invitationStage.focus(); } catch (ignored) { /* no-op */ }
    }

    musicControl.removeAttribute("tabindex");
    musicControl.classList.add("is-visible");
    liveStatus.textContent = "邀请函已展开。";

    if (pendingMusicError) {
      pendingMusicError = false;
      showToast(MUSIC_ERROR_MESSAGE);
    }
  }

  function clearPress() {
    root.classList.remove("is-pressing");
  }

  sealButton.addEventListener("pointerdown", function (event) {
    if (phase !== PHASE.SEALED || sealButton.disabled) return;
    if (event.pointerType === "mouse" && event.button !== 0) return;
    root.classList.add("is-pressing");
  });
  ["pointerup", "pointercancel", "pointerleave", "blur"].forEach(function (name) {
    sealButton.addEventListener(name, clearPress);
  });
  sealButton.addEventListener("keydown", function (event) {
    if (phase !== PHASE.SEALED || sealButton.disabled) return;
    if (event.key === " " || event.key === "Enter") root.classList.add("is-pressing");
  });
  sealButton.addEventListener("keyup", clearPress);
  sealButton.addEventListener("click", function () {
    beginOpening();
  });

  /* --------------------------------------------------------
     Music: an HTMLAudioElement routed through Web Audio so
     the fade is reliable on iOS (where audio.volume is read-only).
     A plain volume fade is kept as a graceful fallback.
     -------------------------------------------------------- */
  function setupAudioGraph() {
    if (music.useGraph !== null) return music.useGraph;
    var AudioContextClass = window.AudioContext || window.webkitAudioContext;
    if (!AudioContextClass) { music.useGraph = false; return false; }
    try {
      var ctx = new AudioContextClass();
      var source = ctx.createMediaElementSource(audio);
      var gain = ctx.createGain();
      gain.gain.value = 0;
      source.connect(gain);
      gain.connect(ctx.destination);
      music.ctx = ctx;
      music.source = source;
      music.gain = gain;
      music.useGraph = true;
      audio.volume = 1;
      return true;
    } catch (error) {
      music.ctx = null;
      music.source = null;
      music.gain = null;
      music.useGraph = false;
      return false;
    }
  }

  function setMusicState(next) {
    music.state = next;
    musicControl.setAttribute("data-state", next);
    var label = MUSIC_LABELS[next] || MUSIC_LABELS.idle;
    musicControl.setAttribute("aria-label", label);
    musicControl.setAttribute("title", label);
  }

  function cancelLegacyFade() {
    if (music.legacyFrame) {
      window.cancelAnimationFrame(music.legacyFrame);
      music.legacyFrame = 0;
    }
  }

  function legacyFadeTo(target, seconds, token) {
    cancelLegacyFade();
    var startValue = audio.volume;
    var startTime = performance.now();
    var duration = Math.max(1, seconds * 1000);
    var step = function (now) {
      if (token !== music.token) return;
      var progress = Math.min(1, (now - startTime) / duration);
      var eased = progress * progress * (3 - 2 * progress);
      audio.volume = Math.max(0, Math.min(1, startValue + (target - startValue) * eased));
      if (progress < 1) {
        music.legacyFrame = window.requestAnimationFrame(step);
      } else {
        music.legacyFrame = 0;
      }
    };
    music.legacyFrame = window.requestAnimationFrame(step);
  }

  function showToast(message) {
    window.clearTimeout(toastTimer);
    toast.textContent = message;
    toast.classList.add("is-visible");
    toastTimer = window.setTimeout(function () {
      toast.classList.remove("is-visible");
    }, 7000);
  }

  function hideToast() {
    window.clearTimeout(toastTimer);
    toast.classList.remove("is-visible");
  }

  function failMusic(error, token) {
    if (typeof token === "number" && token !== music.token) return;
    music.token += 1;
    window.clearTimeout(music.pauseTimer);
    music.pauseTimer = 0;
    cancelLegacyFade();
    try {
      if (music.useGraph && music.ctx && music.gain) {
        var now = music.ctx.currentTime;
        music.gain.gain.cancelScheduledValues(now);
        music.gain.gain.setValueAtTime(0, now);
      }
    } catch (ignored) { /* no-op */ }
    try { audio.pause(); } catch (ignored) { /* no-op */ }
    if (!music.useGraph) audio.volume = 0;
    setMusicState("error");

    if (phase === PHASE.OPEN) {
      showToast(MUSIC_ERROR_MESSAGE);
    } else {
      pendingMusicError = true;
    }
  }

  function startMusicFromBeginning(fadeSeconds) {
    hideToast();
    pendingMusicError = false;
    window.clearTimeout(music.pauseTimer);
    music.pauseTimer = 0;
    cancelLegacyFade();
    var token = ++music.token;
    var useGraph = setupAudioGraph();

    // If an earlier load failed, give the element one fresh chance on this gesture.
    if (audio.error) {
      try { audio.load(); } catch (ignored) { /* no-op */ }
    }
    try {
      audio.pause();
      audio.currentTime = 0;
    } catch (ignored) { /* seeking before metadata is harmless to skip */ }

    var playPromise;
    try {
      playPromise = audio.play();
    } catch (error) {
      failMusic(error, token);
      return;
    }

    if (useGraph) {
      try {
        var ctx = music.ctx;
        var gainParam = music.gain.gain;
        var now = ctx.currentTime;
        gainParam.cancelScheduledValues(now);
        gainParam.setValueAtTime(0, now);
        gainParam.linearRampToValueAtTime(TARGET_GAIN, now + fadeSeconds);
        var resumed = ctx.resume();
        if (resumed && typeof resumed.catch === "function") {
          resumed.catch(function (error) {
            if (token === music.token) failMusic(error, token);
          });
        }
      } catch (error) {
        failMusic(error, token);
        return;
      }
    } else {
      audio.volume = 0;
      legacyFadeTo(LEGACY_VOLUME, fadeSeconds, token);
    }

    setMusicState("playing");
    if (playPromise && typeof playPromise.catch === "function") {
      playPromise.catch(function (error) {
        if (token === music.token) failMusic(error, token);
      });
    }
  }

  function pauseMusic() {
    if (music.state !== "playing") return;
    var token = ++music.token;
    window.clearTimeout(music.pauseTimer);
    cancelLegacyFade();
    setMusicState("pausing");

    if (music.useGraph && music.ctx && music.gain) {
      try {
        var gainParam = music.gain.gain;
        var now = music.ctx.currentTime;
        var current = gainParam.value;
        gainParam.cancelScheduledValues(now);
        gainParam.setValueAtTime(current, now);
        gainParam.linearRampToValueAtTime(0, now + PAUSE_FADE_OUT);
      } catch (error) { /* the pause below still completes the action */ }
    } else {
      legacyFadeTo(0, PAUSE_FADE_OUT, token);
    }

    music.pauseTimer = window.setTimeout(function () {
      music.pauseTimer = 0;
      if (token !== music.token) return;
      try { audio.pause(); } catch (ignored) { /* no-op */ }
      if (music.useGraph && music.ctx && music.gain) {
        try {
          var when = music.ctx.currentTime;
          music.gain.gain.cancelScheduledValues(when);
          music.gain.gain.setValueAtTime(0, when);
        } catch (ignored) { /* no-op */ }
      }
      setMusicState("paused");
    }, Math.round(PAUSE_FADE_OUT * 1000) + 70);
  }

  function resumeMusic(fadeSeconds) {
    if (music.state !== "paused" && music.state !== "pausing") return;
    window.clearTimeout(music.pauseTimer);
    music.pauseTimer = 0;
    cancelLegacyFade();
    var token = ++music.token;

    var playPromise;
    try {
      playPromise = audio.play();
    } catch (error) {
      failMusic(error, token);
      return;
    }

    if (music.useGraph && music.ctx && music.gain) {
      try {
        var ctx = music.ctx;
        var gainParam = music.gain.gain;
        var now = ctx.currentTime;
        var current = gainParam.value;
        gainParam.cancelScheduledValues(now);
        gainParam.setValueAtTime(current, now);
        gainParam.linearRampToValueAtTime(TARGET_GAIN, now + fadeSeconds);
        var resumed = ctx.resume();
        if (resumed && typeof resumed.catch === "function") {
          resumed.catch(function (error) {
            if (token === music.token) failMusic(error, token);
          });
        }
      } catch (error) {
        failMusic(error, token);
        return;
      }
    } else {
      legacyFadeTo(LEGACY_VOLUME, fadeSeconds, token);
    }

    setMusicState("playing");
    if (playPromise && typeof playPromise.catch === "function") {
      playPromise.catch(function (error) {
        if (token === music.token) failMusic(error, token);
      });
    }
  }

  function toggleMusic() {
    if (phase !== PHASE.OPEN) return;

    // If the browser paused the element on its own, reflect that before toggling.
    if (music.state === "playing" && audio.paused) {
      setMusicState("paused");
    }

    if (music.state === "playing") {
      pauseMusic();
    } else if (music.state === "pausing" || music.state === "paused") {
      resumeMusic(RESUME_FADE_IN);
    } else if (music.state === "error") {
      startMusicFromBeginning(ERROR_RETRY_FADE_IN);
    } else if (music.state === "idle") {
      startMusicFromBeginning(RESUME_FADE_IN);
    }
  }

  musicControl.addEventListener("click", toggleMusic);

  audio.addEventListener("error", function () {
    if (music.state === "playing" || music.state === "pausing" || music.state === "paused") {
      failMusic(null);
    }
  });

  document.addEventListener("visibilitychange", function () {
    if (!document.hidden && phase === PHASE.OPEN && music.state === "playing") {
      if (music.useGraph && music.ctx && music.ctx.state === "suspended") {
        var resumed = music.ctx.resume();
        if (resumed && typeof resumed.catch === "function") resumed.catch(function () {});
      }
    }
  });

  setMusicState("idle");
  prepareReveal();
})();