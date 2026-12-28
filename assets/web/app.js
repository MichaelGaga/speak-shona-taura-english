// Taura on your phone: the same course, served by Taura on your PC. Progress is kept on the PC.
"use strict";
const $app = document.getElementById("app");
let BOOT = null, D = localStorage.getItem("taura-direction"), S = {}, TAB = "today";
const QUESTION_KINDS = ["pick", "talk", "turn", "build", "type"];
const TABS = [["today", "sun"], ["sounds", "sound"], ["vocab", "book"], ["grammar", "blocks"], ["speaking", "chat"],
  ["flash", "cards"], ["wordbank", "words"]];
const TINTS = { sound: ["#eaf0fe", "#2352e8"], book: ["#efe9fd", "#6b46d9"], blocks: ["#e4f6ef", "#13805c"],
  clock: ["#fdeee2", "#c25a12"], chat: ["#e4f6ef", "#13805c"], cards: ["#fdeee2", "#c25a12"] };

// -- helpers -------------------------------------------------------------------------------------
function esc(t) { return String(t ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c])); }
function icon(name) { return `<svg class="ic" viewBox="0 0 24 24"><path d="${BOOT.icons[name] || ""}"/></svg>`; }
function fmt(t, o) { return String(t).replace(/\{(\w+)\}/g, (_, k) => (k in o ? o[k] : `{${k}}`)); }
async function get(path, q = {}) {
  const r = await fetch(path + "?" + new URLSearchParams({ d: D, ...q }));
  if (!r.ok) throw new Error(path + " " + r.status);
  return r.json();
}
async function post(path, body) {
  const r = await fetch(path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ d: D, ...body }) });
  return r.json();
}
function info() { return BOOT.directions[D]; }
function target() { return info().target; }
function ui() { return info().ui; }
function flag(lang) { return `/img/flag-${lang}.png`; }

// voice: the recording made with the app, or the phone's own voice
let audio = new Audio();
function say(text, lang) {
  if (!text) return;
  const q = [].concat(Array.isArray(text) ? text : [[lang, text]]);
  let i = 0;
  const next = () => {
    if (i >= q.length) return;
    const [lg, t] = q[i++];
    audio.pause();
    audio = new Audio("/voice?" + new URLSearchParams({ lang: lg, text: t }));
    audio.onended = next;
    audio.onerror = () => {
      if ("speechSynthesis" in window) {
        const u = new SpeechSynthesisUtterance(t);
        u.lang = lg === "sn" ? "sn-ZW" : "en-GB";
        u.onend = next;
        speechSynthesis.cancel();
        speechSynthesis.speak(u);
      } else next();
    };
    audio.play().catch(() => audio.onerror());
  };
  next();
}

// -- start ---------------------------------------------------------------------------------------
async function start() {
  BOOT = await (await fetch("/api/boot")).json();
  if (!D || !BOOT.directions[D]) D = null;
  if (!D) return picker();
  await shell("today");
}

function picker() {
  const ask = BOOT.ask;
  const tiles = ["sn2en", "en2sn"].map(d => {
    const i = BOOT.directions[d];
    const go = i.ui === "sn" ? "Tanga" : "Start", listen = i.ui === "sn" ? "Teerera" : "Listen";
    return `<div class="ptile">
      <img class="flag" src="${flag(i.ui)}" alt="">
      <div class="name">${esc(i.from_name)}</div>
      <div class="pill"><img src="${flag(i.target)}" alt="">${esc(BOOT.say[d][1].split(". ")[1] || "")}</div>
      <div class="row" style="width:100%">
        <button class="btn grow" data-listen="${d}">${icon("speaker")} ${listen}</button>
        <button class="btn primary grow" data-go="${d}">${go} ${icon("right")}</button>
      </div></div>`;
  }).join("");
  $app.innerHTML = `<div class="pick">
    <div class="brand" style="align-self:flex-start"><img src="/img/logo.png" alt="">Taura</div>
    <div class="ask"><img src="/img/bird.svg" alt="">
      <div class="bubble"><b>${esc(ask[0][1])}</b><span class="muted">${esc(ask[1][1])}</span>
      <div><button class="btn plain" id="askp">${icon("speaker")}</button></div></div></div>
    ${tiles}
    <p class="small">Unogona kuchinja gare gare · You can switch later</p></div>`;
  document.getElementById("askp").onclick = () => say(ask);
  $app.querySelectorAll("[data-listen]").forEach(b => b.onclick = () => say(BOOT.say[b.dataset.listen][1], BOOT.say[b.dataset.listen][0]));
  $app.querySelectorAll("[data-go]").forEach(b => b.onclick = async () => {
    D = b.dataset.go;
    localStorage.setItem("taura-direction", D);
    await post("/api/direction", {});
    shell("today");
  });
}

