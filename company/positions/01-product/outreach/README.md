# Outreach kit: Founding Creator pilot (ADR-0023) · S-26 · product-lead
Version: OK-v0.1 · Status: DRAFT for Founder + creative-lead (tone) + assurance-lead (consent) · 2026-11-28
Serves: ROADMAP M1 1.1 (real Arabic footage for the golden/eval set) and M5 (pilot with a real audience, early signal). Cost line at the end.
Personas: P2 (Arabic explainer creator, E0 hypothesis) and P3 (small store, E0 hypothesis). P1 = the Founder's own store, already partner #1, so no outreach needed.

## 0. Rules for the sender (the Operator or the Founder)
1. **Gate (ADR-0023, CONSENT_KIT §0):** nothing is sent as footage and nothing is ingested before the partner has signed CK-v0.1 and an RR row exists. These messages only start the conversation; they ask for NO clips.
2. Send the consent kit (`company/positions/05-assurance/CONSENT_KIT.md` §1 Arabic or §2 English) together with the intake form only AFTER the partner says yes.
3. Fill `<...>` placeholders by hand. Never paste a partner's name, phone or handle into git (DATA_POLICY).
4. Personal one-to-one messages only. No bulk send, no scraping, no group spam. ≤ 5 partners at day 1 (CONSENT_KIT §5).
5. Do not send the pilot to anyone whose clips show children or unlicensed music (CONSENT_KIT promises).
6. **Claude-privacy gate (CONSENT_KIT §5 item 6, UNVERIFIED by Assurance):** until the Founder confirms the training setting is OFF on the Claude account, the consent text names Anthropic as a processor that may read spoken text and stills. Confirm before the first partner signs.
7. Write the real form-tool name where the kit has a placeholder.

## 1. What we may and may not say (checked against `docs/CAPABILITIES.md`, generated 2026-11-23 state)
| We may say (rendered today) | We must NOT say (not rendered, or not proven) |
|---|---|
| Arabic captions burned in, 3 caption styles (clean, bold box, hook) | "Perfect Arabic captions": Arabic ASR is failing (STATE blocker, Founder S1, ADR-0022). Say "we check the words with you" |
| Trim and cut to a target length (e.g. 30/45/58 s), vertical 1080x1920 | Music, sound effects, transitions, B-roll, stickers, speed ramps, beat sync, auto face-follow crop, text overlays (all `n` in CAPABILITIES) |
| Simple punch-in zoom | "AI makes it viral" or any view/engagement promise (E0, no data) |
| 2 or more versions per clip, you choose | "Fully automatic": in the pilot a human (us) is in the loop |
| Free pilot, stop any time, deletion on request | Any future price, "free forever", or a paid tier (no pricing evidence, E0) |
| Anthropic's Claude may read the spoken text and a few stills, never the whole video (per consent kit) | "Your data never leaves our machines": false, 4 processors are named in the kit |

Footage types: P2 talking-head clips are in scope. P3 product clips without speech: only captions-free trims and zoom today, so we say "simple edits".

## 2. Lebanese Arabic templates (Arabic script, dialect)
Placeholders: `<الاسم>` first name · `<القناة>` their page/channel · `<مين عرّفنا>` mutual contact · `<اسمي>` sender.

### AR-1 Cold (WhatsApp)
مرحبا <الاسم>، أنا <اسمي>. شفت محتوى <القناة> وعجبني. عم نبني أداة بتعمل مونتاج لفيديوهات قصيرة بالعربي (ترجمة محروقة على الفيديو، قصّ على المدة، نسختين أو أكتر ليختار منهن). عم نجرّب مع كم صانع محتوى، ببلاش تمامًا وبدون أي التزام. إذا مهتم/ة، بخبّرك شو بنطلب وشو بتاخد، وإذا لأ، ولا يهمّك. بتحب أشرحلك بدقيقتين؟

