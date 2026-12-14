/* Plays every names practice on a built lesson page the way a learner would, and reports what went wrong. Runs inside
   the page, in a headless browser; tools/test_practice.py serves the page, adds this file and collects the report.
   It works from the practice data on the page (METHOD.md section 14) and what is on screen, never from the engine's
   own variables. `window.PRACTICE_RUN` says where to send the report and how wide the window is. */
(function () {
  "use strict";
  const RUN = window.PRACTICE_RUN;
  // The few words on screen that this script steers by.
  const SAY = {
    hide: "Hide the names and try", show: "Show the name", right: "I had it", wrong: "Not yet", quick: "Name all", first: "Show me the names first", look: "Show me the names", next: "Next group", leave: "Leave practice", play: "Play",
    finished: "You have named all of them", yes: "Yes: ", yesShort: "Yes, that was right.", later: "a part from a later group", outside: "not in this practice",
  };
  const MIN_PX = 11, MAX_STEPS = 900, MAX_ROUNDS = 60;
  const low = s => s.charAt(0).toLowerCase() + s.slice(1);
  const same = (a, b) => a.length === b.length && a.every(x => b.includes(x));
  const uniq = a => [...new Set(a)];
  const accepts = it => it.accept || it.mark;
  const hasWord = (text, w) => new RegExp("(?<![\\w-])" + w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + "(?:e?s)?(?![\\w-])", "i").test(text);      // also as a plural
  class Stuck extends Error {}

  function check(fig, index) {
    const set = fig.practice[index], out = { figure: fig.id, set: index, problems: [], counts: {} };
    const note1 = (list, kind, text) => { if (!list.some(p => p.check === kind && p.text === text)) list.push({ check: kind, text }); };
    const bad = (kind, text) => note1(out.problems, kind, text);
    const tick = k => { out.counts[k] = (out.counts[k] || 0) + 1; };
    const launch = document.querySelector(`[data-np-figure="${fig.id}${index ? "#" + index : ""}"]`);
    const host = document.querySelector(`[data-figure="${fig.id}"]`), block = host && host.closest(".fig-block");
    if (!launch) { bad("finish", "there is no practice button on the page"); return out; }

    // ---- reading the screen
    const panel = block.querySelector(".np-panel");
    const promptText = () => [...panel.querySelector(".np-prompt").childNodes].filter(n => n.nodeType === 3).map(n => n.textContent).join("");
    const note = () => { const n = panel.querySelector(".np-note"); return n.hidden ? "" : n.textContent; };
    const button = text => [...block.querySelectorAll(".np-btns button")].find(b => b.textContent.startsWith(text));
    const press = text => { const b = button(text); if (!b) throw new Stuck(`no "${text}" button at "${promptText()}"`); b.click(); };
    const is = c => block.classList.contains(c);
    const svgs = () => [...host.querySelectorAll("svg")].filter(s => s.checkVisibility());
    const photo = () => svgs().some(s => s.querySelector("image"));
    const badges = () => [...host.querySelectorAll(".np-badge")].filter(g => g.checkVisibility());
    const sign = g => g.querySelector("text").textContent;
    const marked = () => uniq(badges().filter(g => g.classList.contains("np-mark")).map(g => g.dataset.np));
    const small = () => panel.querySelector(".np-left").textContent;
    const lit = () => [...host.querySelectorAll("[data-part].fig-hot")];
    const numberButtons = () => [...block.querySelectorAll(".np-nums button")];
    function state() {
      if (is("np-meeting")) return "meet";
      if (is("np-find")) return marked().length ? "missed" : "find";
      if (button(SAY.show)) return "name";
      if (button(SAY.right)) return "shown";
      return promptText().startsWith(SAY.finished) ? "finished" : "between";
    }

    // ---- the practice data
    const several = set.groups.length > 1, groupItems = g => set.items.filter(i => i.group === g), upTo = g => set.items.filter(i => i.group <= g);
    const numbered = items => uniq(items.flatMap(i => i.mark.concat(accepts(i).filter(p => (set.points || {})[p]))));
    const full = it => it.name + (it.also ? ` (also called ${it.also.join(" or ")})` : "");
    const partAt = new Map(Object.entries(set.where).map(([part, where]) => [where, part]));

    function enter() {
      (set.setup || []).forEach(s => { const b = host.querySelector(s); if (b) b.click(); });
      launch.click();
      if (!is("np-on")) throw new Stuck("the practice does not start");
      if (!panel.checkVisibility()) throw new Stuck("the practice starts inside a closed box, out of sight");
    }
    const leave = () => { if (is("np-on")) press(SAY.leave); };
    // Without a tick in the box on the start screen, a group starts with the names hidden.
    function openGroup(g, namesFirst) {
      enter();
      const label = [...block.querySelectorAll("label")].find(l => l.textContent.trim() === SAY.first), box = label && label.querySelector("input");
      if (!box) throw new Stuck(`no "${SAY.first}" box on the start screen`);
      if (box.checked) bad("start", "the names-first box is ticked before the learner touches it");
      if (namesFirst) box.click();
      press(several ? `${g + 1}. ` : "Start");
      if (state() !== (namesFirst ? "meet" : "find")) throw new Stuck(`group ${g + 1} starts with "${state()}"${namesFirst ? ", with names first" : ""}`);
      if (!namesFirst) namesHidden();
    }
    function namesHidden() {                // nothing on the picture or under it says a name during Find
      const t = [...block.children].filter(c => c !== panel).map(visibleText).join(" "), it = set.items.find(i => [i.name].concat(i.also || []).some(w => hasWord(t, w)));
      if (it) bad("hidden", `"${it.name}" can be read on the figure during Find: "${t.slice(0, 200)}"`);
    }
    function look() {                       // a look at the names during Find, and back to the same question
      tick("looks");
      const was = state() === "find" && promptText(), nums = badges().map(g => g.dataset.np + sign(g)).sort().join();
      press(SAY.look);
      if (state() !== "meet") throw new Stuck(`"${SAY.look}" leads to "${state()}"`);
      press(SAY.hide);
      if (state() !== "find") return;       // the part just missed was the last one: not possible, reported by the caller
      if (was && promptText() !== was) bad("finish", `after a look at the names, "${was}" became "${promptText()}"`);
      if (badges().map(g => g.dataset.np + sign(g)).sort().join() !== nums) bad("tap", "the numbers change after a look at the names");
      namesHidden();
    }

    // ---- taps
    function at(x, y, svg) {                // what is in front at this point of the window: a dot or number, a drawn part, or nothing
      const read = n => {
        if (!n || !svg.contains(n)) return null;
        const b = n.closest("[data-np]"), p = n.closest("[data-part]");
        return b ? { part: b.dataset.np, exact: true } : p && !(set.ignore || []).includes(p.dataset.part) ? { part: p.dataset.part } : null;
      };
      const front = read(document.elementFromPoint(x, y));        // asked first because the full list is slow in a detailed drawing
      if (front) return front;
      for (const n of document.elementsFromPoint(x, y)) { const a = read(n); if (a) return a; }
      return null;
    }
    const around = (x, y, d, n) => [...Array(n).keys()].map(k => [x + d * Math.cos(2 * Math.PI * k / n), y + d * Math.sin(2 * Math.PI * k / n)]);
    function bring(svg, fy) {               // scroll so that this height of the drawing is clear of the panel
      const r = svg.getBoundingClientRect(), y = r.top + fy * r.height, top = Math.max(0, panel.getBoundingClientRect().bottom);
      if (y < top + 14 || y > innerHeight - 14) window.scrollBy(0, y - (top + innerHeight) / 2);
      return svg.getBoundingClientRect();
    }
    function tapAt(svg, fx, fy, t = { part: "an empty place", how: "shape" }) {           // a real tap, at a place given as a fraction of the drawing
      const r = bring(svg, fy), x = r.left + fx * r.width, y = r.top + fy * r.height, n = document.elementFromPoint(x, y);
      if (!n || !host.contains(n)) { bad("tap", `something covers the place to tap for "${t.part}" (${t.how}): ${n ? n.className.baseVal || n.className || n.tagName : "nothing is there"}`); return; }
      n.dispatchEvent(new PointerEvent("click", { bubbles: true, cancelable: true, composed: true, clientX: x, clientY: y, detail: 1, pointerType: RUN.width < 768 ? "touch" : "mouse" }));
    }
    function tap(t) {
      tick("taps");
      if (t.how === "button") numberButtons().find(b => b.textContent === t.text).click(); else tapAt(t.svg, t.fx, t.fy, t);
    }
    // Every way to tap each part in the current Find round: its dot, its number, its number button, and up to two places
    // on its drawn shape that are clear of every other part by more than a finger's slip.
    function targets() {
      const list = [];
      const centre = (n, svg) => { const r = n.getBoundingClientRect(), s = svg.getBoundingClientRect(); return { svg, fx: (r.left + r.width / 2 - s.left) / s.width, fy: (r.top + r.height / 2 - s.top) / s.height }; };
      badges().forEach(g => {
        const svg = g.closest("svg"), dot = g.querySelector(".np-dot");
        if (dot) list.push({ part: g.dataset.np, how: "dot", ...centre(dot, svg) });
        list.push({ part: g.dataset.np, how: "number", text: sign(g), ...centre(g.querySelector(".np-num circle"), svg) });
      });
      numberButtons().forEach(b => list.push({ part: partAt.get(b.getAttribute("aria-label").replace(/^Part \d+: /, "")), how: "button", text: b.textContent }));
      return photo() ? list : list.concat(shapes());      // on a photo only the dots and numbers can be judged
    }
    const scanned = new Map();              // the same parts are numbered, in the same frame, each time: look for places once
    function shapes() {
      const key = badges().map(g => g.dataset.np).sort().join();
      if (!scanned.has(key)) scanned.set(key, svgs().flatMap(scan));
      const now = svgs();                   // the figure may have been drawn anew since
      return scanned.get(key).map(t => ({ ...t, svg: now[t.drawing] }));
    }
    function scan(svg, drawing) {
      const step = 8, found = {}, places = [], height = svg.getBoundingClientRect().height;
      for (let gy = step; gy < height; gy += step) {
        const r = bring(svg, gy / height);
        for (let gx = step; gx < r.width; gx += step) {
          const x = r.left + gx, y = r.top + gy, a = at(x, y, svg);
          if (!a || a.exact || (found[a.part] || 0) > 1) continue;
          if ([10, 7, 4].some(d => around(x, y, d, 12).some(([px, py]) => { const b = at(px, py, svg); return b && b.part !== a.part; }))) continue;
          found[a.part] = (found[a.part] || 0) + 1;
          places.push({ part: a.part, how: "shape", nth: `${drawing}.${found[a.part]}`, drawing, fx: gx / r.width, fy: gy / r.height });
        }
      }
      return places;
    }

    // ---- Find
    function asked() {                      // the item behind "Tap the X."
      const m = promptText().match(/^Tap (?:the|an?) (.+)\.$/);
      const it = m && set.items.find(i => [i.name].concat(i.also || []).some(w => low(w) === m[1]));
      if (!it) throw new Stuck(`cannot tell which part is asked: "${promptText()}"`);
      return it;
    }
    // One tap, judged here from the data and compared with what the page says. met: the items the learner has met.
    function judge(t, met) {
      const it = asked(), before = promptText(), right = accepts(it).includes(t.part), spot = `the ${t.how} of "${t.part}"`;
      tap(t);
      const missed = state() === "missed", short = note() === SAY.yesShort && state() === "name";       // the last one, when its line would name what is asked next
      const saidRight = !missed && (note().startsWith(SAY.yes) || short) && promptText() !== before;
      if (!missed && !saidRight) throw new Stuck(`"${before}" and a tap on ${spot}: no verdict ("${note()}")`);
      if (saidRight !== right) bad("tap", `"${before}" and a tap on ${spot} is judged ${saidRight ? "right" : "wrong"}`);
      if (saidRight) {
        if (!short && note() !== `${SAY.yes}${low(full(it))}. ${it.line}`) bad("tap", `"${before}" is confirmed as "${note()}"`);
        return true;
      }
      // The tapped part is named truthfully: by a name met so far that covers it, and by its own name if it has one.
      const owners = met.filter(i => accepts(i).includes(t.part)), own = owners.filter(i => same(i.mark, [t.part]));
      const said = note().match(/^You tapped (part of |one of )?(?:the|an?) (.+)\.$/), named = said && owners.find(i => low(i.name) === said[2]);
      const fits = owners.length
        ? named && (!own.length || own.includes(named)) && (said[1] || "") === (named.mark.length < 2 ? "" : named.whole ? "part of " : "one of ")
        : note().includes(set.items.some(i => i.mark.includes(t.part)) ? SAY.later : SAY.outside);
      if (!fits) bad("tap", `a tap on ${spot} is answered "${note()}"`);
      afterMiss(it);
      return false;
    }
    function afterMiss(it) {                // only the pieces that the name covers are marked
      tick("misses");
      const m = marked(), covers = it.any ? accepts(it) : it.mark, extra = uniq(lit().map(n => n.dataset.part)).filter(p => !m.includes(p));
      if (!(it.any ? m.every(p => covers.includes(p)) : same(m, covers))) bad("marks", `after a miss on "${it.name}" the page marks ${m.join(", ")}; the name covers ${covers.join(", ")}`);
      if (extra.length) bad("marks", `after a miss on "${it.name}", ${extra.join(", ")} lights up without being part of the answer`);
      if (it.any && /together/.test(promptText())) bad("marks", `examples of "${it.name}" are called one part: "${promptText()}"`);
      if (!small().includes(it.line)) bad("teach", `after a miss on "${it.name}" the page does not say what it is: "${small()}"`);
      (it.also || []).forEach(w => { if (!hasWord(`${promptText()} ${small()}`, w)) bad("teach", `after a miss on "${it.name}" the page leaves out its other name, ${w}`); });
      const number = sign(badges().find(g => g.dataset.np === m[0]));
      numberButtons().find(b => b.textContent === number).click();
      if (state() === "missed") throw new Stuck(`the marked part is not accepted after a miss on "${it.name}"`);
    }

    // ---- Name
    function visibleText(root) {            // also the words that only a screen reader says
      const found = [], w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
      while (w.nextNode()) {
        const p = w.currentNode.parentElement;
        if (w.currentNode.textContent.trim() && !p.closest("style, script, title, desc, defs") && p.checkVisibility({ visibilityProperty: true, opacityProperty: true })) found.push(w.currentNode.textContent);
      }
      return found.join(" ");
    }
    function nameOne(had, confirmed) {      // confirmed: the item that Find has just confirmed, if that is still on screen
      tick("names");
      const m = marked(), signs = badges().map(sign), line = note();
      if (confirmed && !line.startsWith("Yes")) bad("finish", `the last tap on "${confirmed.name}" is not confirmed`);
      const roots = [...block.children].filter(c => c !== panel).concat([...panel.querySelectorAll(".np-prompt, .np-left, .np-btns")]);
      const rest = roots.map(visibleText).join(" ");
      press(SAY.show);
      const it = set.items.find(i => promptText() === full(i) + ".");
      if (!it) throw new Stuck(`unknown name shown: "${promptText()}"`);
      if (!(it.any ? m.length === 1 && accepts(it).includes(m[0]) : same(m, it.mark))) bad("marks", `"${it.name}" is asked with ${m.join(", ")} marked`);
      if (signs.some(s => s !== "?")) bad("hidden", `a number stays on the drawing while "${it.name}" is asked`);
      const seen = t => [it.name].concat(it.also || []).find(w => hasWord(t, w));
      if (seen(rest)) bad("hidden", `"${seen(rest)}" can be read while it is asked: "${rest.slice(0, 200)}"`);
      if (seen(line)) bad("hidden", `"${line}" stands above the question for "${it.name}"`);
      press(had ? SAY.right : SAY.wrong);
    }

    // ---- whole runs. miss: the share of answers that are wrong; with mistakes, the learner also looks at the names now and
    // then, and always at least once in the run, so that every set has its looks checked whatever the random order
    function play(quick, miss, namesFirst) {
      if (quick) { enter(); press(SAY.quick); } else openGroup(0, namesFirst);
      let group = quick ? set.groups.length - 1 : 0, confirmed = null, ways = null, looked = false;
      for (let i = 0; i < MAX_STEPS; i++) {
        const s = state();
        if (s === "finished") {
          if (set.closing && note() !== set.closing) bad("finish", `the set ends without its closing line "${set.closing}"`);
          tick("runs"); leave(); return;
        }
        if (s === "meet") { if (!namesFirst) throw new Stuck("the names are shown without being asked for"); press(SAY.hide); }
        else if (s === "find") {
          if (Math.random() < miss / 3 || (miss && !looked)) { look(); looked = true; }
          ways = ways || targets();
          const it = asked(), wrong = Math.random() < miss, pick = ways.filter(t => accepts(it).includes(t.part) !== wrong);
          if (judge(pick[Math.floor(Math.random() * pick.length)], upTo(group))) confirmed = it;
        } else if (s === "name") { nameOne(Math.random() >= miss, confirmed); confirmed = null; }
        else if (s === "between") {         // the first button goes on
          const b = block.querySelector(".np-btns button");
          if (b.textContent.startsWith(SAY.next)) { group++; ways = null; }
          b.click();
        }
        else throw new Stuck(`unexpected screen: "${promptText()}"`);
      }
      throw new Stuck(`not finished after ${MAX_STEPS} steps`);
    }

    // ---- Meet: names large enough, and a tapped name lights up where it can be seen
    function meet(g) {
      openGroup(g, true);
      const items = groupItems(g);
      const texts = [...host.querySelectorAll(".np-lab.np-show text, .np-layer text")].filter(t => t.checkVisibility() && t.textContent.trim());
      if (texts.length < items.length) bad("size", `only ${texts.length} names are written on the picture for the ${items.length} in group ${g + 1}`);
      texts.forEach(t => {
        const c = t.getScreenCTM(), px = parseFloat(getComputedStyle(t).fontSize) * Math.hypot(c.c, c.d);
        tick("labels");
        if (px < MIN_PX - 0.05) bad("size", `"${t.textContent}" is ${px.toFixed(1)} px high on the picture`);
      });
      const onScreen = n => { const r = n.getBoundingClientRect(); return r.width + r.height > 0 && r.bottom > 0 && r.top < innerHeight; };
      [...block.querySelectorAll(".np-meet button")].forEach((b, i) => {
        const px = parseFloat(getComputedStyle(b).fontSize);
        if (px < MIN_PX) bad("size", `the list of names is ${px} px high`);
        b.scrollIntoView({ block: "nearest" });
        b.click();
        const drawn = [...lit().filter(n => !n.closest(".np-lab")), ...host.querySelectorAll(".np-ring")].filter(n => n.checkVisibility());
        if (!drawn.some(onScreen)) bad("lit", `tapping "${items[i].name}" in the list lights up nothing that is on screen`);
      });
      leave();
    }

    // ---- every way to tap every part, as a right answer and (in the last group, when all are numbered) as a wrong one
    function sweep(g) {
      const last = g === set.groups.length - 1, met = upTo(g), done = new Set();
      for (let round = 0, idle = 0; idle < 2; round++) {
        if (round === MAX_ROUNDS) throw new Stuck("not every part could be tapped");
        openGroup(g);
        const ways = targets(), before = done.size;
        if (!round) { numbersAgree(met, ways); emptyPlace(); }
        for (let n = 0; state() === "find"; n++) {
          if (n > MAX_STEPS) throw new Stuck("the round does not go on");
          const it = asked(), right = t => accepts(it).includes(t.part), key = t => [right(t) ? it.name : "wrong", t.part, t.how, t.nth].join("|");
          const fresh = t => !done.has(key(t));
          const t = (last && ways.find(t => !right(t) && fresh(t))) || ways.find(t => right(t) && fresh(t)) || ways.find(right);
          if (!t) throw new Stuck(`there is nothing to tap for "${it.name}"`);
          done.add(key(t));
          judge(t, met);
        }
        idle = done.size === before ? idle + 1 : 0;
        leave();
      }
    }
    function numbersAgree(met, ways) {      // each part has one number, the same on the drawing and on its button
      numbered(met).forEach(p => {
        const of = ways.filter(t => t.part === p && t.text), nums = uniq(of.map(t => t.text));
        if (!["number", "button"].every(how => of.some(t => t.how === how)) || nums.length !== 1) bad("tap", `"${p}" does not have one number, on the picture and on a button (${nums.join(", ") || "none"})`);
      });
    }
    function emptyPlace() {                 // a tap on nothing is answered, and not judged
      const svg = svgs()[0];
      for (const [fx, fy] of [[.02, .02], [.98, .02], [.02, .98], [.98, .98], [.5, .02]]) {
        const r = bring(svg, fy), x = r.left + fx * r.width, y = r.top + fy * r.height;
        if (at(x, y, svg) || around(x, y, 9, 12).some(([px, py]) => at(px, py, svg))) continue;
        const was = promptText(); tapAt(svg, fx, fy); tick("empty");
        if (promptText() !== was || marked().length || !note()) bad("tap", "a tap on an empty place is judged, or gets no reply");
        if (/no part/i.test(note())) bad("tap", `a tap beside the numbered parts is answered "${note()}", but other parts may be drawn there`);
        return;
      }
    }

    // ---- leaving at any screen puts the figure back as it was
    function leaving() {
      const look = () => {
        const c = host.cloneNode(true);
        c.querySelectorAll("[class]").forEach(n => { const k = [...n.classList].join(" "); if (k) n.setAttribute("class", k); else n.removeAttribute("class"); });
        return c.innerHTML;
      };
      const screens = {
        start: () => enter(), meet: () => openGroup(0, true), lit: () => { screens.meet(); block.querySelector(".np-meet button").click(); },
        find: () => openGroup(0), looking: () => { openGroup(0); press(SAY.look); },
        missed: () => { screens.find(); const it = asked(); tap(targets().find(t => !accepts(it).includes(t.part))); },
        name: () => { enter(); press(SAY.quick); }, shown: () => { screens.name(); press(SAY.show); },
      };
      enter(); leave();                     // the figure now shows the view that the practice needs
      const was = look();
      for (const k in screens) {
        screens[k]();
        if (k !== "start" && state() !== ({ lit: "meet", looking: "meet" }[k] || k)) throw new Stuck(`expected the screen "${k}", not "${state()}"`);
        leave(); tick("leaves");
        if (look() !== was) bad("leave", `the figure is not as it was after leaving at "${k}"`);
        if (is("np-on") || !panel.hidden || launch.parentNode.hidden || block.querySelector(".np-layer, .np-glow, .np-lab, .np-off, .fig-hot")) bad("leave", `something of the practice stays behind after leaving at "${k}"`);
      }
    }

    const attempt = (what, fn) => {
      const t = performance.now();
      try { fn(); } catch (e) {
        bad("finish", `${what}: ${e.message}`);
        if (!(e instanceof Stuck)) bad("errors", `${what}: ${e.stack}`);
        try { leave(); } catch (_) { /* reported above */ }
      }
      out.counts["ms " + what] = Math.round((out.counts["ms " + what] || 0) + performance.now() - t);
    };
    const times = (n, f) => [...Array(n).keys()].forEach(f);
    attempt("meet", () => times(set.groups.length, meet));
    attempt("taps", () => times(set.groups.length, sweep));
    attempt("run without mistakes", () => play(false, 0));
    attempt("run with names first", () => play(false, 0, true));
    times(3, i => attempt("run with mistakes", () => play(false, 0.3, i === 2)));
    attempt("from memory without mistakes", () => play(true, 0));
    times(4, () => attempt("from memory with mistakes", () => play(true, 0.25)));
    attempt("leaving", leaving);
    return out;
  }

  // A figure that can play by itself has to stand still during the practice, and go on playing afterwards.
  async function checkStill(fig, problems) {
    const launch = document.querySelector(`[data-np-figure="${fig.id}"]`), block = launch.closest(".fig-block"), host = block.querySelector("[data-figure]");
    const button = host && [...host.querySelectorAll("button")].find(b => b.textContent === SAY.play);
    if (!button) return false;
    const picture = () => host.querySelector("svg").innerHTML, moves = async () => { const was = picture(); await new Promise(r => setTimeout(r, 500)); return picture() !== was; };
    const bad = text => problems.push({ check: "still", text });
    button.click();
    if (!await moves()) bad("it does not move after Play is pressed");
    launch.click();
    if (await moves()) bad("it goes on moving during the practice");
    [...block.querySelectorAll("button")].find(b => b.textContent === SAY.leave).click();
    if (!await moves()) bad("it was playing before the practice and does not go on after it");
    button.click();
    if (await moves()) bad("it does not stop after the practice");
    return true;
  }

  addEventListener("load", async () => {
    const report = { sets: [], width: innerWidth, errors: window.PRACTICE_ERRORS };
    try {
      const data = JSON.parse(document.getElementById("lesson-data").textContent);
      data.figures.forEach(f => (f.practice || []).forEach((_, i) => report.sets.push(check(f, i))));
      for (const f of data.figures) if (f.practice) { const s = report.sets.find(x => x.figure === f.id); if (await checkStill(f, s.problems)) s.counts.still = 1; }
    } catch (e) { report.errors.push(String(e.stack || e)); }
    fetch(RUN.send, { method: "POST", body: JSON.stringify(report) });
  });
})();