// -- the shell: top bar, page, tabs ----------------------------------------------------------------
let STATE = null;
async function shell(tab) {
  STATE = await get("/api/state");
  S = STATE.strings;
  TAB = tab;
  const i = info();
  $app.innerHTML = `<div class="top">
      <div class="brand"><img src="/img/logo.png" alt="">Taura</div>
      <button class="dir" id="dir"><img src="${flag(i.ui)}" alt=""><img src="${flag(i.target)}" alt="">${esc(i.to_name)}</button>
      <div class="streak"><img src="/img/flame-${STATE.streak > 0 ? "on" : "off"}.png" alt="">${STATE.streak}</div>
    </div><main id="page"></main>
    <nav class="tabs">${TABS.map(([t, ic]) => `<button data-tab="${t}" class="${t === tab ? "on" : ""}">${icon(ic)}<span>${esc(S[t === "wordbank" ? "words" : t])}</span></button>`).join("")}</nav>`;
  document.getElementById("dir").onclick = () => { localStorage.removeItem("taura-direction"); D = null; picker(); };
  $app.querySelectorAll("[data-tab]").forEach(b => b.onclick = () => shell(b.dataset.tab));
  const page = document.getElementById("page");
  window.scrollTo(0, 0);
  if (tab === "today") return today(page);
  if (tab === "wordbank") return wordbank(page);
  if (tab === "flash") return flashcards(page);
  return skill(page, tab);
}

function itile(name) {
  const [bg, fg] = TINTS[name] || TINTS.sound;
  return `<div class="itile" style="background:${bg};color:${fg}">${icon(name)}</div>`;
}

function today(page) {
  const n = STATE.next;
  let h = `<h1>${esc(S.today)}</h1>
    <div class="hero"><div class="kicker">${esc(n.kicker)}</div><div class="t">${esc(n.title)}</div>
      <div class="muted why">${esc(n.why)}</div>
      <div class="row" style="margin-top:14px"><button class="btn primary" id="go">${icon("play")} ${esc(S.start)}</button>
      <span class="muted">${n.mins} ${esc(S.min)}</span></div><img class="bird" src="/img/bird.svg" alt=""></div>`;
  if (STATE.mistakes && n.kind !== "review")
    h += `<div class="card row"><div class="grow"><h3>${esc(fmt(S.why_review, { n: STATE.mistakes }))}</h3></div>
      <button class="btn" id="rev">${esc(S.start)}</button></div>`;
  h += `<h2>${esc(S.your_skills)}</h2><div class="grid2">` + STATE.skills.map(k => `
    <button class="tile" data-skill="${k.key}">${itile(k.icon)}<h3>${esc(k.name)}</h3><div class="small">${esc(k.sub)}</div>
      <div class="muted" style="margin-top:8px">${esc(k.done < k.total ? fmt(S.level_of, { n: k.done + 1, t: k.total }) : fmt(S.score, { r: k.done, t: k.total }))}</div>
      <div class="bar"><i style="width:${100 * k.done / k.total}%"></i></div></button>`).join("") + `</div>`;
  page.innerHTML = h;
  document.getElementById("go").onclick = async () => play(await get("/api/next"));
  const rv = document.getElementById("rev");
  if (rv) rv.onclick = async () => play(await get("/api/practice", { kind: "again" }));
  page.querySelectorAll("[data-skill]").forEach(b => b.onclick = () => shell(b.dataset.skill));
}

