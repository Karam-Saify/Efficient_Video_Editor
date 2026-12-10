// Studio UI (H-0047). No framework. Every button is one op on timeline.json (POST /api/projects/{pid}/ops).
"use strict";

const T = {
  en: {
    "app.title": "Studio", "dev_only": "dev-only clip", "start.title": "Make a Short", "start.pick": "Choose a video",
    "start.spoken": "Spoken language", "lang.ar": "Arabic", "lang.en": "English", "lang.auto": "Detect",
    "start.go": "Upload", "tool.auto_edit": "Auto edit", "tool.captions": "Captions", "tool.zoom": "Auto zoom",
    "tool.remix": "Remix", "tool.undo": "Undo", "tool.redo": "Redo", "tool.export": "Export",
    "export.download": "Download MP4", "start.consent": "I own or have permission to use this footage.",
    "job.ingest": "Listening to the speech…", "job.preview": "Rendering preview…", "job.export": "Exporting 1080×1920…",
    "job.done": "Ready", "remix.loading": "Finding recipes that fit…", "remix.none": "No recipe fits this clip",
    "preset.clean": "Clean", "preset.bold_box": "Bold box", "preset.hook": "Hook",
    "intensity.low": "Low", "intensity.medium": "Medium", "intensity.high": "High",
    "note.import": "Imported {seconds} s, language {language}, {words} words",
    "note.auto_edit": "Cut fillers and pauses: {removed_s} s removed, now {seconds} s",
    "note.set_caption_style": "Caption style: {preset}",
    "note.auto_zoom": "Added {count} zooms ({intensity})",
    "note.apply_recipe": "Remixed with {recipe}: {seconds} s",
    "note.undo": "Undid: {what}", "note.redo": "Redid: {what}", "note.generic": "Changed",
    "error.generic": "Something went wrong", "export.done": "Exported {width}×{height}, {mb} MB",
    "tool.look": "Enhance lighting", "look.auto": "Auto", "look.brighter": "Brighter", "look.warm": "Warm",
    "look.cool": "Cool", "look.strength": "Strength", "look.before": "Before", "look.after": "After",
    "caption.style": "Style", "caption.position": "Position", "caption.animation": "Animation",
    "anim.none": "None", "anim.pop": "Pop", "anim.karaoke": "Word by word", "anim.fade": "Fade", "anim.slide_up": "Slide up",
    "note.set_caption_animation": "Caption animation: {anim} on {count} captions",
    "warn.verified_removed": "This cut removed {count} caption(s) you had checked; check them again",
    "position.auto": "Auto", "position.top": "Top", "position.middle": "Middle", "position.bottom": "Bottom",
    "note.set_look": "Lighting {look} {strength}%: mid-tones {gamma}, contrast {contrast}, because {why}",
    "note.set_caption_position": "Captions moved to the {position}: {why}",
    "note.auto_edit_pos": "Cut fillers and pauses: {removed_s} s removed, now {seconds} s; captions at the {position}",
    "why.dark": "the clip is dark", "why.flat": "the clip looks flat", "why.bright": "the clip is too bright",
    "why.ok": "the light was already good (light polish)", "why.brighter": "you asked for brighter",
    "why.warm": "you asked for a warmer look", "why.cool": "you asked for a cooler look",
    "why.pos_auto": "it has the least text already in the video", "why.pos_manual": "you chose it",
  },
  ar: {
    "app.title": "الاستوديو", "dev_only": "مقطع للتطوير فقط", "start.title": "اصنع فيديو قصيرًا",
    "start.pick": "اختر فيديو", "start.spoken": "لغة الكلام", "lang.ar": "العربية", "lang.en": "الإنجليزية",
    "lang.auto": "تلقائي", "start.go": "رفع", "tool.auto_edit": "مونتاج تلقائي", "tool.captions": "الترجمة",
    "tool.zoom": "تكبير تلقائي", "tool.remix": "ريمكس", "tool.undo": "تراجع", "tool.redo": "إعادة",
    "tool.export": "تصدير", "export.download": "تنزيل MP4", "start.consent": "أملك هذا الفيديو أو لدي إذن باستخدامه.",
    "job.ingest": "جارٍ الاستماع إلى الكلام…", "job.preview": "جارٍ تجهيز المعاينة…", "job.export": "جارٍ التصدير 1080×1920…",
    "job.done": "جاهز", "remix.loading": "جارٍ البحث عن وصفات مناسبة…", "remix.none": "لا توجد وصفة تناسب هذا المقطع",
    "preset.clean": "بسيط", "preset.bold_box": "صندوق عريض", "preset.hook": "جذّاب",
    "intensity.low": "خفيف", "intensity.medium": "متوسط", "intensity.high": "قوي",
    "note.import": "تم استيراد {seconds} ث، اللغة {language}، {words} كلمة",
    "note.auto_edit": "حذف الحشو والتوقفات: أُزيل {removed_s} ث، المدة الآن {seconds} ث",
    "note.set_caption_style": "نمط الترجمة: {preset}",
    "note.auto_zoom": "أُضيف {count} تكبير ({intensity})",
    "note.apply_recipe": "ريمكس بوصفة {recipe}: {seconds} ث",
    "note.undo": "تم التراجع: {what}", "note.redo": "تمت الإعادة: {what}", "note.generic": "تم التغيير",
    "error.generic": "حدث خطأ", "export.done": "تم التصدير {width}×{height}، {mb} ميغابايت",
    "tool.look": "تحسين الإضاءة", "look.auto": "تلقائي", "look.brighter": "أكثر سطوعًا", "look.warm": "دافئ",
    "look.cool": "بارد", "look.strength": "القوة", "look.before": "قبل", "look.after": "بعد",
    "caption.style": "النمط", "caption.position": "الموضع", "caption.animation": "الحركة",
    "anim.none": "بدون", "anim.pop": "قفزة", "anim.karaoke": "كلمة بكلمة", "anim.fade": "تلاشٍ", "anim.slide_up": "صعود",
    "note.set_caption_animation": "حركة الترجمة: {anim} على {count} سطرًا",
    "warn.verified_removed": "هذا القص أزال {count} من الترجمات التي راجعتَها؛ راجِعها مرة أخرى",
    "position.auto": "تلقائي", "position.top": "أعلى", "position.middle": "وسط", "position.bottom": "أسفل",
    "note.set_look": "الإضاءة {look} {strength}٪: الدرجات المتوسطة {gamma}، التباين {contrast}، لأن {why}",
    "note.set_caption_position": "نُقلت الترجمة إلى {position}: {why}",
    "note.auto_edit_pos": "حذف الحشو والتوقفات: أُزيل {removed_s} ث، المدة الآن {seconds} ث؛ الترجمة في {position}",
    "why.dark": "المقطع مظلم", "why.flat": "المقطع باهت", "why.bright": "المقطع ساطع جدًا",
    "why.ok": "الإضاءة جيدة أصلًا (تحسين خفيف)", "why.brighter": "طلبت سطوعًا أكثر",
    "why.warm": "طلبت مظهرًا أدفأ", "why.cool": "طلبت مظهرًا أبرد",
    "why.pos_auto": "فيه أقل نص موجود أصلًا في الفيديو", "why.pos_manual": "أنت اخترته",
    "recipe.R01": "نصيحة واحدة", "recipe.R02": "عرض منتج", "recipe.R03": "شهادة عميل", "recipe.R04": "قبل وبعد",
    "recipe.R05": "قائمة أشياء", "recipe.R06": "ترويج لعرض أو فعالية", "recipe.R07": "خلف الكواليس",
    "recipe.R08": "إجابة سؤال شائع", "recipe.R09": "قصة بمطلع جذّاب", "recipe.R10": "على طريقة الترند",
    "recipe.R12": "ثنائي اللغة عربي/إنجليزي", "recipe.photos_to_video": "من الصور إلى فيديو",
  },
};

