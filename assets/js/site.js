/* Web Development I - site scripts: background network, code highlighting, Try it editors */
(function () {
  "use strict";

  /* ---------- connected dots network ---------- */
  var cv = document.getElementById("net");
  if (cv && cv.getContext) {
    var ctx = cv.getContext("2d"), pts = [], W = 0, H = 0, still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    function size() {
      var r = window.devicePixelRatio || 1;
      W = cv.clientWidth; H = cv.clientHeight; cv.width = W * r; cv.height = H * r; ctx.setTransform(r, 0, 0, r, 0, 0);
      var n = Math.min(70, Math.round(W * H / 26000)); pts = [];
      for (var i = 0; i < n; i++) pts.push({ x: Math.random() * W, y: Math.random() * H, vx: (Math.random() - .5) * .25, vy: (Math.random() - .5) * .25 });
    }
    function draw() {
      ctx.clearRect(0, 0, W, H);
      for (var i = 0; i < pts.length; i++) {
        var p = pts[i];
        if (!still) { p.x += p.vx; p.y += p.vy; if (p.x < 0 || p.x > W) p.vx *= -1; if (p.y < 0 || p.y > H) p.vy *= -1; }
        for (var j = i + 1; j < pts.length; j++) {
          var q = pts[j], dx = p.x - q.x, dy = p.y - q.y, d = dx * dx + dy * dy;
          if (d < 19000) { ctx.strokeStyle = "rgba(96,165,250," + (0.22 * (1 - d / 19000)).toFixed(3) + ")"; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.lineTo(q.x, q.y); ctx.stroke(); }
        }
        ctx.fillStyle = i % 5 === 0 ? "rgba(34,211,238,.8)" : "rgba(96,165,250,.55)";
        ctx.beginPath(); ctx.arc(p.x, p.y, i % 5 === 0 ? 1.8 : 1.2, 0, Math.PI * 2); ctx.fill();
      }
      if (!still) requestAnimationFrame(draw);
    }
    size(); draw(); window.addEventListener("resize", function () { size(); if (still) draw(); });
  }

  /* ---------- tiny highlighter for HTML / CSS / JS ---------- */
  function esc(s) { return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;"); }
  function span(c, s) { return '<span class="tk-' + c + '">' + esc(s) + "</span>"; }
  var KW = /^(var|let|const|function|if|else|return|for|while|true|false|null|new|typeof|document|alert|confirm|prompt|parseInt|parseFloat)$/;
  function hlJS(s) {
    return s.replace(/(\/\/[^\n]*|\/\*[\s\S]*?\*\/)|("(?:[^"\\\n]|\\.)*"?|'(?:[^'\\\n]|\\.)*'?|“[^”\n]*”?)|(\b\d+(?:\.\d+)?\b)|([A-Za-z_$][\w$]*)|([\s\S])/g,
      function (m, com, str, num, word, other) {
        if (com) return span("com", com); if (str) return span("str", str); if (num) return span("num", num);
        if (word) return KW.test(word) ? span("kw", word) : esc(word); return esc(other);
      });
  }
  function hlCSS(s) {
    return s.replace(/(\/\*[\s\S]*?\*\/)|([\w-]+)(\s*:)(?![^{]*\{)|(#[0-9A-Fa-f]{3,6}\b|\b\d+(?:\.\d+)?(?:px|em|vw|%|pt)?\b)|([\s\S])/g,
      function (m, com, prop, colon, num, other) {
        if (com) return span("com", com); if (prop) return span("prop", prop) + esc(colon); if (num) return span("num", num); return esc(other);
      });
  }
  function hlTag(t) {
    return t.replace(/^(<\/?)([\w!-]+)|(\s)([\w-]+)(=?)|("[^"]*"?|'[^']*'?)|(\/?>)$|([\s\S])/g,
      function (m, open, name, sp, attr, eq, str, close, other) {
        if (name) return span("tag", open + name); if (attr) return esc(sp) + span("attr", attr) + esc(eq);
        if (str) return span("str", str); if (close) return span("tag", close); return esc(other || m);
      });
  }
  function hlHTML(s) {
    var out = "", re = /(<!--[\s\S]*?(?:-->|$))|(<script\b[^>]*>)([\s\S]*?)(<\/script>|$)|(<style\b[^>]*>)([\s\S]*?)(<\/style>|$)|(<\/?[\w!][^>]*>?)|(&[#\w]+;)|([^<&]+|[<&])/gi, m;
    while ((m = re.exec(s)) !== null) {
      if (m[0] === "") { re.lastIndex++; continue; }
      if (m[1]) out += span("com", m[1]);
      else if (m[2]) out += hlTag(m[2]) + hlJS(m[3]) + (m[4] ? hlTag(m[4]) : "");
      else if (m[5]) out += hlTag(m[5]) + hlCSS(m[6]) + (m[7] ? hlTag(m[7]) : "");
      else if (m[8]) out += hlTag(m[8]);
      else if (m[9]) out += span("ent", m[9]);
      else out += esc(m[10]);
    }
    return out;
  }
  function highlight(code) {
    var t = code.trim();
    if (/^[#.\w\s,\[\]=:-]+\{/.test(t) || /^\/\*/.test(t)) return hlCSS(code);
    if (/^(var|let|const|function|\/\/)\b/.test(t)) return hlJS(code);
    return hlHTML(code);
  }
  window.WD1 = { highlight: highlight };

  document.querySelectorAll("pre.hl:not(.editor pre) code").forEach(function (c) {
    if (!c.closest(".editor")) c.innerHTML = highlight(c.textContent);
  });

  /* ---------- copy buttons ---------- */
  document.querySelectorAll(".snippet .copy").forEach(function (b) {
    b.addEventListener("click", function () {
      var txt = b.closest(".snippet").querySelector("code").textContent;
      (navigator.clipboard ? navigator.clipboard.writeText(txt) : Promise.reject()).then(function () { b.textContent = "Copied"; setTimeout(function () { b.textContent = "Copy"; }, 1400); }, function () {});
    });
  });

  /* ---------- Try it editors ---------- */
  var KEY = "wd1-tryit-code";
  function setup(box) {
    var ta = box.querySelector("textarea"), pre = box.querySelector(".editor pre"), code = pre.querySelector("code"), frame = box.querySelector("iframe");
    var original = ta.value;
    if (box.id === "playground") { try { var saved = localStorage.getItem(KEY); if (saved) { ta.value = saved; localStorage.removeItem(KEY); } } catch (e) {} }
    function paint() { code.innerHTML = highlight(ta.value) + "\n"; pre.scrollTop = ta.scrollTop; pre.scrollLeft = ta.scrollLeft; }
    function run() { frame.srcdoc = ta.value; }
    ta.addEventListener("input", paint);
    ta.addEventListener("scroll", function () { pre.scrollTop = ta.scrollTop; pre.scrollLeft = ta.scrollLeft; });
    ta.addEventListener("keydown", function (e) {
      if (e.key === "Tab") { e.preventDefault(); var s = ta.selectionStart; ta.setRangeText("  ", s, ta.selectionEnd, "end"); paint(); }
      if ((e.ctrlKey || e.metaKey) && e.key === "Enter") { e.preventDefault(); run(); }
    });
    box.querySelector(".run").addEventListener("click", run);
    box.querySelector(".reset").addEventListener("click", function () { ta.value = original; paint(); run(); });
    var open = box.querySelector(".open");
    if (open) open.addEventListener("click", function () { try { localStorage.setItem(KEY, ta.value); } catch (e) {} window.location.href = "../tryit.html"; });
    paint();
    /* run now, unless the example opens a popup box; those wait for the Run button */
    if (!/\b(alert|confirm|prompt)\s*\(/.test(ta.value)) run();
    else frame.srcdoc = '<p style="font-family:sans-serif;color:#555;padding:8px">Press &#9654; Run to see the result.</p>';
  }
  document.querySelectorAll(".tryit").forEach(setup);
})();