async function skill(page, key) {
  const k = await get("/api/skill", { skill: key });
  let h = `<div class="row">${itile(k.icon)}<div class="grow"><h1>${esc(k.name)}</h1><div class="muted">${esc(k.sub)}</div></div>
    <h2>${k.done} / ${k.total}</h2></div>`;
  if (k.done === 0)
    h += `<div class="card"><h3>${esc(S.check_title)}</h3><p class="muted">${esc(S.check_sub)}</p>
      <button class="btn" id="chk">${icon("target")} ${esc(S.check_btn)}</button></div>`;
  h += `<div class="card" style="padding:8px">` + k.rows.map((r, i) => `
    <div class="level ${r.state}"><div class="dot">${r.state === "done" ? "✓" : i + 1}</div>
      <div class="grow"><div class="lt">${esc(r.title)}</div><div class="small">${esc(r.sub)}</div></div>
      <button class="btn ${r.state === "current" ? "primary" : ""}" data-lid="${r.lid}">${esc(S[r.state === "current" ? "start" : r.state === "done" ? "do_again" : "open"])}</button>
    </div>`).join("") + `</div>`;
  page.innerHTML = h;
  const c = document.getElementById("chk");
  if (c) c.onclick = async () => play(await get("/api/check", { skill: key }));
  page.querySelectorAll("[data-lid]").forEach(b => b.onclick = async () => play(await get("/api/lesson", { id: b.dataset.lid })));
}

async function wordbank(page) {
  const data = await get("/api/words");
  let saved = new Set(data.saved), only = false;
  page.innerHTML = `<h1>${esc(S.words)}</h1><p class="muted">${esc(S.words_sub)}</p>
    <input type="search" id="q" placeholder="${esc(S.search)}">
    <div class="chips"><button id="all" class="on">${esc(S.all_words)}</button><button id="sv"></button>
    <button class="btn primary" id="prac" style="margin-left:auto">${icon("play")} ${esc(S.saved_btn)}</button></div>
    <div id="list"></div>`;
  const list = page.querySelector("#list"), q = page.querySelector("#q");
  const paint = () => {
    page.querySelector("#sv").textContent = fmt(S.saved_n, { n: saved.size });
    page.querySelector("#sv").classList.toggle("on", only);
    page.querySelector("#all").classList.toggle("on", !only);
    page.querySelector("#prac").disabled = !saved.size;
    const t = q.value.trim().toLowerCase();
    const shown = data.words.filter(w => (!only || saved.has(w.word)) && (!t || w.word.toLowerCase().includes(t) || w.meaning.toLowerCase().includes(t)));
    list.innerHTML = shown.length ? shown.map((w, i) => `<div class="word"><div class="grow"><div class="w">${esc(w.word)}</div>
      <div>${esc(w.meaning)}</div>${w.mine ? `<span class="chip" style="background:var(--orange-soft);color:var(--orange)">${esc(S.my_word)}</span>` : ""}
      ${w.tip ? `<div class="small">${esc(w.tip)}</div>` : ""}</div>
      <button class="icon-btn" data-play="${i}">${icon("speaker")}</button>
      <button class="icon-btn ${saved.has(w.word) ? "on" : ""}" data-save="${i}">${icon("bookmark")}</button></div>`).join("")
      : `<p class="muted">${esc(S.nothing_found)}</p>`;
    list.querySelectorAll("[data-play]").forEach(b => b.onclick = () => say(shown[b.dataset.play].word, target()));
    list.querySelectorAll("[data-save]").forEach(b => b.onclick = async () => {
      const w = shown[b.dataset.save].word;
      const r = await post("/api/save", { word: w });
      r.saved ? saved.add(w) : saved.delete(w);
      paint();
    });
  };
  q.oninput = paint;
  page.querySelector("#all").onclick = () => { only = false; paint(); };
  page.querySelector("#sv").onclick = () => { only = true; paint(); };
  page.querySelector("#prac").onclick = async () => play(await get("/api/practice", { kind: "saved" }));
  paint();
}

