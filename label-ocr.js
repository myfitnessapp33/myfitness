/* My Fitness: read a nutrition label from a photo ON THE PHONE (free, offline, the photo never leaves the device).
   Uses Tesseract.js (Apache-2.0), self-hosted in ocr/. Loaded only when you first scan; the files (~6 MB)
   are then kept on the device by sw.js.
   window.mfLabelOCR(blob, lang) -> Promise<{found, basis:"100g"|"serving", kcal, protein, carbs, fat, product:null, note}>
   (the same answer the Claude version gives, so the app's Scan label code handles both). */
(function () {
  var worker = null, loading = null;

  function loadScript(src) {
    return new Promise(function (res, rej) {
      var s = document.createElement("script"); s.src = src; s.onload = res;
      s.onerror = function () { rej(new Error("could not load " + src)); };
      document.head.appendChild(s);
    });
  }
  function simd() {
    try { /* smallest module that uses a SIMD instruction (from wasm-feature-detect) */
      return WebAssembly.validate(new Uint8Array([0, 97, 115, 109, 1, 0, 0, 0, 1, 5, 1, 96, 0, 1, 123, 3, 2, 1, 0, 10, 10, 1, 8, 0, 65, 0, 253, 15, 253, 98, 11]));
    } catch (e) { return false; }
  }
  function getWorker() {
    if (worker) return Promise.resolve(worker);
    if (loading) return loading;
    loading = (window.Tesseract ? Promise.resolve() : loadScript("ocr/tesseract.min.js")).then(function () {
      return window.Tesseract.createWorker(["eng", "dan"], 1, {
        workerPath: "ocr/worker.min.js",
        corePath: simd() ? "ocr/tesseract-core-simd-lstm.js" : "ocr/tesseract-core-lstm.js",
        langPath: "ocr",
        workerBlobURL: false,
        gzip: true
      });
    }).then(function (w) { worker = w; loading = null; return w; }, function (e) { loading = null; throw e; });
    return loading;
  }

  /* The photo, ready for Tesseract, in one of three ways:
     mode 0: grey with the contrast stretched (good for ordinary labels)
     mode 1: black-on-white by comparing each pixel with its surroundings (shadows, glare, uneven light)
     mode 2: the same for light print on a dark or coloured label (e.g. white text on a blue cup) */
  function prepare(blob, mode, specks) {
    return new Promise(function (res, rej) {
      var url = URL.createObjectURL(blob), img = new Image();
      img.onload = function () {
        var w0 = img.naturalWidth, h0 = img.naturalHeight, k = Math.min(2.5, Math.max(1, 2000 / Math.max(w0, h0)));
        var W = Math.round(w0 * k), H = Math.round(h0 * k);
        var c = document.createElement("canvas"); c.width = W; c.height = H;
        var x = c.getContext("2d"); x.drawImage(img, 0, 0, W, H); URL.revokeObjectURL(url);
        var d = x.getImageData(0, 0, W, H), p = d.data, n = W * H, g = new Float32Array(n), i, xx, yy;
        for (i = 0; i < n; i++) g[i] = (p[i * 4] * 299 + p[i * 4 + 1] * 587 + p[i * 4 + 2] * 114) / 1000;
        if (!mode) {
          var hist = new Uint32Array(256), lo = 0, hi = 255, acc = 0;
          for (i = 0; i < n; i++) hist[g[i] | 0]++;
          for (i = 0; i < 256; i++) { acc += hist[i]; if (acc > n * 0.01) { lo = i; break; } }
          acc = 0;
          for (i = 255; i >= 0; i--) { acc += hist[i]; if (acc > n * 0.01) { hi = i; break; } }
          var span = Math.max(1, hi - lo);
          for (i = 0; i < n; i++) { var v0 = Math.max(0, Math.min(255, (g[i] - lo) * 255 / span)); p[i * 4] = p[i * 4 + 1] = p[i * 4 + 2] = v0; }
        } else {
          var S = new Float64Array((W + 1) * (H + 1)), r = Math.max(8, Math.round(Math.max(W, H) / 80));
          for (yy = 1; yy <= H; yy++) { var row = 0; for (xx = 1; xx <= W; xx++) { row += g[(yy - 1) * W + xx - 1]; S[yy * (W + 1) + xx] = S[(yy - 1) * (W + 1) + xx] + row; } }
          for (yy = 0; yy < H; yy++) {
            var y1 = Math.max(0, yy - r), y2 = Math.min(H, yy + r + 1);
            for (xx = 0; xx < W; xx++) {
              var x1 = Math.max(0, xx - r), x2 = Math.min(W, xx + r + 1);
              var mean = (S[y2 * (W + 1) + x2] - S[y1 * (W + 1) + x2] - S[y2 * (W + 1) + x1] + S[y1 * (W + 1) + x1]) / ((x2 - x1) * (y2 - y1));
              var v = g[yy * W + xx], ink = mode === 2 ? v > mean + 12 : v < mean - 12;
              i = (yy * W + xx) * 4; p[i] = p[i + 1] = p[i + 2] = ink ? 0 : 255;
            }
          }
        }
        if (mode && specks) {
          /* remove tiny ink specks: the dotted lines between a name and its number ("Fedt ........ 18 g") */
          var lab = new Uint8Array(W * H), stack = [], comp = [];
          for (var s0 = 0; s0 < n; s0++) {
            if (lab[s0] || p[s0 * 4]) continue;
            comp.length = 0; stack.push(s0); lab[s0] = 1;
            while (stack.length) {
              var q = stack.pop(); comp.push(q); var qx = q % W, qy = (q / W) | 0, nq;
              if (qx > 0 && !lab[nq = q - 1] && !p[nq * 4]) { lab[nq] = 1; stack.push(nq); }
              if (qx < W - 1 && !lab[nq = q + 1] && !p[nq * 4]) { lab[nq] = 1; stack.push(nq); }
              if (qy > 0 && !lab[nq = q - W] && !p[nq * 4]) { lab[nq] = 1; stack.push(nq); }
              if (qy < H - 1 && !lab[nq = q + W] && !p[nq * 4]) { lab[nq] = 1; stack.push(nq); }
            }
            if (comp.length < specks) for (var ci = 0; ci < comp.length; ci++) { var o = comp[ci] * 4; p[o] = p[o + 1] = p[o + 2] = 255; }
          }
        }
        x.putImageData(d, 0, 0);
        res(c);
      };
      img.onerror = function () { URL.revokeObjectURL(url); rej(new Error("could not open the photo")); };
      img.src = url;
    });
  }

  /* ---------- turning the recognised text into numbers ---------- */
  var SKIP = /heraf|hvoraf|deraf|of which|mættede|maettede|saturat|umættede|unsaturat|sukker|sugar|fibre|fiber|kostfib|salt|natrium|sodium|polyol|stivelse|starch|transfedt|trans fat/;
  function clean(t) {
    return String(t || "").toLowerCase()
      .replace(/[|]/g, " ")
      .replace(/(\d)\s*[,·]\s*(\d)/g, "$1.$2")            /* 12,5 -> 12.5 */
      .replace(/(\d)[oO](?=\d|\s*g\b)/g, "$10")            /* 1O -> 10 */
      .replace(/\b[oO](?=[.,]\d)/g, "0")                   /* O,5 -> 0.5 */
      .replace(/(\d)\s*[lI](?=\d)/g, "$11")
      .replace(/<\s*(\d)/g, "$1")                          /* <0.5 g -> 0.5 */
      .replace(/[ \t]+/g, " ");
  }
  function numsIn(s) {
    var out = [], re = /(\d{1,2}\.\d{3}(?!\d)|\d+(?:\.\d+)?)/g, m;
    while ((m = re.exec(s))) out.push({ v: parseFloat(m[1]), raw: m[1], i: m.index });
    return out;
  }
  function kcalFrom(text) {
    var lines = text.split(/\n/), i, m;
    /* "370 kcal" anywhere on an energy line (or the line after it) */
    for (i = 0; i < lines.length; i++) {
      if (!/energi|energy|kcal|kalori/.test(lines[i])) continue;
      var two = lines[i] + " " + (lines[i + 1] || "");
      m = two.match(/(\d+(?:\.\d+)?)\s*k\s*[ce]a[l1i]/);
      if (m) return parseFloat(m[1]);
      /* "kJ/kcal 1550/370" or "1550 / 370" */
      var ns = numsIn(two).map(function (x) { return /^\d{1,2}\.\d{3}$/.test(x.raw) ? parseFloat(x.raw.replace(".", "")) : x.v; })
        .filter(function (v) { return v !== 100; });
      for (var j = 0; j + 1 < ns.length; j++) { var r = ns[j] / ns[j + 1]; if (r > 3.9 && r < 4.45) return ns[j + 1]; }
      m = two.match(/(\d{1,2}\.\d{3}|\d+(?:\.\d+)?)\s*k\s*j/);
      if (m) { var kj = parseFloat(m[1].replace(/^(\d{1,2})\.(\d{3})$/, "$1$2")); return Math.round(kj / 4.184); }
    }
    m = text.match(/(\d+(?:\.\d+)?)\s*kcal/);
    return m ? parseFloat(m[1]) : null;
  }
  /* the first number after the keyword, plus the likely misreadings of it:
     "179" = "17 g" (g read as 9), "359" = "3,5 g" (comma lost and g read as 9), "35" = "3,5" */
  function cands(raw) {
    var out = [], seen = {};
    function add(r, pen) {
      r = r.replace(/\.$/, ""); if (!r) return; var v = parseFloat(r);
      if (!isFinite(v) || v > 100) return;
      if (seen[v] != null && seen[v] <= pen) return;
      seen[v] = pen; out = out.filter(function (c) { return c.v !== v; }); out.push({ v: v, pen: pen });
    }
    function withDot(r, pen) { if (r.indexOf(".") < 0 && r.length >= 2) add(r.slice(0, -1) + "." + r.slice(-1), pen); }
    /* labels print at most one decimal for protein, carbs and fat: "4.09" is "4,0 g" with the g read as 9 */
    var twoDec = /\.\d{2,}$/.test(raw);
    if (twoDec) add(String(Math.floor(parseFloat(raw) * 10 + 1e-6) / 10), 0);
    add(raw, twoDec ? 3 : 0);
    if (/[90]$/.test(raw) && raw.length > 1) {          /* the "g" read as 9 or 0 */
      var r2 = raw.slice(0, -1); add(r2, twoDec ? 2 : 1); withDot(r2, 2);
    }
    withDot(raw, 2);
    return out;
  }
  var NAMES = /energi|energy|kcal|pr[o0]tein|kulhydrat|karbohydrat|carbohydrat|kolhydrat|hiilihydraat|fedt|\bfat\b|fett|rasva|salt|suola|fib/;
  function macroRaw(text, keys, any) {
    var lines = text.split(/\n/);
    for (var i = 0; i < lines.length; i++) {
      var l = lines[i];
      if (!keys.test(l) || (!any && SKIP.test(l))) continue;
      var pre = l.slice(0, l.search(keys));
      if (/[a-zæøå]{4,}/.test(pre) && !/[\/|]\s*$|\s[il]\s$/.test(pre)) continue;   /* "fløde (18 % fedt)": the word inside a sentence, not a row name ("Eiweiß / Protein" is one) */
      var tail = l.slice(l.search(keys)), ns = numsIn(tail).filter(function (x) { return x.raw !== "100"; });
      if (!ns.length) {        /* "lig" / "lg" = "11g" or "1g": the 1s read as letters */
        var ones = tail.match(/\s([li1|]{1,3})\s?g\b/);
        if (ones) { var k = ones[1].length, oc = [{ v: +"111".slice(0, k), pen: 0 }, { v: +"111".slice(0, k + 1), pen: 1 }];
          if (k > 1) oc.push({ v: +"111".slice(0, k - 1), pen: 1 }); return oc.filter(function (c) { return c.v <= 100; }); }
      }
      /* the number on the line below (two-line rows, stray marks): only if that line names no other nutrient */
      if (!ns.length && lines[i + 1] && !NAMES.test(lines[i + 1]) && !SKIP.test(lines[i + 1])) ns = numsIn(lines[i + 1]).filter(function (x) { return x.raw !== "100"; });
      if (ns.length) {
        var raw = ns[0].raw, after = tail.slice(ns[0].i + raw.length, ns[0].i + raw.length + 2);
        /* "12 g" with the g read correctly: no 9-guessing needed */
        if (/^\s?g/.test(after) || /^\s[9]\b/.test(after)) {
          var exact = [{ v: ns[0].v, pen: 0 }];
          if (raw.indexOf(".") < 0 && raw.length >= 2) exact.push({ v: parseFloat(raw.slice(0, -1) + "." + raw.slice(-1)), pen: 2 });   /* "15g" = "1,5 g", comma lost */
          return exact.filter(function (c) { return c.v <= 100; });
        }
        return cands(raw);
      }
    }
    return [];
  }
  function pick(cs) { return cs.length ? cs.slice().sort(function (a, b) { return a.pen - b.pen; })[0].v : null; }
  function collect(raw) {
    var t = clean(raw);
    return {
      t: t, kcal: kcalFrom(t),
      P: macroRaw(t, /pr[o0]tein/),
      C: macroRaw(t, /kulhydrat|karbohydrat|carbohydrat|kohlenhydrat|kolhydrat|hiilihydraat|k[ou]hydrat/),
      F: macroRaw(t, /\bfedt\b|\bfedt i alt|\bfat\b|\bfett\b|\brasva\b/),
      X: macroRaw(t, /(kost)?fib(er|re)/, true)      /* fibre: 2 kcal per g, only used to check the sum */
    };
  }
  function union(lists) {
    var m = {};
    lists.forEach(function (cs) { cs.forEach(function (c) { if (m[c.v] == null || c.pen < m[c.v]) m[c.v] = c.pen; }); });
    return Object.keys(m).map(function (v) { return { v: parseFloat(v), pen: m[v] }; });
  }
  /* readings from one or more passes over the photo -> the answer */
  function decide(cs, raw) {
    var t = cs.map(function (c) { return c.t; }).join("\n");
    /* every kcal reading from every pass; the one seen most often first */
    var cnt = {}; cs.forEach(function (c) { if (c.kcal != null) cnt[c.kcal] = (cnt[c.kcal] || 0) + 1; });
    var K = Object.keys(cnt).map(Number).sort(function (a, b) { return cnt[b] - cnt[a]; });
    var kcal = K.length ? K[0] : null;
    var P = union(cs.map(function (c) { return c.P; })), C = union(cs.map(function (c) { return c.C; })), F = union(cs.map(function (c) { return c.F; })), X = union(cs.map(function (c) { return c.X || []; })).filter(function (x) { return x.v <= 60; });
    if (!X.length) X = [{ v: null, pen: 0 }];
    var basis = /100\s*(g|ml|gram)/.test(t) || !/(portion|serving|pr\.?\s*stk|per stk)/.test(t) ? "100g" : "serving";
    if (basis === "100g" && kcal != null && kcal > 950) kcal = null;
    var d = { protein: pick(P), carbs: pick(C), fat: pick(F) }, fit = null, ok = false;
    /* when the calories are known, choose the readings that agree with them (protein 4, carbs 4, fat 9 kcal per g) */
    if (kcal != null && P.length && C.length && F.length) {
      var best = null;
      K.forEach(function (kv, ki) { P.forEach(function (p) { C.forEach(function (c) { F.forEach(function (f) { X.forEach(function (x) {
        var sum = p.v * 4 + c.v * 4 + f.v * 9 + (x.v || 0) * 2, err = Math.abs(sum - kv) / Math.max(kv, 20), sc = err + 0.04 * (p.pen + c.pen + f.pen + x.pen * 0.5 + (ki ? 1 : 0));
        /* real labels add up to within 5 %; fibre that isn't printed or read may be missing from the sum */
        if (!best || sc < best.sc) best = { sc: sc, err: err, ok: sum <= kv * 1.05 + 4 && sum >= kv * (x.v == null ? 0.89 : 0.94) - 4, k: kv, p: p.v, c: c.v, f: f.v };
      }); }); }); }); });
      if (best && best.err < 0.15) { ok = best.ok; kcal = best.k; d.protein = best.p; d.carbs = best.c; d.fat = best.f; fit = best.err; }
      /* calories far from what the three macros add up to: the kcal was misread (e.g. taken from the per-portion column) */
      else if (best && best.err > 0.25 && /portion|serving|per bar|pr\.?\s*stk|per pack|pr\. pakke/.test(t) && kcal < (best.p * 4 + best.c * 4 + best.f * 9) * 0.75) {
        var plain = d.protein * 4 + d.carbs * 4 + d.fat * 9;
        if (plain >= 10) kcal = Math.round(plain);
      }
    }
    else if (kcal != null && (P.length + C.length + F.length)) {
      /* a macro unreadable: the others must not add up to more than the calories (e.g. "159" = 1,5 g fat, not 15 g) */
      var opt = function (l) { return l.length ? l : [{ v: null, pen: 0 }]; }, bestP = null;
      opt(P).forEach(function (p) { opt(C).forEach(function (c) { opt(F).forEach(function (f) {
        var sum = (p.v || 0) * 4 + (c.v || 0) * 4 + (f.v || 0) * 9, pen = p.pen + c.pen + f.pen;
        if (sum > kcal * 1.08) return;
        if (!bestP || pen < bestP.pen || (pen === bestP.pen && sum > bestP.sum)) bestP = { pen: pen, sum: sum, p: p.v, c: c.v, f: f.v };
      }); }); });
      if (bestP) { d.protein = bestP.p; d.carbs = bestP.c; d.fat = bestP.f; }
    }
    if (kcal == null && d.protein != null && d.carbs != null && d.fat != null) kcal = Math.round(d.protein * 4 + d.carbs * 4 + d.fat * 9);
    d.kcal = kcal;
    var count = ["kcal", "protein", "carbs", "fat"].filter(function (k) { return d[k] != null; }).length;
    return { found: count >= 2, basis: basis, kcal: d.kcal, protein: d.protein, carbs: d.carbs, fat: d.fat, product: null, note: null, _fit: fit, _ok: ok, _text: raw };
  }
  function parse(raw) { return decide([collect(raw)], raw); }

  function sure(d) { return d.kcal != null && d.protein != null && d.carbs != null && d.fat != null && d._ok; }
  function readText(w, blob, pass) {
    return prepare(blob, pass[0], pass[1]).then(function (c) {
      return w.setParameters({ tessedit_pageseg_mode: pass[2] }).then(function () { return w.recognize(c); });
    }).then(function (res) { return res && res.data ? res.data.text : ""; });
  }
  /* [image mode, speck size to remove, Tesseract page layout]: tried in this order until the numbers add up */
  var PASSES = [[0, 0, "6"], [1, 40, "6"], [2, 40, "6"], [2, 40, "4"], [1, 40, "4"], [2, 90, "6"]];
  /* The Android app has a better reader (native.js readText): pieces of text with their corners. The names and the numbers of a table
     come as separate pieces. They are paired in order from the top, column by column, so that the height difference between a name and
     its number changes as little as possible from row to row: that holds on round and crinkled packets, where "same height" doesn't. */
  var ROWNAME = /energi|energy|k[ck]al\b|fedt|fett|\bfat\b|rasva|hydrat|hiili|sukker|socker|sugar|pr[o0]te|salt|suola|fib|satur|mætt|maett|mätt|stivelse|starch|polyol|natrium|sodium/i;
  function isValue(t) { return /\d/.test(t) && t.replace(/k\s*[jc]\w*|\b(mg|ml|g|q)\b|\d+\s*[gq]\b|kJ|kcal/gi, "").replace(/[^a-zæøåäö]/gi, "").length <= 1; }
  /* "Proti..", "Kulhydra.", "sal.": a row name with a few letters misread, often because of the dotted line after it */
  var ROWS = ["energi", "energy", "fedt", "kulhydrat", "protein", "salt", "kostfibre", "carbohydrate"];
  function far(a, b) {   /* how many letters must change */
    var p = [], i, j; for (j = 0; j <= b.length; j++) p[j] = j;
    for (i = 1; i <= a.length; i++) { var q = [i]; for (j = 1; j <= b.length; j++) q[j] = Math.min(q[j - 1] + 1, p[j] + 1, p[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1)); p = q; }
    return p[b.length];
  }
  function rowName(t) {
    var m = t.match(/^[^a-zæøå]*([a-zæøå]{3,14})[^a-zæøå]*[a-z]?[^a-zæøå]*$/i); if (!m || /\d/.test(t)) return t;
    var w = m[1].toLowerCase(), best = null;
    ROWS.forEach(function (r) { var d = far(w, r); if (d <= Math.max(1, Math.floor(r.length * 0.34)) && (!best || d < best.d)) best = { d: d, r: r }; });
    return best && best.d ? best.r : t;
  }
  var twoCols = false;
  function rowsFrom(lines) {
    twoCols = false;
    /* "2563 k]/61 keal", "769 ki/l86 kcal": the units and a 1 misread */
    function units(t) { return String(t || "").replace(/(\d\s*)k[\]\[iIl1](?=[^a-z]|$)/g, "$1kJ").replace(/k\s*[ce]a[l1I]?(?![a-z])/gi, "kcal").replace(/\/\s*[lI](?=\d)/g, "/1").replace(/^\W*[oO]\s?[gq]\W*$/, "0 g"); }
    var L = lines.map(function (l) { return { t: rowName(units(l.t)), p: l.p, len: Math.hypot(l.p[2] - l.p[0], l.p[3] - l.p[1]), a: Math.atan2(l.p[3] - l.p[1], l.p[2] - l.p[0]) }; })
      .filter(function (l) { return l.t && l.len > 0; });
    if (!L.length) return "";
    var sx = 0, sy = 0; L.forEach(function (l) { sx += Math.cos(l.a) * l.len; sy += Math.sin(l.a) * l.len; });
    var a = Math.atan2(sy, sx), c = Math.cos(a), s = Math.sin(a);   /* the photo's tilt is taken out */
    L.forEach(function (l) {
      function X(i) { return l.p[i] * c + l.p[i + 1] * s; } function Y(i) { return l.p[i + 1] * c - l.p[i] * s; }
      l.x1 = (X(0) + X(6)) / 2; l.x2 = (X(2) + X(4)) / 2; l.y = (Y(0) + Y(2) + Y(4) + Y(6)) / 4; l.yr = (Y(2) + Y(4)) / 2;
      l.h = Math.hypot(l.p[6] - l.p[0], l.p[7] - l.p[1]) || 1;
    });
    L.sort(function (p, q) { return p.y - q.y; });
    /* "858 kJ / 205 kcal 1560 kJ / 373 kcal" or "7,7 g 14 g": two columns in one piece are cut apart */
    function cut(l) {
      var m = l.t.match(/k\s*[ck]al/i) ? l.t.match(/[^]*?\d\s*k\s*[ck]al\W?/gi) : l.t.match(/[^\d]*\d+(?:[.,]\d+)?\s*g(?![a-z])\W?/gi);
      if (!m || m.length < 2) return [l];
      var at = 0, n = l.t.length;
      return m.map(function (t) {
        var f1 = at / n, f2 = Math.min(1, (at + t.replace(/\s+$/, "").length) / n); at += t.length;
        return { t: t.trim(), h: l.h, x1: l.x1 + (l.x2 - l.x1) * f1, x2: l.x1 + (l.x2 - l.x1) * f2, y: l.y, yr: l.yr };
      });
    }
    var names = [], vals = [], rest = [], inName = L.some(function (l) { return /\(\s*g\s*\)/i.test(l.t); });   /* "Fedt (g)   8": numbers without a unit */
    L.slice().forEach(function (l) {
      if (!inName && /^\W*\d\W*$/.test(l.t)) return;   /* a lone digit is what is left of a number, or its "g" */
      if (isValue(l.t)) { var parts = cut(l); if (parts.length > 1) L.splice.apply(L, [L.indexOf(l), 1].concat(parts)); vals = vals.concat(parts); }
      else if (ROWNAME.test(l.t)) { l.energy = /energi|energy/i.test(l.t); l.vals = []; names.push(l); }
      else rest.push(l);
    });
    /* columns of numbers: pieces above each other */
    var cols = [];
    vals.forEach(function (v) {
      var best = null, w = v.x2 - v.x1;
      cols.forEach(function (k) {
        var e = k[k.length - 1], o = Math.min(e.x2, v.x2) - Math.max(e.x1, v.x1);
        if (o > 0.35 * Math.min(w, e.x2 - e.x1) && (!best || o > best.o)) best = { o: o, k: k };
      });
      if (best) best.k.push(v); else cols.push([v]);
    });
    function mid(k) { return k.reduce(function (t, v) { return t + v.x2; }, 0) / k.length; }
    /* the column for 100 g first, also when the portion is printed to the left of it */
    cols.forEach(function (k) {
      k.x = mid(k); var lo = Math.min.apply(null, k.map(function (v) { return v.x1; })), hi = Math.max.apply(null, k.map(function (v) { return v.x2; }));
      k.h100 = L.some(function (l) {   /* also inside "Per 100g Per bar (40g)": where in the piece the 100 stands */
        var q = l.t.length < 44 && l.t.match(/(^|\D)100\s*([gmq9]|\W*$)/i); if (!q) return false;
        var m = l.t.length < 18 ? (l.x1 + l.x2) / 2 : l.x1 + (l.x2 - l.x1) * (q.index + 2) / l.t.length;
        return m > lo - l.h && m < hi + l.h;
      });
    });
    cols.sort(function (p, q) { return (q.h100 - p.h100) || p.x - q.x; });
    var gaps = names.slice(1).map(function (n, i) { return n.y - names[i].y; }).filter(function (g) { return g > 0; }).sort(function (p, q) { return p - q; });
    var pitch = gaps.length ? gaps[gaps.length >> 1] : (L[0].h * 1.5), used = [];
    cols.forEach(function (k) {
      var V = k.filter(function (v) { return !/^\s*\d+\s*%\s*$/.test(v.t); });
      function energyVal(v) { return /k\s*[jc]|\d{2,}\s*\/\s*\d{2,}/i.test(v.t); }
      /* best[i][j] = lowest cost of a pairing that ends with name i and number j */
      var B = names.map(function () { return []; }), end = null;
      names.forEach(function (n, i) { V.forEach(function (v, j) {
        if (v.x1 < n.x1 || n.energy !== energyVal(v)) return;
        var d = (v.y - n.yr) / pitch; if (Math.abs(d) > 2.6) return;
        var b = { c: 0.35 * Math.abs(d) + i * 0.6 + j * 0.6, d: d, from: null };
        for (var i2 = 0; i2 < i + (n.energy ? 1 : 0); i2++) for (var j2 = 0; j2 < j; j2++) {
          var q = B[i2][j2]; if (!q) continue;
          var same = i2 === i;    /* kJ and kcal on two lines belong to the same name */
          var cst = q.c + 0.12 * Math.abs(d) + (same ? 0.1 : 1.5 * Math.abs(d - q.d)) + (i - i2 - (same ? 0 : 1)) * 0.6 + (j - j2 - 1) * 0.6;
          if (cst < b.c) b = { c: cst, d: d, from: [i2, j2] };
        }
        B[i][j] = b;
      }); });
      names.forEach(function (n, i) { V.forEach(function (v, j) {
        var b = B[i][j]; if (!b) return; var tot = b.c + (names.length - 1 - i) * 0.6 + (V.length - 1 - j) * 0.6;
        if (!end || tot < end.tot) end = { tot: tot, at: [i, j] };
      }); });
      for (var at = end && end.at; at; at = B[at[0]][at[1]].from) { var v = V[at[1]]; names[at[0]].vals.unshift({ v: v, k: k }); used.push(v); }
    });
    function txt(v) { return v.t.replace(/^\s*[<‹]?\s*(\d+(?:[.,]\d+)?)\s[9q]\s*$/, "$1 g").replace(/(\d)\s*q\b/g, "$1 g"); }   /* "12 9" = "12 g" */
    var left = L.filter(function (l) { return names.indexOf(l) < 0 && used.indexOf(l) < 0; }).map(function (l) { return l.t; });
    /* a number wiped out in the 100 g column must not be filled in from the portion column: only the main column counts */
    var main = cols.filter(function (k) { return names.filter(function (n) { return n.vals.some(function (o) { return o.k === k; }); }).length >= 3; })[0], cx = main && main.x, ch = main && main[0].h;
    /* two full columns and no "100 g" above either: can't tell which is which */
    twoCols = !!main && !main.h100 && cols.some(function (k) { return k !== main && Math.abs(k.x - cx) > 2.5 * ch && k.length >= names.length - 2 && !/%/.test(k[0].t); });
    if (main && main.h100) left.push("100 g");   /* also when the header was read as "100" and "g" apart */
    return left.concat(names.map(function (n) {
      if (main) n.vals = n.vals.filter(function (o) { return Math.abs(o.k.x - cx) < 2.5 * ch; });
      n.vals.sort(function (p, q) { return cols.indexOf(p.k) - cols.indexOf(q.k) || p.v.y - q.v.y; });
      return [n.t.replace(/([a-zæøåäöß])\d+(?=\W*$)/gi, "$1")].concat(n.vals.map(function (o) { return txt(o.v); })).join("  ");
    })).join("\n");
  }
  function toJpeg(c) { return new Promise(function (res, rej) { c.toBlob(function (b) { b ? res(b) : rej(new Error("no photo")); }, "image/jpeg", 0.92); }); }
  /* the photo as it is, then a smaller copy, then with more contrast, then black on white (dark print, light print) */
  /* Google's reader takes "12 g" for "20" or "29" at one size and not at another: a second look at a smaller copy settles it */
  function smaller(blob, k) {
    return createImageBitmap(blob).then(function (b) {
      var c = document.createElement("canvas"); c.width = Math.round(b.width * k); c.height = Math.round(b.height * k);
      var x = c.getContext("2d"); x.imageSmoothingQuality = "high"; x.drawImage(b, 0, 0, c.width, c.height); b.close(); return toJpeg(c);
    });
  }
  function readPieces(N, blob, tries) {
    var got = [], texts = [], ways = (tries > 2 ? [null, 0.72, [0, 0], [1, 0], [2, 0]] : [null, [0, 0]]).slice(0, tries);
    function next(i) {
      return (ways[i] > 0 ? smaller(blob, ways[i]) : ways[i] ? prepare(blob, ways[i][0], ways[i][1]).then(toJpeg) : Promise.resolve(blob)).then(N.readText).then(function (lines) {
        var txt = rowsFrom(lines); texts.push(txt); got.push(collect(txt));
        var d = decide(got, texts.join("\n----\n")); d._passes = i + 1; d._two = twoCols;
        return (sure(d) && !kjOff(d)) || i + 1 >= ways.length ? d : next(i + 1);
      });
    }
    return next(0);
  }
  /* the label prints the energy twice: kJ is 4.184 x kcal. No kJ number on the label that matches = the kcal was misread */
  function kjOff(out) {
    var all = [], re = /(\d{1,2}[. ]\d{3}|\d+)\s*k\s*j/gi, m, t = String(out._text || "");
    while ((m = re.exec(t))) all.push(parseInt(m[1].replace(/\D/g, ""), 10));
    return all.length > 0 && !all.some(function (v) { var r = v / out.kcal; return r > 3.8 && r < 4.6; });
  }
  function hint(out, da) {   /* Android app: say it when the answer can't be trusted */
    var miss = out.protein == null || out.carbs == null || out.fat == null || out.kcal == null;
    if (!out.found || miss) out.note = da ? "Er der genskin på etiketten, så vip pakken, til det er væk, og tag et nyt foto." : "If the label is shiny, tilt the packet until the shine is gone and take a new photo.";
    else if (out._fit != null && !out._ok && !kjOff(out)) out.note = da ? "Tallene passer ikke helt med kalorierne. Tjek dem ét for ét med pakken." : "The numbers don't quite match the calories. Check them one by one against the packet.";
    else if (out._fit == null || kjOff(out)) out.note = da ? "OBS: Tallene passer ikke med kalorierne, så mindst ét er nok aflæst forkert." : "Careful: the numbers don't add up to the calories, so at least one is probably misread.";
    else if (out._two) out.note = da ? "Etiketten har to kolonner. Tjek, at tallene er for 100 g." : "The label has two columns. Check that the numbers are for 100 g.";
    return out;
  }
  /* The web app's own reader: ocr/reader/worker.js, about 25 MB, fetched at the first scan and kept on the device (sw.js).
     Needs a fairly new browser (iPhone: iOS 16.4); others use the old reader below. */
  var reader = null, asks = {}, askNo = 0, idle = null;
  function canRead() {
    try { return typeof Worker === "function" && typeof createImageBitmap === "function" && typeof OffscreenCanvas === "function" && !!new OffscreenCanvas(1, 1).getContext("2d") && simd(); } catch (e) { return false; }
  }
  function drop(err) { if (reader) reader.terminate(); reader = null; var a = asks; asks = {}; Object.keys(a).forEach(function (k) { a[k].rej(err); }); }
  var webReader = {
    readText: function (blob) {
      return createImageBitmap(blob).then(function (bmp) {
        return new Promise(function (res, rej) {
          if (!reader) {
            reader = new Worker("ocr/reader/worker.js");
            reader.onmessage = function (e) { var a = asks[e.data.id]; delete asks[e.data.id]; if (a) { if (e.data.error) a.rej(new Error(e.data.error)); else a.res(e.data.lines); } };
            reader.onerror = function (e) { drop(new Error(e.message || "reader")); };
          }
          clearTimeout(idle); idle = setTimeout(function () { if (!Object.keys(asks).length) drop(new Error("idle")); }, 120000);   /* gives the memory back */
          var id = ++askNo; asks[id] = { res: res, rej: rej }; reader.postMessage({ id: id, bmp: bmp }, [bmp]);
        });
      });
    }
  };
  /* the first scan has to fetch the reader: say so */
  function firstTime(da) {
    if (!window.caches) return;
    caches.match("ocr/reader/rec.onnx").then(function (hit) {
      var m = document.getElementById("scanMsg");
      if (!hit && m) m.textContent = da ? "Henter læseren første gang (ca. 25 MB). Næste gang går det hurtigere\u2026" : "Getting the reader the first time (about 25 MB). The next scan is faster\u2026";
    }).catch(function () {});
  }
  function notFound(out, da) {
    if (!out.found) out.note = da ? "Kunne ikke finde tallene i teksten på billedet." : "Couldn't find the numbers in the text on the photo.";
    return out;
  }
  /* Android app: Google's reader first (fast). When the numbers don't add up or something is missing, the web app's reader has a look too:
     on real packets it misread less. The answer that adds up, or else the one with most numbers, wins. */
  function fine(d) { return sure(d) && !kjOff(d) && !d._two; }
  function full(d) { return ["kcal", "protein", "carbs", "fat"].filter(function (k) { return d[k] != null; }).length; }
  function bothReaders(N, blob) {
    return readPieces(N, blob, 1).then(function (g) {
      if (fine(g)) return g;
      return (canRead() ? readPieces(webReader, blob, 2) : readPieces(N, blob, 5)).then(function (w) {
        w._second = true; return fine(w) || full(w) >= full(g) ? w : g;
      }, function (e) { console.warn("second reader", e); return readPieces(N, blob, 5); });
    });
  }
  /* read the photo up to three ways; stop as soon as the numbers add up, otherwise pool every reading */
  window.mfLabelOCR = function (blob, da) {
    var N = window.__mfNative;
if (N && N.readText && !window.__mfOldReader) return bothReaders(N, blob).then(function (d) { return hint(d, da); }, spare);
    if (!N && !window.__mfOldReader && canRead()) { firstTime(da); return readPieces(webReader, blob, 2).then(function (d) { return hint(d, da); }, spare); }
    function spare(e) { console.warn("label reader", e); return readTesseract(blob, da); }   /* the old reader is the spare one */
    return readTesseract(blob, da);
  };
  function readTesseract(blob, da) {
    var w, got = [], texts = [];
    function next(i) {
      return readText(w, blob, PASSES[i]).then(function (txt) {
        texts.push(txt); got.push(collect(txt));
        var d = decide(got, texts.join("\n----\n")); d._passes = i + 1;
        return sure(d) || i + 1 >= PASSES.length ? d : next(i + 1);
      });
    }
    return getWorker().then(function (wk) { w = wk; return next(0); })
      .then(function (out) { return notFound(out, da); });
  }
  window.mfLabelRows = rowsFrom;
  window.mfLabelFromRaws = function (raws) { var g = [], d; for (var i = 0; i < raws.length; i++) { g.push(collect(rowsFrom(raws[i]))); d = decide(g, raws.slice(0, i + 1).map(rowsFrom).join("\n")); d._two = twoCols; if (sure(d) && !kjOff(d)) break; } return hint(d, false); };   /* for tests */
  window.mfLabelParse = parse;   /* for tests */
})();
