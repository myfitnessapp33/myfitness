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

  /* grey, contrast-stretched, at least ~1600 px on the long side: what Tesseract reads best */
  function prepare(blob) {
    return new Promise(function (res, rej) {
      var url = URL.createObjectURL(blob), img = new Image();
      img.onload = function () {
        var w = img.naturalWidth, h = img.naturalHeight, k = Math.max(1, 2000 / Math.max(w, h));
        k = Math.min(k, 2.5);
        var c = document.createElement("canvas"); c.width = Math.round(w * k); c.height = Math.round(h * k);
        var x = c.getContext("2d"); x.drawImage(img, 0, 0, c.width, c.height); URL.revokeObjectURL(url);
        var d = x.getImageData(0, 0, c.width, c.height), p = d.data, hist = new Uint32Array(256), i, n = p.length / 4;
        for (i = 0; i < p.length; i += 4) { var g = (p[i] * 299 + p[i + 1] * 587 + p[i + 2] * 114) / 1000 | 0; p[i] = g; hist[g]++; }
        var lo = 0, hi = 255, acc = 0;
        for (i = 0; i < 256; i++) { acc += hist[i]; if (acc > n * 0.01) { lo = i; break; } }
        acc = 0;
        for (i = 255; i >= 0; i--) { acc += hist[i]; if (acc > n * 0.01) { hi = i; break; } }
        var span = Math.max(1, hi - lo);
        for (i = 0; i < p.length; i += 4) { var v = Math.max(0, Math.min(255, (p[i] - lo) * 255 / span)); p[i] = p[i + 1] = p[i + 2] = v; }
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
  function macroRaw(text, keys) {
    var lines = text.split(/\n/);
    for (var i = 0; i < lines.length; i++) {
      var l = lines[i];
      if (!keys.test(l) || SKIP.test(l)) continue;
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
        return /^\s?[g9]\b/.test(after) || /^\s?g/.test(after) ? [{ v: ns[0].v, pen: 0 }].filter(function (c) { return c.v <= 100; }) : cands(raw);
      }
    }
    return [];
  }
  function pick(cs) { return cs.length ? cs.slice().sort(function (a, b) { return a.pen - b.pen; })[0].v : null; }
  function parse(raw) {
    var t = clean(raw);
    var kcal = kcalFrom(t);
    var P = macroRaw(t, /pr[o0]tein/), C = macroRaw(t, /kulhydrat|karbohydrat|carbohydrat|kohlenhydrat|kolhydrat|hiilihydraat|k[ou]hydrat/),
        F = macroRaw(t, /\bfedt\b|\bfedt i alt|\bfat\b|\bfett\b|\brasva\b/);
    var basis = /100\s*(g|ml|gram)/.test(t) || !/(portion|serving|pr\.?\s*stk|per stk)/.test(t) ? "100g" : "serving";
    if (basis === "100g" && kcal != null && kcal > 950) kcal = null;
    var d = { protein: pick(P), carbs: pick(C), fat: pick(F) };
    /* when the calories are known, choose the readings that agree with them (protein 4, carbs 4, fat 9 kcal per g) */
    if (kcal != null && P.length && C.length && F.length) {
      var best = null;
      P.forEach(function (p) { C.forEach(function (c) { F.forEach(function (f) {
        var err = Math.abs(p.v * 4 + c.v * 4 + f.v * 9 - kcal) / Math.max(kcal, 20), sc = err + 0.04 * (p.pen + c.pen + f.pen);
        if (!best || sc < best.sc) best = { sc: sc, err: err, p: p.v, c: c.v, f: f.v };
      }); }); });
      if (best && best.err < 0.15) { d.protein = best.p; d.carbs = best.c; d.fat = best.f; }
      /* calories far from what the three macros add up to: the kcal was misread (e.g. taken from the per-portion column) */
      else if (best && best.err > 0.25 && /portion|serving|per bar|pr\.?\s*stk|per pack|pr\. pakke/.test(t) && kcal < (best.p * 4 + best.c * 4 + best.f * 9) * 0.75) {
        var plain = d.protein * 4 + d.carbs * 4 + d.fat * 9;
        if (plain >= 10) kcal = Math.round(plain);
      }
    }
    else if (kcal != null && (P.length + C.length + F.length) && !(P.length && C.length && F.length)) {
      /* one macro unreadable: the others must not add up to more than the calories (e.g. "159" = 1,5 g fat, not 15 g) */
      var opt = function (cs) { return cs.length ? cs : [{ v: null, pen: 0 }]; }, bestP = null;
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
    return { found: count >= 2, basis: basis, kcal: d.kcal, protein: d.protein, carbs: d.carbs, fat: d.fat, product: null, note: null, _text: raw };
  }

  window.mfLabelOCR = function (blob, da) {
    return Promise.all([getWorker(), prepare(blob)]).then(function (r) {
      if (window.__mfPsm) return r[0].setParameters({ tessedit_pageseg_mode: window.__mfPsm }).then(function () { return r[0].recognize(r[1]); });
      return r[0].recognize(r[1]);
    }).then(function (res) {
      var out = parse(res && res.data ? res.data.text : "");
      if (!out.found) out.note = da ? "Kunne ikke finde tallene i teksten på billedet." : "Couldn't find the numbers in the text on the photo.";
      return out;
    });
  };
  window.mfLabelParse = parse;   /* for tests */
})();