async function flashcards(page) {
  const data = await get("/api/flash");
  let editing = null;
  const colours = { new: ["var(--blue-soft)", "var(--blue)"], learning: ["var(--orange-soft)", "var(--orange)"], known: ["var(--green-soft)", "var(--green)"] };
  page.innerHTML = `<div class="row">${itile("cards")}<div class="grow"><h1>${esc(S.flash)}</h1><div class="muted">${esc(S.flash_sub)}</div></div></div>
    <div class="grid3" style="margin-top:12px">${["new", "learning", "known"].map(k => `<div class="card" style="margin:0;padding:12px">
      <div class="stat" style="color:${colours[k][1]}">${data.counts[k]}</div><div class="small">${esc(S["st_" + k])}</div></div>`).join("")}</div>
    <div class="grid2" style="margin-top:12px"><button class="btn primary" id="study" ${data.due ? "" : "disabled"}>${icon("play")} ${esc(data.due ? fmt(S.study_n, { n: data.due }) : S.study_none)}</button>
      <button class="btn" id="quiz" ${data.cards.length ? "" : "disabled"}>${icon("target")} ${esc(S.quiz)}</button></div>
    <div class="card"><h3 id="ft">${esc(S.add_card)}</h3>
      <label class="f">${esc(S.field_sn)}</label><input type="text" id="sn" autocapitalize="off">
      <label class="f">${esc(S.field_en)}</label><input type="text" id="en" autocapitalize="off">
      <label class="f">${esc(S.field_note)}</label><input type="text" id="note">
      <label class="check"><input type="checkbox" id="bank" checked> ${esc(S.also_bank)}</label>
      <button class="btn primary wide" id="add">${icon("check")} ${esc(S.add_btn)}</button>
      <button class="btn plain wide" id="cancel" hidden>${esc(S.cancel)}</button>
      <div class="fmsg" id="msg"></div><div class="small">${esc(S.flash_tip)}</div></div>
    <div class="card"><h3>${esc(fmt(S.my_cards, { n: data.cards.length }))}</h3>
      <div id="list">${data.cards.length ? data.cards.map((c, i) => `<div class="word" data-edit="${i}"><div class="grow">
        <div class="w">${esc(c.word)}</div><div class="small">${esc(c.meaning)}</div><div class="small">${esc(c.next)}</div></div>
        <span class="chip" style="background:${colours[c.status][0]};color:${colours[c.status][1]}">${esc(S["st_" + c.status])}</span>
        <button class="icon-btn" data-play="${i}">${icon("speaker")}</button><button class="icon-btn" data-del="${i}">${icon("x")}</button>
        </div>`).join("") : `<p class="muted">${esc(S.no_cards)}</p>`}</div></div>`;
  const $ = id => page.querySelector("#" + id);
  const reset = () => { editing = null; ["sn", "en", "note"].forEach(k => $(k).value = ""); $("bank").checked = true;
    $("ft").textContent = S.add_card; $("add").lastChild.textContent = " " + S.add_btn; $("cancel").hidden = true; };
  $("add").onclick = async () => {
    const body = { sn: $("sn").value.trim(), en: $("en").value.trim(), note: $("note").value.trim(), bank: $("bank").checked };
    if (!body.sn || !body.en) { $("msg").style.color = "var(--red)"; $("msg").textContent = S.need_both; return; }
    if (editing) await post("/api/flash/edit", { id: editing, ...body }); else await post("/api/flash/add", body);
    flashcards(page);
  };
  $("cancel").onclick = reset;
  $("study").onclick = async () => play(await get("/api/flash/study"));
  $("quiz").onclick = async () => play(await get("/api/flash/quiz"));
  page.querySelectorAll("[data-edit]").forEach(r => r.onclick = e => {
    if (e.target.closest("button")) return;
    const c = data.cards[r.dataset.edit];
    editing = c.id; $("sn").value = c.sn; $("en").value = c.en; $("note").value = c.note; $("bank").checked = c.bank;
    $("ft").textContent = S.save_changes; $("add").lastChild.textContent = " " + S.save_changes; $("cancel").hidden = false;
    $("sn").scrollIntoView({ behavior: "smooth", block: "center" });
  });
  page.querySelectorAll("[data-play]").forEach(b => b.onclick = () => say(data.cards[b.dataset.play].word, target()));
  page.querySelectorAll("[data-del]").forEach(b => b.onclick = async () => {
    const c = data.cards[b.dataset.del];
    if (!confirm(fmt(S.delete_q, { w: c.word }))) return;
    await post("/api/flash/delete", { id: c.id });
    flashcards(page);
  });
}

