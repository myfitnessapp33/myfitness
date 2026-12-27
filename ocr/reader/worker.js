/* My Fitness: the text reader for "Scan label" in the web app. Runs on the phone, in its own thread, offline after the first scan.
   PaddleOCR's small PP-OCRv6 models (Apache-2.0; only the Latin letters kept, stored in half precision) on ONNX Runtime Web (MIT).
   Message in: { id, bmp: ImageBitmap } -> out: { id, lines: [{ t, p: [x, y of the four corners, from the top left of the text, clockwise] }] } */
importScripts("ort.wasm.min.js");
var CHARS = ["", "!", "\"", "#", "$", "%", "&", "'", "(", ")", "*", "+", ",", "-", ".", "/", ":", ";", "<", "=", ">", "?", "@", "[", "\\", "]", "^", "_", "`", "{", "|", "}", "~", "0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L", "M", "N", "O", "P", "Q", "R", "S", "T", "U", "V", "W", "X", "Y", "Z", "a", "b", "c", "d", "e", "f", "g", "h", "i", "j", "k", "l", "m", "n", "o", "p", "q", "r", "s", "t", "u", "v", "w", "x", "y", "z", "°", "±", "·", "¼", "½", "À", "Á", "Â", "Ã", "Ä", "Å", "Æ", "Ç", "È", "É", "Ê", "Ë", "Ì", "Í", "Î", "Ï", "Ð", "Ñ", "Ò", "Ó", "Ô", "Õ", "Ö", "×", "Ø", "Ù", "Ú", "Û", "Ü", "Ý", "Þ", "ß", "à", "á", "â", "ã", "ä", "å", "æ", "ç", "è", "é", "ê", "ë", "ì", "í", "î", "ï", "ð", "ñ", "ò", "ó", "ô", "õ", "ö", "÷", "ø", "ù", "ú", "û", "ü", "ý", "þ", "ÿ", "Ā", "ā", "Ă", "ă", "Ą", "ą", "Ć", "ć", "Ĉ", "ĉ", "Ċ", "ċ", "Č", "č", "Ď", "ď", "Đ", "đ", "Ē", "ē", "Ĕ", "ĕ", "Ė", "ė", "Ę", "ę", "Ě", "ě", "Ĝ", "ĝ", "Ğ", "ğ", "Ġ", "ġ", "Ģ", "ģ", "Ĥ", "ĥ", "Ħ", "ħ", "Ĩ", "ĩ", "Ī", "ī", "Ĭ", "ĭ", "Į", "į", "İ", "ı", "Ĳ", "ĳ", "Ĵ", "ĵ", "Ķ", "ķ", "ĸ", "Ĺ", "ĺ", "Ļ", "ļ", "Ľ", "ľ", "Ŀ", "ŀ", "Ł", "ł", "Ń", "ń", "Ņ", "ņ", "Ň", "ň", "ŉ", "Ŋ", "ŋ", "Ō", "ō", "Ŏ", "ŏ", "Ő", "ő", "Œ", "œ", "Ŕ", "ŕ", "Ŗ", "ŗ", "Ř", "ř", "Ś", "ś", "Ŝ", "ŝ", "Ş", "ş", "Š", "š", "Ţ", "ţ", "Ť", "ť", "Ŧ", "ŧ", "Ũ", "ũ", "Ū", "ū", "Ŭ", "ŭ", "Ů", "ů", "Ű", "ű", "Ų", "ų", "Ŵ", "ŵ", "Ŷ", "ŷ", "Ÿ", "Ź", "ź", "Ż", "ż", "Ž", "ž", "ſ", "–", "—", "’", "•", "‰", "€", "≤", "≥", " "];
ort.env.wasm.numThreads = 1;   /* more threads need special server headers, which GitHub Pages can't send */
ort.env.wasm.wasmPaths = new URL("./", self.location.href).href;
var ready = null;
function load() {
  if (!ready) {
    var opt = { executionProviders: ["wasm"], graphOptimizationLevel: "all" };
    ready = ort.InferenceSession.create("det.onnx", opt).then(function (det) {
      return ort.InferenceSession.create("rec.onnx", opt).then(function (rec) { return { det: det, rec: rec }; });
    });
    ready.catch(function () { ready = null; });
  }
  return ready;
}
function canvas(w, h) { var c = new OffscreenCanvas(w, h); return { c: c, x: c.getContext("2d", { willReadFrequently: true }) }; }
/* pixels -> the numbers the models expect: blue, green, red, each from -1 to 1 */
function tensor(ctx, w, h) {
  var d = ctx.getImageData(0, 0, w, h).data, n = w * h, f = new Float32Array(n * 3);
  for (var i = 0; i < n; i++) { f[i] = d[i * 4 + 2] / 127.5 - 1; f[i + n] = d[i * 4 + 1] / 127.5 - 1; f[i + 2 * n] = d[i * 4] / 127.5 - 1; }
  return new ort.Tensor("float32", f, [1, 3, h, w]);
}
function hull(pts) {
  pts.sort(function (a, b) { return a[0] - b[0] || a[1] - b[1]; });
  function half(P) {
    var h = [];
    P.forEach(function (p) {
      while (h.length > 1) { var a = h[h.length - 2], b = h[h.length - 1]; if ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) > 0) break; h.pop(); }
      h.push(p);
    });
    h.pop(); return h;
  }
  return half(pts).concat(half(pts.slice().reverse()));
}
/* smallest rectangle around the points, grown by d on every side */
function rect(pts, grow) {
  var H = hull(pts), best = null;
  for (var i = 0; i < H.length; i++) {
    var a = H[i], b = H[(i + 1) % H.length], l = Math.hypot(b[0] - a[0], b[1] - a[1]); if (!l) continue;
    var ux = (b[0] - a[0]) / l, uy = (b[1] - a[1]) / l, u0 = 1e9, u1 = -1e9, v0 = 1e9, v1 = -1e9;
    H.forEach(function (p) { var u = p[0] * ux + p[1] * uy, v = -p[0] * uy + p[1] * ux; u0 = Math.min(u0, u); u1 = Math.max(u1, u); v0 = Math.min(v0, v); v1 = Math.max(v1, v); });
    var A = (u1 - u0) * (v1 - v0); if (!best || A < best.A) best = { A: A, ux: ux, uy: uy, u0: u0, u1: u1, v0: v0, v1: v1 };
  }
  if (!best) return null;
  var w = best.u1 - best.u0, h = best.v1 - best.v0; if (Math.min(w, h) < 2) return null;
  var d = w * h * grow / (2 * (w + h));
  best.u0 -= d; best.u1 += d; best.v0 -= d; best.v1 += d;
  var P = [[best.u0, best.v0], [best.u1, best.v0], [best.u1, best.v1], [best.u0, best.v1]].map(function (q) { return [q[0] * best.ux - q[1] * best.uy, q[0] * best.uy + q[1] * best.ux]; });
  /* start at the top left, clockwise */
  P.sort(function (p, q) { return p[0] - q[0]; });
  var L = P.slice(0, 2).sort(function (p, q) { return p[1] - q[1]; }), R = P.slice(2).sort(function (p, q) { return p[1] - q[1]; });
  return [L[0], R[0], R[1], L[1]];
}
/* where the text is: a map of how likely each point is text -> connected areas -> rectangles */
function detect(S, bmp) {
  var k = Math.min(1, 1280 / Math.max(bmp.width, bmp.height)), W = Math.max(32, Math.round(bmp.width * k / 32) * 32), H = Math.max(32, Math.round(bmp.height * k / 32) * 32);
  var c = canvas(W, H); c.x.imageSmoothingQuality = "high"; c.x.drawImage(bmp, 0, 0, W, H);
  return S.det.run({ x: tensor(c.x, W, H) }).then(function (o) {
    var m = o[S.det.outputNames[0]].data, on = new Uint8Array(W * H), seen = new Uint8Array(W * H), out = [], i, x, y;
    for (y = 0; y < H; y++) for (x = 0; x < W; x++) if (m[y * W + x] > 0.3) { on[y * W + x] = 1; if (x + 1 < W) on[y * W + x + 1] = 1; if (y + 1 < H) { on[(y + 1) * W + x] = 1; if (x + 1 < W) on[(y + 1) * W + x + 1] = 1; } }
    for (i = 0; i < W * H; i++) {
      if (!on[i] || seen[i]) continue;
      var st = [i], pts = [], sum = 0, cnt = 0; seen[i] = 1;
      while (st.length) {
        var q = st.pop(); x = q % W; y = (q - x) / W; sum += m[q]; cnt++;
        var edge = false;
        for (var dy = -1; dy < 2; dy++) for (var dx = -1; dx < 2; dx++) {
          var X = x + dx, Y = y + dy, z = Y * W + X;
          if (X < 0 || Y < 0 || X >= W || Y >= H || !on[z]) { edge = true; continue; }
          if (!seen[z]) { seen[z] = 1; st.push(z); }
        }
        if (edge) pts.push([x, y]);
      }
      if (cnt < 12 || sum / cnt < 0.45) continue;
      var r = rect(pts, 1.6); if (r) out.push(r.map(function (p) { return [p[0] * bmp.width / W, p[1] * bmp.height / H]; }));
    }
    return out;
  });
}
/* one piece of text: cut out, turned level, 48 high -> letters */
function read(S, bmp, r) {
  var w = Math.hypot(r[1][0] - r[0][0], r[1][1] - r[0][1]), h = Math.hypot(r[3][0] - r[0][0], r[3][1] - r[0][1]); if (w < 2 || h < 2) return null;
  var W = Math.max(48, Math.min(2400, Math.ceil(48 * w / h))), sx = Math.min(W, 48 * w / h) / w, sy = 48 / h, a = Math.atan2(r[1][1] - r[0][1], r[1][0] - r[0][0]);
  var c = canvas(W, 48); c.x.fillStyle = "rgb(127,127,127)"; c.x.fillRect(0, 0, W, 48); c.x.imageSmoothingQuality = "high";
  c.x.scale(sx, sy); c.x.rotate(-a); c.x.translate(-r[0][0], -r[0][1]); c.x.drawImage(bmp, 0, 0);
  return S.rec.run({ x: tensor(c.x, W, 48) }).then(function (o) {
    var t = o[S.rec.outputNames[0]], T = t.dims[1], N = t.dims[2], d = t.data, last = 0, s = "", sum = 0, cnt = 0;
    for (var i = 0; i < T; i++) {
      var b = 0; for (var j = 1; j < N; j++) if (d[i * N + j] > d[i * N + b]) b = j;
      if (b && b !== last) { s += CHARS[b]; sum += d[i * N + b]; cnt++; }
      last = b;
    }
    return { t: s.trim(), c: cnt ? sum / cnt : 0 };
  });
}
function readAll(S, bmp) {
  return detect(S, bmp).then(function (R) {
    /* a photo turned on its side: most pieces are taller than wide */
    var tall = R.filter(function (r) { return Math.hypot(r[3][0] - r[0][0], r[3][1] - r[0][1]) > 1.5 * Math.hypot(r[1][0] - r[0][0], r[1][1] - r[0][1]); }).length;
    if (R.length > 3 && tall > R.length / 2) return { side: true, n: R.length };
    var out = [], p = Promise.resolve();
    R.forEach(function (r) { p = p.then(function () { return read(S, bmp, r); }).then(function (o) { if (o && o.t && o.c > 0.5) out.push({ t: o.t, c: o.c, p: [].concat.apply([], r) }); }); });
    return p.then(function () { return { lines: out }; });
  });
}
function turn(bmp, q) {
  var c = canvas(bmp.height, bmp.width); c.x.translate(bmp.height / 2, bmp.width / 2); c.x.rotate(q * Math.PI / 2); c.x.drawImage(bmp, -bmp.width / 2, -bmp.height / 2);
  return c.c.transferToImageBitmap();
}
function sure(l) { return l.reduce(function (s, o) { return s + (o.c - 0.5) * o.t.length; }, 0); }
self.onmessage = function (e) {
  var id = e.data.id, bmp = e.data.bmp;
  load().then(function (S) {
    return readAll(S, bmp).then(function (o) {
      if (!o.side) return o.lines;
      /* try both ways up and keep the one that reads best */
      return readAll(S, turn(bmp, 1)).then(function (a) { return readAll(S, turn(bmp, 3)).then(function (b) { a = a.lines || []; b = b.lines || []; return sure(a) >= sure(b) ? a : b; }); });
    });
  }).then(function (lines) { self.postMessage({ id: id, lines: lines.map(function (l) { return { t: l.t, p: l.p }; }) }); }, function (err) { self.postMessage({ id: id, error: String(err && err.message || err) }); });
};