const $ = (id) => document.getElementById(id);
const S = { ui: "en", pid: null, project: null, busy: false };
try { S.ui = localStorage.getItem("studio.ui") || ((navigator.language || "").startsWith("ar") ? "ar" : "en"); } catch (_) { /* storage blocked */ }

const LABELLED = new Set(["preset", "intensity", "look", "position", "recipe", "anim"]);
// A named thing (caption style, recipe, look...) in the UI language; EN only if that language has no name for it.
function label(kind, id, fallback) { return T[S.ui][`${kind}.${id}`] ?? T.en[`${kind}.${id}`] ?? fallback ?? id; }

function t(key, vars) {
  let s = T[S.ui][key] ?? T.en[key] ?? T[S.ui]["note.generic"];
  for (const [k, v] of Object.entries(vars || {})) {
    let val = v;
    if (v && typeof v === "object" && v.key) val = t(v.key, v.vars);
    else if (LABELLED.has(k)) val = label(k, v);
    if (S.ui === "ar" && /[A-Za-z]/.test(String(val))) val = `\u2068${val}\u2069`;  // FSI..PDI: Latin stays put in RTL
    s = s.replaceAll(`{${k}}`, val);
  }
  return s;
}

function applyLang() {
  document.documentElement.lang = S.ui;
  document.documentElement.dir = S.ui === "ar" ? "rtl" : "ltr";
  document.querySelectorAll("[data-t]").forEach((el) => { el.textContent = t(el.dataset.t); });
  $("lang").textContent = S.ui === "ar" ? "EN" : "عربي";
  if (!document.querySelector('input[name="spoken"]:checked')) document.querySelector(`input[value="${S.ui}"]`).checked = true;
  if (S.project) renderProject(S.project);
  if (S.lastNote) note(S.lastNote);
}