// -- the lesson player --------------------------------------------------------------------------------
let P = null;
function play(item) {
  if (!item.cards || !item.cards.length) return;
  P = { ...item, cards: item.cards.slice(), i: 0, answers: {}, right: 0, note: null, returnTab: TAB };
  window.scrollTo(0, 0);
  document.getElementById("page").innerHTML = `<div class="ptop"><div class="grow"><div class="kicker">${esc(item.kicker)}</div>
      <h2 style="margin:4px 0">${esc(item.title)}</h2></div><button class="btn" id="close">${esc(S.close)}</button></div>
    <div class="pbar"><div class="bar"><i id="pb"></i></div><span class="small" id="pc"></span></div><div class="lcard" id="lc"></div>`;
  document.getElementById("close").onclick = () => shell(P.returnTab);
  show();
}

function asked() { return P.cards.filter(c => QUESTION_KINDS.includes(c.kind)).length; }
function card() { return P.cards[P.i]; }

function show() {
  const n = P.cards.length;
  document.getElementById("pb").style.width = `${100 * Math.min(P.i, n) / n}%`;
  document.getElementById("pc").textContent = `${Math.min(P.i + 1, n)} / ${n}`;
  const lc = document.getElementById("lc");
  if (P.i >= n) return doneCard(lc);
  const c = card();
  lc.innerHTML = (KINDS[c.kind] || (() => ""))(c) + `<div class="nav"><button class="btn plain" id="back" ${P.i ? "" : "disabled"}>${esc(S.back)}</button>
    <button class="btn primary" id="next">${esc(S.continue)}</button></div>`;
  document.getElementById("back").onclick = () => { if (P.i > 0) { P.i--; show(); } };
  document.getElementById("next").onclick = forward;
  (WIRE[c.kind] || (() => {}))(c, lc);
}

function setNext(on) { document.getElementById("next").disabled = !on; }

function forward() {
  if (P.i >= P.cards.length) {
    if (P.next) return get("/api/next").then(play);
    return shell(P.returnTab);
  }
  P.i++;
  if (P.i === P.cards.length) finish();
  else show();
}

async function finish() {
  const body = { item_id: P.item_id, right: P.right, total: asked() };
  if (P.item_id.startsWith("check:")) {
    body.checked_ok = [];
    for (let k = 0; k < P.cards.length; k++) {
      const c = P.cards[k];
      if (c.check && P.answers[k] === c.answer) body.checked_ok.push(c.lid); else break;
    }
  }
  const r = await post("/api/finish", body);
  P.note = r.note;
  show();
}

function askAgain(c) {
  if (c.check || c.again) return;
  const a = { ...c, again: true };
  if (a.kind === "build") a.pieces = a.pieces.slice().reverse();
  P.cards.push(a);
}

function doneCard(lc) {
  const t = P.item_id.startsWith("flash") ? S.flash_done : P.item_id.startsWith("practice") ? S.set_done
    : P.item_id.startsWith("check:") ? S.check_title : S.lesson_done;
  const a = asked();
  lc.innerHTML = `<div class="done-ic">${icon("check")}</div><h1 style="text-align:center">${esc(t)}</h1>
    ${a ? `<p class="muted" style="text-align:center">${esc(fmt(S.lesson_done_sub, { r: P.right, t: a }))}</p>` : ""}
    ${P.note ? `<h3 style="text-align:center">${esc(P.note)}</h3>` : ""}
    <div class="nav"><span></span><button class="btn primary" id="next">${esc(P.next ? S.next_up : S.back_to_path)}</button></div>`;
  document.getElementById("next").onclick = forward;
}