### AR-2 Warm intro (WhatsApp, via a mutual contact)
مرحبا <الاسم>، <مين عرّفنا> حكالي عنك. أنا <اسمي>، عم نبني أداة مونتاج فيديوهات قصيرة بالعربي وبدنا نجرّبها على فيديوهات حقيقية. بنعمل لك نسختين أو أكتر من فيديو من عندك (ترجمة وقصّ وشي بسيط)، وإنت بتختار الأحسن وبتقلّنا شو ما عجبك. كلّه ببلاش، وبتوقف وقت ما بدّك. بتحب نحكي دقيقتين هالأسبوع؟

### AR-3 Follow-up (after 3 to 4 days of silence; send once only)
مرحبا <الاسم>، بس تذكير لطيف برسالتي الماضية عن تجربة المونتاج المجانية. ما في أي ضغط. إذا الوقت مش مناسب قلّي وما بزعّجك مرة تانية. وإذا بدّك، بنبعتلك شرح مختصر عن شو بنطلب وكيف منحمي فيديوهاتك.

### AR-4 Instagram DM, cold (shorter)
أهلين <الاسم>! عم نجرّب أداة مونتاج فيديوهات قصيرة بالعربي مع كم صانع محتوى، ببلاش وبدون التزام (ترجمة على الفيديو، قصّ على المدة، نسختين لتختار). بتحب أبعتلك التفاصيل؟

### AR-5 Instagram DM, warm intro
أهلين <الاسم>، <مين عرّفنا> نصحني أحكيك. عم نبني أداة مونتاج للفيديوهات القصيرة بالعربي وبدنا رأيك الصريح على نسخ بنعملها من فيديو من عندك. مجاني وإنت بتتحكم بكل شي. بتحب أبعتلك الشرح؟

### AR-6 Instagram DM, follow-up (send once)
أهلين <الاسم>، رجعت بس أتأكد إذا وصلتك رسالتي. إذا مش مهتم/ة، ولا يهمّك أبدًا. وإذا بدّك التفاصيل قلّي.

### AR-7 Reply when they say yes (before any clip)
حلو كتير، شكرًا <الاسم>! قبل ما تبعتلي أي فيديو، لازم تقرا وتوافق على ورقة الموافقة (فيها كل شي: مين بيشوف الفيديو، كم يوم منخلّيه، وكيف بتحذفه). بتختار كل إذن لحاله وما في شي مفعّل مسبقًا. بتحب بالعربي أو بالإنكليزي؟ <أرفق CK-v0.1 + استمارة الشريك>

## 3. English templates
### EN-1 Cold (WhatsApp)
Hi <name>, I'm <my name>. I came across <channel> and liked it. We're building a tool that edits short videos in Arabic (burned-in captions, trimmed to a target length, two or more versions to choose from). We're trying it with a handful of creators, completely free and with no commitment. If you're interested I'll tell you exactly what we ask and what you get; if not, no worries at all. Can I explain in two minutes?

### EN-2 Warm intro (WhatsApp, via a mutual contact)
Hi <name>, <mutual contact> mentioned you. I'm <my name>; we're building a short-video editing tool for Arabic and want to test it on real videos. We make two or more versions of a clip of yours (captions, cuts, a simple zoom), you pick the best and tell us what you didn't like. It's free and you can stop any time. Do you have two minutes this week?

### EN-3 Follow-up (after 3 to 4 days of silence; once only)
Hi <name>, a gentle nudge on my earlier message about the free editing pilot. No pressure. If now isn't a good time just say so and I won't message again. If you'd like, I can send a short note on what we ask and how we protect your videos.

### EN-4 Instagram DM, cold
Hi <name>! We're trying a short-video editing tool for Arabic with a few creators: free, no commitment (captions on video, cut to length, two versions to choose from). Want the details?

### EN-5 Instagram DM, warm intro
Hi <name>, <mutual contact> suggested I reach out. We're building an Arabic short-video editor and want your honest opinion on edits we make from one of your clips. Free, and you stay in control. Shall I send the details?

### EN-6 Instagram DM, follow-up (once)
Hi <name>, just checking my message reached you. If it's not for you, completely fine. If you'd like the details, say the word.

### EN-7 Reply when they say yes (before any clip)
Great, thanks <name>! Before you send any video, please read and agree to the consent sheet (who sees your clips, how long we keep them, how to delete). You tick each permission separately; nothing is pre-ticked. Arabic or English? <attach CK-v0.1 + partner intake form>