async function api(method, path, body) {
  const opt = { method };
  if (body instanceof FormData) opt.body = body;
  else if (body !== undefined) { opt.body = JSON.stringify(body); opt.headers = { "Content-Type": "application/json" }; }
  const r = await fetch(path, opt);
  const data = await r.json().catch(() => ({}));
  if (!r.ok) {
    const key = data.error && `error.${data.error.code}`;  // H-0050: coded errors with a UI text (auth, rate, consent)
    if (key && (T[S.ui][key] || T.en[key])) throw new Error(t(key));
    throw new Error((data.error && data.error.detail) || t("error.generic"));
  }
  return data;
}

function setProgress(f, msgKey) {
  $("bar").style.width = `${Math.round((f || 0) * 100)}%`;
  if (msgKey) $("status").textContent = t(msgKey);
}

async function poll(jid, msgKey) {
  for (;;) {
    const j = await api("GET", `/api/jobs/${jid}`);
    setProgress(j.progress, msgKey || j.message_key);
    if (j.status === "done") { setProgress(1, "job.done"); return j.result; }
    if (j.status === "error") throw new Error(j.error ? j.error.message : t("error.generic"));
    await new Promise((res) => setTimeout(res, 400));
  }
}

function setBusy(b) {
  S.busy = b;
  $("busy").hidden = !b;
  document.querySelectorAll(".tools button").forEach((el) => { el.disabled = b; });
  if (!b && S.project) { $("undo").disabled = !S.project.can_undo; $("redo").disabled = !S.project.can_redo; }
}

function renderProject(p) {
  S.project = p;
  $("devflag").hidden = !p.dev_only;
  $("undo").disabled = S.busy || !p.can_undo;
  $("redo").disabled = S.busy || !p.can_redo;
  const ol = $("versions");
  ol.replaceChildren(...p.versions.map((v) => {
    const li = document.createElement("li");
    li.textContent = t(v.note.key, v.note.vars);
    if (v.n === p.head) li.className = "head";
    return li;
  }));
  ol.start = 0;
  $("compare").hidden = !p.before;
  if (!p.before) S.compare = "after";
}

async function showPreview(p, jid) {
  if (p.preview.status === "ready") { loadVideo(p.preview.url); return; }
  const id = jid || p.preview.job_id || (await api("POST", `/api/projects/${p.id}/preview`)).job_id;
  const res = await poll(id, "job.preview");
  loadVideo(res.url);
}