function partsHtml(parts, side, big) {
  return `<span class="parts ${big ? "big" : ""}">` + parts.map(p => {
    const hot = p.startsWith("*"), t = p.replace(/^\*/, "").trim();
    return t ? `<span class="${hot ? side : ""}">${esc(t)}</span>` : "";
  }).join("") + `</span>`;
}
function joined(parts) { return parts.map(p => p.replace(/^\*/, "")).join("").trim(); }
function playBtn(text, lang, id) { return `<button class="btn" id="${id || "pl"}" data-text="${esc(text)}" data-lang="${lang}">${icon("speaker")} ${esc(S.play)}</button>`; }
function wirePlay(lc) { lc.querySelectorAll("[data-text]").forEach(b => b.onclick = () => say(b.dataset.text, b.dataset.lang)); }
function timeline(tl) { return tl ? `<div class="tl">${tl.map(([k, p, e]) => `<div><small>${esc(S[k])}</small><b>${esc(p)}</b><span class="small">${esc(e)}</span></div>`).join("")}</div>` : ""; }
function optionsHtml(c) { return c.options.map((o, k) => `<button class="opt" data-k="${k}">${esc(o)}</button>`).join("") + `<div id="fb"></div>`; }

function wireOptions(c, lc) {
  const paint = k => {
    lc.querySelectorAll(".opt").forEach((b, j) => { b.disabled = true; if (j === c.answer) b.classList.add("right"); else if (j === k) b.classList.add("wrong"); });
    const ok = k === c.answer;
    const txt = c.why ? (ok ? fmt(S.right_why, { why: c.why }) : fmt(S.wrong_why, { a: c.options[c.answer], why: c.why }))
      : (ok ? S.right : fmt(S.wrong, { a: c.options[c.answer] }));
    lc.querySelector("#fb").innerHTML = `<div class="fb ${ok ? "ok" : "no"}">${esc(txt)}</div>`;
    setNext(true);
  };
  if (P.i in P.answers) return paint(P.answers[P.i]);
  setNext(false);
  lc.querySelectorAll(".opt").forEach(b => b.onclick = () => {
    const k = +b.dataset.k;
    P.answers[P.i] = k;
    const ok = k === c.answer;
    if (ok) P.right++;
    if (c.key && !c.sound) post("/api/mistake", { word: c.key, ok, item_id: P.item_id });
    if (!ok) askAgain(c);
    paint(k);
    document.getElementById("pc").textContent = `${P.i + 1} / ${P.cards.length}`;
  });
}