Count: 3 variants (cold, warm, follow-up) x 2 channels x 2 languages = 12 templates, plus 2 "yes" replies.

## 4. One-page partner offer (send after the partner says yes, with the consent kit)

### English
**Founding Creator Program: free Arabic short-video editing pilot** (offer OK-v0.1; consent text CK-v0.1 governs)

**What you get**
- Two or more edited versions of your clips, vertical 1080x1920, with Arabic captions burned in, trimmed to a length you choose (for example 30, 45 or 58 s), and a simple zoom where it helps.
- You choose the version you prefer and tell us what to fix. We re-edit based on your corrections.
- A say in what we build. Founding partners' feedback decides what we improve first.
- Everything is **free**. No payment, no card, no later bill for the pilot.

**What we ask (about 1 to 2 hours of your time in total, spread over the pilot)**
- A few clips (raw or already published) and a short note about your business and audience (intake form).
- Your opinion on each version (feedback form): what you liked, disliked, whether you would publish it, and whether you would ever pay for something like this. Honest "no" answers help us most.
- Check the captions: our Arabic speech recognition is not reliable on dialect yet, so we ask you to correct the words.

**What we do not do or promise**
- We do not publish anything on your accounts. You publish, or not.
- No music, sound effects, transitions or B-roll yet. No promise of views, growth or engagement.
- Edits are made with a human in the loop; this is a pilot, not a finished product. We may be slow or get things wrong.
- No promise of future free access or a future price.

**Your data, in short (the full text is the consent kit; it wins if anything here differs)**
- Service itself needs no extra permission. You separately tick: (1) evaluation, (2) product development, (3) future model training, which is OFF by default and unused: we train no model now and will ask again first.
- Others who see your data: our form tool, GitHub/Codespaces (Microsoft), Anthropic's Claude (spoken text and a few stills, never the whole video), and WhatsApp/DM (Meta). We sell nothing and share with nobody else.
- We keep clips and everything derived at most **90 days** from receipt, then delete everywhere. Only anonymous totals remain.
- Delete or withdraw any time by sending **DELETE** or **WITHDRAW 1/2/3** with your code on WhatsApp/DM. We delete within 7 days and confirm.
- You confirm the clips are yours (or you have permission), that everyone seen or heard agreed, no children under 18, and you tell us about any music.

**Next step:** reply "yes" and your language; we send the consent sheet and intake form. Nothing is processed until you sign.

### العربية (لهجة لبنانية مبسّطة، مطابقة للإنكليزية)
**برنامج الشركاء المؤسسين: تجربة مجانية لمونتاج الفيديو القصير بالعربي** (عرض OK-v0.1؛ نص الموافقة CK-v0.1 هو المرجع)

**شو بتاخد**
- نسختين أو أكتر من مقاطعك، عمودي 1080×1920، بترجمة عربية محروقة على الفيديو، مقصوصة على المدة اللي بتختارها (مثلًا 30 أو 45 أو 58 ثانية)، وزوم بسيط وين بيفيد.
- بتختار النسخة اللي بتعجبك وبتقلّنا شو لازم نصلّح، وبنعيد المونتاج على ملاحظاتك.
- رأيك بيأثّر على شو منبني. ملاحظات الشركاء المؤسسين بتحدّد شو منحسّن أول.
- كل شي **ببلاش**. ما في دفع ولا بطاقة ولا فاتورة بعدين على التجربة.

**شو بنطلب (حوالي ساعة لساعتين من وقتك بالمجموع، موزّعة على التجربة)**
- كم مقطع (خام أو منشور) ونبذة قصيرة عن نشاطك وجمهورك (استمارة الشريك).
- رأيك بكل نسخة (استمارة الملاحظات): شو عجبك وشو لأ، إذا بتنشرها، وإذا بتدفع يومًا على شي متل هيدا. الجواب الصريح «لأ» بيفيدنا كتير.
- مراجعة الترجمة: التعرّف الآلي على الكلام بالعربي لسا مش موثوق باللهجات، فبنطلب منك تصحّح الكلمات.