// Before/after: "before" is the same edit without its look, rendered by the same path (usually already cached).
async function showCompare(which) {
  const p = S.project;
  S.compare = which;
  $("cmp-before").classList.toggle("on", which === "before");
  $("cmp-after").classList.toggle("on", which === "after");
  if (which === "after" || !p.before) { await showPreview(p); return; }
  if (p.before.url) { loadVideo(p.before.url); return; }
  const id = p.before.job_id || (await api("POST", `/api/projects/${p.id}/preview?variant=before`)).job_id;
  loadVideo((await poll(id, "job.preview")).url);
}

function lookCard() {
  const box = $("options");
  const lk = (S.project.summary && S.project.summary.look) || { preset: "auto", strength: 60 };
  const wrap = document.createElement("div");
  wrap.className = "card look";
  const chips = document.createElement("div");
  chips.className = "chips";
  const slider = document.createElement("input");
  slider.type = "range"; slider.min = "0"; slider.max = "100"; slider.step = "5"; slider.value = String(lk.strength);
  slider.id = "look-strength"; slider.setAttribute("aria-label", t("look.strength"));
  const val = document.createElement("output");
  val.textContent = `${slider.value}%`;
  let preset = lk.preset;
  ["auto", "brighter", "warm", "cool"].forEach((id) => {
    const b = document.createElement("button");
    b.type = "button"; b.textContent = label("look", id); b.className = id === preset ? "on" : "";
    b.addEventListener("click", () => { preset = id; doOp("set_look", { preset, strength: Number(slider.value) }); });
    chips.append(b);
  });
  slider.addEventListener("input", () => { val.textContent = `${slider.value}%`; });
  slider.addEventListener("change", () => doOp("set_look", { preset, strength: Number(slider.value) }));
  const row = document.createElement("label");
  row.className = "slider";
  const lab = document.createElement("span");
  lab.textContent = t("look.strength");
  row.append(lab, slider, val);
  wrap.append(chips, row);
  box.replaceChildren(wrap);
  box.hidden = false;
}

function captionCard() {
  const mk = (title, items) => {
    const sec = document.createElement("div");
    const h = document.createElement("p");
    h.className = "muted"; h.textContent = title;
    const chips = document.createElement("div");
    chips.className = "chips";
    items.forEach(([text, on, fn]) => {
      const b = document.createElement("button");
      b.type = "button"; b.textContent = text; b.className = on ? "on" : ""; b.addEventListener("click", fn);
      chips.append(b);
    });
    sec.append(h, chips);
    return sec;
  };
  const s = S.project.summary || {};
  const pos = s.caption_layout ? (s.caption_layout.auto ? "auto" : s.caption_layout.position) : null;
  const box = $("options");
  box.replaceChildren(
    mk(t("caption.style"), ["clean", "bold_box", "hook"].map((id) =>
      [label("preset", id), s.caption_style === id, () => doOp("set_caption_style", { preset: id })])),
    mk(t("caption.position"), ["auto", "top", "middle", "bottom"].map((id) =>
      [label("position", id), pos === id, () => doOp("set_caption_position", { position: id })])),
    mk(t("caption.animation"), ["none", "pop", "karaoke", "fade", "slide_up"].map((id) =>
      [label("anim", id), (s.caption_animation || "none") === id,
       () => doOp("set_caption_animation", { animation: id })])));
  box.hidden = false;
}

function loadVideo(url) {
  const v = $("video");
  if (v.getAttribute("src") !== url) { v.src = url; v.play().catch(() => {}); }
}

async function run(fn) {
  if (S.busy) return;
  setBusy(true);
  $("download").hidden = true;
  try { await fn(); } catch (e) { $("note").textContent = `⚠ ${e.message}`; S.lastNote = null; } finally { setBusy(false); }
}

function note(n) {  // H-0058: a `warn` (e.g. a cut removed a caption you checked) is shown after the note
  S.lastNote = n;
  $("note").textContent = t(n.key, n.vars) + (n.warn ? ` ⚠ ${t(n.warn.key, n.warn.vars)}` : "");
}

async function afterChange(r) {
  S.compare = "after";
  $("cmp-before").classList.remove("on"); $("cmp-after").classList.add("on");
  note(r.note);
  renderProject(r.project);
  await showPreview(r.project, r.job_id);
}

