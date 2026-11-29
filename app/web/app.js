// Studio UI (H-0047). No framework. Every button is one op on timeline.json (POST /api/projects/{pid}/ops).
"use strict";

const T = {
  en: {
    "app.title": "Studio", "dev_only": "dev-only clip", "start.title": "Make a Short", "start.pick": "Choose a video",
    "start.spoken": "Spoken language", "lang.ar": "Arabic", "lang.en": "English", "lang.auto": "Detect",
    "start.go": "Upload", "tool.auto_edit": "Auto edit", "tool.captions": "Captions", "tool.zoom": "Auto zoom",
    "tool.remix": "Remix", "tool.undo": "Undo", "tool.redo": "Redo", "tool.export": "Export",
    "export.download": "Download MP4",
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
  },
  ar: {
    "app.title": "الاستوديو", "dev_only": "مقطع للتطوير فقط", "start.title": "اصنع فيديو قصيرًا",
    "start.pick": "اختر فيديو", "start.spoken": "لغة الكلام", "lang.ar": "العربية", "lang.en": "الإنجليزية",
    "lang.auto": "تلقائي", "start.go": "رفع", "tool.auto_edit": "مونتاج تلقائي", "tool.captions": "الترجمة",
    "tool.zoom": "تكبير تلقائي", "tool.remix": "ريمكس", "tool.undo": "تراجع", "tool.redo": "إعادة",
    "tool.export": "تصدير", "export.download": "تنزيل MP4",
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
  },
};

const $ = (id) => document.getElementById(id);
const S = { ui: "en", pid: null, project: null, busy: false };
try { S.ui = localStorage.getItem("studio.ui") || ((navigator.language || "").startsWith("ar") ? "ar" : "en"); } catch (_) { /* storage blocked */ }

function t(key, vars) {
  let s = T[S.ui][key] ?? T.en[key] ?? T[S.ui]["note.generic"];
  for (const [k, v] of Object.entries(vars || {})) {
    let val = v;
    if (v && typeof v === "object" && v.key) val = t(v.key, v.vars);
    else if (k === "preset" || k === "intensity") val = T[S.ui][`${k}.${v}`] ?? v;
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
  if (S.lastNote) $("note").textContent = t(S.lastNote.key, S.lastNote.vars);
}

async function api(method, path, body) {
  const opt = { method };
  if (body instanceof FormData) opt.body = body;
  else if (body !== undefined) { opt.body = JSON.stringify(body); opt.headers = { "Content-Type": "application/json" }; }
  const r = await fetch(path, opt);
  const data = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error((data.error && data.error.detail) || t("error.generic"));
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
}

async function showPreview(p, jid) {
  if (p.preview.status === "ready") { loadVideo(p.preview.url); return; }
  const id = jid || p.preview.job_id || (await api("POST", `/api/projects/${p.id}/preview`)).job_id;
  const res = await poll(id, "job.preview");
  loadVideo(res.url);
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

function note(n) { S.lastNote = n; $("note").textContent = t(n.key, n.vars); }

async function afterChange(r) {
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
  $("file").addEventListener("change", () => { $("filename").textContent = $("file").files[0]?.name || ""; $("go").disabled = !$("file").files[0]; });
  $("go").addEventListener("click", upload);
  document.querySelector('[data-tool="auto_edit"]').addEventListener("click", () => doOp("auto_edit"));
  document.querySelector('[data-tool="captions"]').addEventListener("click", () =>
    options(["clean", "bold_box", "hook"].map((id) => [t(`preset.${id}`), () => doOp("set_caption_style", { preset: id })])));
  document.querySelector('[data-tool="zoom"]').addEventListener("click", () =>
    options(["low", "medium", "high"].map((id) => [t(`intensity.${id}`), () => doOp("auto_zoom", { intensity: id })])));
  document.querySelector('[data-tool="remix"]').addEventListener("click", () => run(async () => {
    $("status").textContent = t("remix.loading");
    const rows = await api("GET", `/api/projects/${S.pid}/remix`);
    $("status").textContent = rows.length ? "" : t("remix.none");
    options(rows.map((r) => [`${r.title} · ${r.seconds}s`, () => doOp("apply_recipe", { recipe: r.recipe })]));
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