**شو ما منعمل وما منوعد**
- ما منسخ شي على حساباتك. إنت بتنشر أو لأ.
- ما في موسيقى ولا مؤثرات ولا انتقالات ولا لقطات إضافية لسا. ما في وعد بمشاهدات أو نمو أو تفاعل.
- المونتاج بيتم بمراجعة بشرية؛ هي تجربة مش منتج جاهز. ممكن نتأخّر أو نغلط.
- ما في وعد بوصول مجاني بالمستقبل ولا بسعر معيّن.

**بياناتك باختصار (النص الكامل بورقة الموافقة، وهو الأساس إذا اختلف شي)**
- الخدمة نفسها ما بتحتاج أذونات إضافية. بتختار كل إذن لحاله: (1) التقييم، (2) تطوير المنتج، (3) تدريب نماذج مستقبلًا، وهو **مطفّى افتراضيًا** وغير مستعمل: ما منتدرّب أي نموذج هلّق وبنسألك قبل.
- مين غيرنا بيشوف بياناتك: أداة الاستمارة، GitHub/Codespaces (مايكروسوفت)، Claude من Anthropic (النص المنطوق وصور ثابتة قليلة، مش الفيديو كامل)، وواتساب أو الرسائل الخاصة (ميتا). ما منبيع شي وما منعطي حدا غيرهم.
- منحتفظ بالمقاطع وكل ما استخرجناه منها **90 يوم كحدّ أقصى** من الاستلام، وبعدها منحذف من كل مكان. بتبقى بس أرقام إجمالية مجهولة.
- بتحذف أو بتسحب إذن بأي وقت بكلمة **«احذف»** أو **«اسحب 1/2/3»** مع رمزك عالواتساب أو الرسائل. منحذف خلال 7 أيام ومنأكّدلك.
- بتؤكد إنو المقاطع إلك (أو معك إذن)، وإنو كل شخص بيظهر أو بيُسمع موافق، وما في أطفال تحت 18، وبتخبرنا إذا في موسيقى.

**الخطوة الجاية:** ردّ بـ«إي» ولغتك، وبنبعتلك ورقة الموافقة والاستمارة. ما منعالج أي شي قبل ما توقّع.

## 5. Consistency check against CONSENT_KIT CK-v0.1 (product self-check; Assurance confirms)
| Element | Kit | Offer |
|---|---|---|
| 3 separate permissions, #3 OFF/unused | §1/§2 | yes |
| 4 processors named | form tool, GitHub/Codespaces, Anthropic, WhatsApp/DM | same 4 |
| Anthropic sees text + few stills, not full video | yes | same |
| 90 days from receipt, delete everywhere, anonymous totals remain | yes | same |
| DELETE / WITHDRAW 1-2-3 + code, 7 days, no email | yes | same |
| Warranty: clips theirs, everyone agreed, no minors, music declared | yes | same |
| Free, optional, stop any time | yes | yes |
Kit wins on any difference. Law 81/2018 note and [LAWYER] items are in the kit and are not repeated here.

## 6. Cost line and kill criteria
- Cost: tokens 0 (templates written, no pipeline run). Founder time: about 20 min to review and personalise, about 5 min per partner for sending and replies. Compute 0. Money $0 (no paid ads, no tools).
- Traceability: M1 1.1 (real Arabic clips for the eval set) and M5 (pilot, early); ADR-0023 target 5 partners, 20-30 videos, 5 jobs. Business claims here (creators will want this, would pay) are **E0**.
- Kill/stop criteria (proposed, Founder to confirm): of the first 8 messages sent, 0 yes replies after 7 days, or no partner can supply a rights-clear clip with speech, then stop outreach and rewrite the offer (not send more). If any partner asks for money, music or a publish promise, do not agree; log it as a scope request in SCOPE_LOG.
- Assumptions (new IDs, E0): OA-1 Lebanese creators answer a personal WhatsApp/DM from an unknown sender; OA-2 "free, 1-2 hours" is a fair trade; OA-3 partners will correct captions. Pilot day-10 review is 2026-12-03 (ADR-0023).