const doOp = (op, params) => run(async () => {
  $("options").hidden = true;
  await afterChange(await api("POST", `/api/projects/${S.pid}/ops`, { op, params: params || {} }));
});

function options(items) {
  const box = $("options");
  box.replaceChildren(...items.map(([label, onClick]) => {
    const b = document.createElement("button");
    b.type = "button"; b.textContent = label; b.addEventListener("click", onClick);
    return b;
  }));
  box.hidden = false;
}

async function upload() {
  const f = $("file").files[0];
  if (!f) return;
  const fd = new FormData();
  fd.append("file", f);
  fd.append("spoken_language", document.querySelector('input[name="spoken"]:checked').value);
  fd.append("ui_language", S.ui);
  fd.append("consent", $("consent").checked ? "true" : "false");  // H-0050: the server refuses without it
  $("start").hidden = true; $("edit").hidden = false;
  await run(async () => {
    const r = await api("POST", "/api/projects", fd);
    S.pid = r.project_id;
    history.replaceState(null, "", `#${S.pid}`);
    const p = await poll(r.job_id, "job.ingest");
    renderProject(p);
    note(p.versions[0].note);
    await showPreview(p);
  });
}

async function resume(pid) {
  S.pid = pid;
  $("start").hidden = true; $("edit").hidden = false;
  await run(async () => { const p = await api("GET", `/api/projects/${pid}`); renderProject(p);
    note(p.versions.find((v) => v.n === p.head).note); await showPreview(p); });
}

function wire() {
  $("lang").addEventListener("click", () => {
    S.ui = S.ui === "ar" ? "en" : "ar";
    try { localStorage.setItem("studio.ui", S.ui); } catch (_) { /* storage blocked */ }
    $("options").hidden = true;  // option chips were labelled in the old language
    applyLang();
  });
  const canGo = () => { $("go").disabled = !$("file").files[0] || !$("consent").checked; };
  $("file").addEventListener("change", () => { $("filename").textContent = $("file").files[0]?.name || ""; canGo(); });
  $("consent").addEventListener("change", canGo);
  $("go").addEventListener("click", upload);
  document.querySelector('[data-tool="auto_edit"]').addEventListener("click", () => doOp("auto_edit"));
  document.querySelector('[data-tool="captions"]').addEventListener("click", captionCard);
  document.querySelector('[data-tool="look"]').addEventListener("click", lookCard);
  $("cmp-before").addEventListener("click", () => run(() => showCompare("before")));
  $("cmp-after").addEventListener("click", () => run(() => showCompare("after")));
  document.querySelector('[data-tool="zoom"]').addEventListener("click", () =>
    options(["low", "medium", "high"].map((id) => [label("intensity", id), () => doOp("auto_zoom", { intensity: id })])));
  document.querySelector('[data-tool="remix"]').addEventListener("click", () => run(async () => {
    $("status").textContent = t("remix.loading");
    const rows = await api("GET", `/api/projects/${S.pid}/remix`);
    $("status").textContent = rows.length ? "" : t("remix.none");
    options(rows.map((r) => [`${label("recipe", r.recipe, r.title)} · ${r.seconds}s`, () => doOp("apply_recipe", { recipe: r.recipe })]));
  }));
  $("undo").addEventListener("click", () => run(async () => afterChange(await api("POST", `/api/projects/${S.pid}/undo`))));
  $("redo").addEventListener("click", () => run(async () => afterChange(await api("POST", `/api/projects/${S.pid}/redo`))));
  $("export").addEventListener("click", () => run(async () => {
    const { job_id } = await api("POST", `/api/projects/${S.pid}/export`);
    const r = await poll(job_id, "job.export");
    $("dl").href = `${r.url}?download=1`;
    $("download").hidden = false;
    note({ key: "export.done", vars: { width: r.width, height: r.height, mb: (r.size_bytes / 1e6).toFixed(1) } });
  }));
}

wire();
applyLang();
if (location.hash.length > 1) resume(location.hash.slice(1));
