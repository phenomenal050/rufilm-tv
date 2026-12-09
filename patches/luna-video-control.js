/*
 * HTML5 state/commands adapted from Luna Browser PopupGuard.VIDEO_BRIDGE_JS,
 * copyright (c) 2026 Nguyen Anh Luan, MIT. Full license in assets/licenses.
 * Local media state only. This script runs in each explicitly permitted frame.
 * No cross-frame DOM access, URL capture, fetch, credential access, or request rewriting.
 */
(function () {
  "use strict";
  if (window.__rfLuna399Installed || !window.RuFilmLuna399) return;
  window.__rfLuna399Installed = true;
  var bridge = window.RuFilmLuna399, selected = null, last = 0;
  var id = Math.random().toString(36).slice(2) + Date.now().toString(36);
  function best() {
    var videos = document.getElementsByTagName("video"), b = null, ba = 0;
    for (var i = 0; i < videos.length; i++) {
      var v = videos[i], r = v.getBoundingClientRect(), s = getComputedStyle(v);
      var a = Math.max(0, Math.min(r.right,innerWidth)-Math.max(r.left,0)) *
              Math.max(0, Math.min(r.bottom,innerHeight)-Math.max(r.top,0));
      if (s.display === "none" || s.visibility === "hidden" || a < 12000 || v.readyState < 1) continue;
      if (a > ba) { ba = a; b = v; }
    }
    return b;
  }
  function state(b) {
    var r = b.getBoundingClientRect();
    return [b.paused, b.currentTime || 0, isFinite(b.duration) ? b.duration : 0,
      b.readyState < 3 && !b.paused && !b.ended, !!b.error,
      r.width * r.height, b.playbackRate || 1, b.seekable.length > 0];
  }
  function report() {
    try {
      var b = best();
      selected = b;
      if (!b) return;
      var n = Date.now();
      if (n - last < 180) return;
      last = n;
      bridge.postMessage(JSON.stringify({id:id, s:state(b)}));
    } catch (_) {}
  }
  function seek(b, target) {
    if (!isFinite(target) || !isFinite(b.duration) || b.duration <= 0 || !b.seekable.length) return;
    // Respect the seekable intervals provided by the browser/player.
    target = Math.max(0, Math.min(b.duration, target));
    for (var i=0;i<b.seekable.length;i++) {
      if (target >= b.seekable.start(i) && target <= b.seekable.end(i)) {
        b.currentTime=target; return;
      }
    }
  }
  bridge.onmessage = function (event) {
    try {
      var d=JSON.parse(event.data);
      if (!d || d.id!==id || !selected || !selected.isConnected || selected!==best()) return;
      var b=selected;
      if (d.a==="toggle") {
        if (b.paused) { var p=b.play(); if(p&&p.catch)p.catch(function(){}); }
        else b.pause();
      } else if (d.a==="seek" && typeof d.v==="number" && Math.abs(d.v)<=300) {
        seek(b,b.currentTime+d.v);
      }
      setTimeout(report,220);
    } catch (_) {}
  };
  // State is not sent anywhere outside the local application.
  setInterval(report,750);
  ["play","pause","loadedmetadata","seeked","durationchange","fullscreenchange"].forEach(function(name) {
    document.addEventListener(name,report,true);
  });
})();