const KINDS = {
  sound: c => `<div class="kicker">${esc(S.say_aloud)}</div><div class="big">${esc(c.big)}</div><div class="meaning">${esc(c.label)}</div>
    ${playBtn(target() === "sn" ? c.big : c.label.split(",")[0].trim(), target())}<div class="tip">${esc(c.tip)}</div>`,
  word: c => `<div class="kicker">${esc(S.new_word)}</div><div class="bigword">${esc(c.word)}</div>
    <div class="meaning">${esc(c.meaning)}</div>${playBtn(c.word, target())}<div class="tip">${esc(c.tip)}</div>`,
  pick: c => `<div class="kicker">${esc({ what_means: S.what_means, how_say: S.how_say, listen_pick: S.listen_pick }[c.mode])}</div>
    ${c.again ? `<div class="muted">${esc(S.repeat_note)}</div>` : ""}${c.prompt ? `<div class="bigword">${esc(c.prompt)}</div>` : ""}
    ${c.speak ? playBtn(c.speak, target()) : ""}${optionsHtml(c)}`,
  talk: c => `<div class="kicker">${esc(fmt(S.says, { who: c.who }))}</div><div class="say">${esc(c.line)}</div>
    <details><summary class="muted">${esc(S.show_meaning)}</summary><p>${esc(c.meaning)}</p></details>${playBtn(c.line, target())}
    <h3>${esc(c.prompt)}</h3>${optionsHtml(c)}`,
  rule: c => {
    const [b, bm, a, am] = c.pairs[0];
    return `<div class="kicker">${esc(S.rule_kicker)}</div><div class="rule">${esc(c.rule)}</div>
      <div class="when"><span class="k">${esc(S.use_when).toUpperCase()}</span>${esc(c.when)}</div>${timeline(c.timeline)}
      <div class="pair"><div>${partsHtml(b, "old", true)}<div class="muted">${esc(bm)}</div></div><span class="arrow">→</span>
      <div>${partsHtml(a, "new", true)}<div class="muted">${esc(am)}</div></div>
      <button class="icon-btn" data-text="${esc(joined(a))}" data-lang="${target()}">${icon("speaker")}</button></div>
      ${c.pairs.length > 1 ? `<div class="kicker">${esc(S.same_pattern)}</div>` + c.pairs.slice(1).map(([b2, bm2, a2, am2]) =>
        `<div class="prow"><div>${partsHtml(b2, "old")}<span class="m">${esc(bm2)}</span></div><span class="arrow">→</span>
        <div>${partsHtml(a2, "new")}<span class="m">${esc(am2)}</span></div>
        <button class="icon-btn" data-text="${esc(joined(a2))}" data-lang="${target()}">${icon("speaker")}</button></div>`).join("") : ""}
      ${c.note ? `<div class="muted">${esc(c.note)}</div>` : ""}`;
  },
  turn: c => `<div class="kicker">${esc(S.your_turn)}</div>${c.again ? `<div class="muted">${esc(S.repeat_note)}</div>` : ""}
    <div class="pair">${partsHtml(c.parts, "old", true)}<span class="meaning">= ${esc(c.meaning)}</span></div>
    <h3 style="font-size:20px">${esc(c.ask)}</h3>${c.rule ? `<div class="rchip">${esc(S.rule_chip)}: ${esc(c.rule)}</div>` : ""}${optionsHtml(c)}`,
  build: c => `<div class="kicker">${esc(S.build_kicker)}</div>${c.again ? `<div class="muted">${esc(S.repeat_note)}</div>` : ""}
    <h1>${esc(fmt(S.say_this, { x: c.say }))}</h1>${timeline(c.timeline)}
    <div class="kicker m">${esc(S.your_answer)}</div><div class="slots" id="slots"></div>
    <div class="row"><span class="kicker m grow">${esc(S.tap_pieces)}</span><button class="btn plain" id="undo">${esc(S.undo)}</button></div>
    <div class="pieces">${c.pieces.map((p, k) => `<button data-p="${k}">${esc(p)}</button>`).join("")}</div><div id="fb"></div>`,
  flash: c => `<div class="kicker">${esc(S.what_mean)}</div><div class="bigword">${esc(c.word)}</div>${playBtn(c.word, target())}
    <div id="rev" hidden><div class="meaning" style="font-size:24px;font-weight:600">${esc(c.meaning)}</div>
      ${c.tip ? `<div class="tip">${esc(fmt(S.your_note, { n: c.tip }))}</div>` : ""}
      <h3 style="text-align:center;margin:12px 0 8px">${esc(S.how_well)}</h3>
      <div class="grades">${[["again", "red", S.again], ["hard", "", S.hard], ["got", "green", S.got_it]].map(([g, k, name]) =>
        `<div><button class="btn ${k}" data-g="${g}">${esc(name)}</button><div class="small">${esc(c.when ? c.when[g] : "")}</div></div>`).join("")}</div></div>
    <button class="btn primary" id="show">${esc(S.show_answer)}</button>`,
  type: c => `<div class="kicker">${esc(S.type_it)}</div>${c.again ? `<div class="muted">${esc(S.repeat_note)}</div>` : ""}
    <h3>${esc(S.type_ask)}</h3><div class="meaning" style="font-size:24px;font-weight:600">${esc(c.prompt)}</div>
    <div class="row"><input type="text" id="typed" autocapitalize="off" autocomplete="off"><button class="btn primary" id="chk">${esc(S.check)}</button></div><div id="fb"></div>`,
};

