// Caption editor (H-0050, ADR-0029 R3). Loaded after app.js; uses its globals (T, t, $, S, api, run, doOp, applyLang).
// Each Save is one `edit_caption` op: the server snaps the times to frames, keeps captions inside their slot
// (no overlap, inside the video) and marks the caption human_verified. Undo/redo are the normal History buttons.
"use strict";

Object.assign(T.en, {
  "tool.caption_edit": "Edit captions", "cap.save": "Save", "cap.play": "Play", "cap.start": "Start (s)",
  "cap.end": "End (s)", "cap.verified": "checked by you", "cap.none": "There are no captions to edit",
  "cap.limits": "between {lo} s and {hi} s",
  "note.edit_caption": "Caption fixed: “{text}” ({start}–{end} s)",
  "error.E_AUTH": "Open the Studio link that has ?t= in it", "error.E_RATE": "Too many requests; wait a moment",
  "error.E_CONSENT": "Tick the permission box first",
});
Object.assign(T.ar, {
  "tool.caption_edit": "تعديل الترجمة", "cap.save": "حفظ", "cap.play": "تشغيل", "cap.start": "البداية (ث)",
  "cap.end": "النهاية (ث)", "cap.verified": "راجعتَها بنفسك", "cap.none": "لا توجد ترجمة لتعديلها",
  "cap.limits": "بين {lo} ث و {hi} ث",
  "note.edit_caption": "صُحّحت الترجمة: «{text}» ({start}–{end} ث)",
  "error.E_AUTH": "افتح رابط الاستوديو الذي يحتوي على ?t=", "error.E_RATE": "طلبات كثيرة؛ انتظر قليلًا",
  "error.E_CONSENT": "ضع علامة على مربع الإذن أولًا",
});

const sec = (ms) => (ms / 1000).toFixed(2);

function capRow(c) {
  const row = document.createElement("div");
  row.className = "caprow";
  row.dataset.id = c.id;
  const text = document.createElement("input");
  text.type = "text"; text.value = c.text; text.maxLength = 120; text.className = "captext";
  text.dir = "auto";  // the browser follows the first strong character, like libass does when it renders
  if (c.dir === "rtl") text.lang = "ar";
  text.setAttribute("aria-label", c.id);
  const num = (val, key, min, max) => {
    const el = document.createElement("input");
    el.type = "number"; el.step = "0.01"; el.min = sec(min); el.max = sec(max); el.value = sec(val);
    el.dir = "ltr"; el.inputMode = "decimal"; el.setAttribute("aria-label", t(key));
    return el;
  };
  const start = num(c.start_ms, "cap.start", c.min_start_ms, c.max_end_ms);
  const end = num(c.end_ms, "cap.end", c.min_start_ms, c.max_end_ms);
  const play = document.createElement("button");
  play.type = "button"; play.textContent = t("cap.play");
  play.addEventListener("click", () => { const v = $("video"); v.currentTime = c.start_ms / 1000; v.play().catch(() => {}); });
  const save = document.createElement("button");
  save.type = "button"; save.textContent = t("cap.save"); save.className = "primary";
  save.addEventListener("click", async () => {
    await doOp("edit_caption", { caption_id: c.id, text: text.value,
      start_ms: Math.round(Number(start.value) * 1000), end_ms: Math.round(Number(end.value) * 1000) });
    captionEditor();  // reopen with the server's snapped values
  });
  const meta = document.createElement("p");
  meta.className = "muted";
  meta.textContent = t("cap.limits", { lo: sec(c.min_start_ms), hi: sec(c.max_end_ms) })
    + (c.human_verified ? ` · ✓ ${t("cap.verified")}` : "");
  const times = document.createElement("div");
  times.className = "captimes";
  times.append(start, end, play, save);
  row.append(text, times, meta);
  return row;
}

async function captionEditor() {
  if (!S.pid) return;
  const box = $("options");
  const data = await api("GET", `/api/projects/${S.pid}/captions`);
  const wrap = document.createElement("div");
  wrap.className = "card capedit";
  if (!data.captions.length) wrap.textContent = t("cap.none");
  else wrap.append(...data.captions.map(capRow));
  box.replaceChildren(wrap);
  box.hidden = false;
}

document.querySelector('[data-tool="caption_edit"]').addEventListener("click", () => run(captionEditor));
applyLang();  // label the new button in the current language