function norm(x) { return x.toLowerCase().replace(/\u2019/g, "'").replace(/^[\s.?!]+|[\s.?!]+$/g, "").split(/\s+/).join(" "); }

const WIRE = {
  sound: (c, lc) => wirePlay(lc), word: (c, lc) => wirePlay(lc), rule: (c, lc) => wirePlay(lc),
  pick: (c, lc) => { wirePlay(lc); wireOptions(c, lc); },
  talk: (c, lc) => { wirePlay(lc); wireOptions(c, lc); },
  turn: (c, lc) => wireOptions(c, lc),
  build: (c, lc) => {
    let built = P.answers[P.i] ? P.answers[P.i].built.slice() : [];
    const paint = () => {
      const res = P.answers[P.i];
      lc.querySelector("#slots").innerHTML = built.map(k => `<span>${esc(c.pieces[k])}</span>`).join("")
        + (res && res.ok ? `<span class="meaning" style="background:none">= ${esc(c.text)}</span>` : "");
      lc.querySelectorAll("[data-p]").forEach(b => b.disabled = built.includes(+b.dataset.p) || !!res);
      lc.querySelector("#undo").disabled = !built.length || !!res;
      if (res) {
        lc.querySelector("#fb").innerHTML = `<div class="fb ${res.ok ? "ok" : "no"}">${esc(res.ok ? fmt(S.right_why, { why: c.why })
          : fmt(S.wrong_why, { a: `${c.text} (${c.answer.join(" + ")})`, why: "" }))}</div>`;
        setNext(true);
      } else setNext(false);
    };
    lc.querySelectorAll("[data-p]").forEach(b => b.onclick = () => {
      built.push(+b.dataset.p);
      if (built.length === c.answer.length) {
        const ok = built.map(k => c.pieces[k]).join("\u0000") === c.answer.join("\u0000");
        P.answers[P.i] = { ok, built: built.slice() };
        if (ok) P.right++; else askAgain(c);
        document.getElementById("pc").textContent = `${P.i + 1} / ${P.cards.length}`;
        if (ok) say(c.text, target());
      }
      paint();
    });
    lc.querySelector("#undo").onclick = () => { built.pop(); paint(); };
    paint();
  },
  flash: (c, lc) => {
    wirePlay(lc);
    const done = P.i in P.answers;
    lc.querySelector("#rev").hidden = !done;
    lc.querySelector("#show").hidden = done;
    setNext(done);
    lc.querySelector("#show").onclick = () => { lc.querySelector("#rev").hidden = false; lc.querySelector("#show").hidden = true; };
    lc.querySelectorAll("[data-g]").forEach(b => { b.disabled = done; b.onclick = async () => {
      P.answers[P.i] = b.dataset.g;
      await post("/api/flash/grade", { id: c.id, grade: b.dataset.g });
      forward();
    }; });
  },
  type: (c, lc) => {
    const box = lc.querySelector("#typed");
    const paint = () => {
      const r = P.answers[P.i];
      box.value = r.typed; box.disabled = true; lc.querySelector("#chk").disabled = true;
      lc.querySelector("#fb").innerHTML = `<div class="fb ${r.ok ? "ok" : "no"}">${esc(r.ok ? S.right : fmt(S.wrong, { a: c.answer }))}</div>`;
      setNext(true);
      say(c.answer, target());
    };
    const check = () => {
      if (!box.value.trim() || P.i in P.answers) return;
      const ok = norm(box.value) === norm(c.answer);
      P.answers[P.i] = { ok, typed: box.value };
      if (ok) P.right++; else askAgain(c);
      document.getElementById("pc").textContent = `${P.i + 1} / ${P.cards.length}`;
      paint();
    };
    if (P.answers[P.i]) return paint();
    setNext(false);
    lc.querySelector("#chk").onclick = check;
    box.onkeydown = e => { if (e.key === "Enter") check(); };
    box.focus();
  },
};

start().catch(e => { $app.innerHTML = `<p class="loading">Taura isn't reachable. Check Taura is open on your PC.<br><small>${esc(e.message)}</small></p>`; });
