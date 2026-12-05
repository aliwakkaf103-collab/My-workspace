# حالة الصوت والكلام — Voice and Speech Status

> التاريخ: 2026-12-05. المصدر: الكود في `main` عند الالتزام `64bee44`
> (تم التحقق من كل ادعاء أدناه مقابل هذا الالتزام؛ انظر «ملاحظات المراجعة»).
> الخلاصة بجملة: تسجيل الرسائل الصوتية وتفريغها يعمل في الكود، أما
> الاستماع للرد (القراءة الصوتية) فمكتوب في الكود لكنه معطّل في الواجهة
> بشارة «قريبًا» لأنه لم ينجح حيًّا بعد.

## 1. الرسائل الصوتية: تسجيل وتفريغ

- **زر الميكروفون في صندوق كتابة المحادثة.** اضغط مرة للتسجيل واضغط
  مرة تانية للإيقاف؛ وزر X أو مفتاح Escape يلغي التسجيل ويرمي المقطع
  بلا تفريغ. المصدر: `apps/web/src/voice/VoiceRecorderButton.tsx`
  (تم التحقق: الدالة `VoiceRecorderButton`، `cancel()` ودالة `onKey`
  لمفتاح Escape، و`onstop` يتخطى التفريغ عند الإلغاء).
- **النص يروح على صندوق الكتابة أولًا.** بعد التفريغ ينزل النص العربي
  في صندوق الكتابة لتراجعه قبل الإرسال؛ ما ينرسل لحاله.
  المصدر: `apps/web/src/screens/ConversationsScreen.tsx` (السطور
  حول 1521) و`apps/web/src/voice/VoiceRecorderButton.tsx`
  (تم التحقق: معالج `onText` في `ConversationsScreen.tsx` يضيف النص
  إلى `content` فقط، والإرسال يتم من `handleSend`).
- **التفريغ يتم على الخادم.** المقطع ينرسل إلى
  `POST /api/v1/chat/transcribe`، والخادم يبعته إلى Gemini
  (النموذج `gemini-3.5-flash-lite`) الذي يفرّغه حرفيًّا بلغته الأصلية،
  وغالبًا عربية شامية/سورية. المصدر:
  `apps/api/app/main.py` (السطور حول 3531) و
  `packages/providers/providers/voice.py` (`TRANSCRIBE_PROMPT`).
  (تم التحقق: `transcribe_voice` في `main.py` السطر 3531،
  و`transcribe_audio` و`DEFAULT_TRANSCRIBE_MODEL` في `voice.py`،
  ونص `TRANSCRIBE_PROMPT` يقول «most likely Levantine/Syrian Arabic».)
- **الحدود:** المقطع بحد أقصى 10 ميغابايت (حوالي 5 دقائق بصيغة opus)،
  والصيغ المقبولة: webm وogg وmp4 وmp3 وwav وm4a وaac وflac.
  المصدر: `packages/providers/providers/voice.py`
  (`MAX_AUDIO_BYTES` و`ALLOWED_AUDIO_MIME`).
  (تم التحقق: `MAX_AUDIO_BYTES = 10 * 1024 * 1024`، ومفاتيح
  `ALLOWED_AUDIO_MIME` تطابق الصيغ الثماني المذكورة.)
- **الزر يختفي إذا ما كان التسجيل ممكنًا.** إذا ما في ميكروفون أو
  المتصفح ما يدعم التسجيل أو السياق غير آمن، الزر ما يظهر أصلًا.
  المصدر: `apps/web/src/voice/voiceApi.ts` (`voiceInputSupported`).
  (تم التحقق: `voiceInputSupported` تتحقق من `getUserMedia`
  و`MediaRecorder` و`pickRecorderMime()`، و`VoiceRecorderButton`
  ترجع `null` إذا كانت النتيجة false؛ `getUserMedia` غير موجود
  أصلًا في السياق غير الآمن.)

## 2. الاستماع للرد (تحويل النص إلى كلام)

- **الزر موجود لكنه معطّل حاليًا.** زر «استماع» يظهر تحت كل رد من
  المساعد، لكنه موسوم «قريبًا» ومقفول: `FEATURE_SOON.ttsListen`
  مضبوط على `true`. المصدر:
  `apps/web/src/featureAvailability.ts` و
  `apps/web/src/screens/ConversationsScreen.tsx` (السطر 1468).
  (تم التحقق: `FEATURE_SOON.ttsListen: true`، و`TtsPlayButton`
  يُمرَّر له `soon={FEATURE_SOON.ttsListen}` في السطر 1468،
  والزر `disabled={soon || ...}` في `TtsPlayButton.tsx`.)
- **ليش معطّل؟** حصة Google المجانية للقراءة الصوتية رجّعت خطأ 429
  عند آخر محاولة، وما تسجّل أي اختبار ناجح واحد بعد.
  المصدر: `docs/release/V0_1_KNOWN_LIMITS.md`.
  (تم التحقق: السطر 19 في `V0_1_KNOWN_LIMITS.md` يقول حرفيًّا
  «حصة Google عادت بـ 429 عند آخر محاولة. اختبار واحد ناجح لم يُسجل بعد».)
- **كيف يشتغل لما يتفعّل:** الضغط على الزر يجيب ملف WAV من
  `POST /api/v1/chat/tts` ويشغّله داخل الصفحة؛ والملف يتخزّن مؤقتًا
  فالضغطة التانية تعيد التشغيل بلا طلب جديد. وإذا أرسلت رسالتك
  بالصوت، الرد التالي يحاول يشتغل تلقائيًا فور وصوله.
  المصدر: `apps/web/src/voice/TtsPlayButton.tsx` و
  `apps/web/src/screens/ConversationsScreen.tsx` (السطور 1133 و1192).
  (تم التحقق: `play()` في `TtsPlayButton.tsx` يعيد تشغيل
  `audioRef.current` الموجود بلا طلب جديد، و`synthesizeSpeech`
  في `voiceApi.ts` تنادي `POST /chat/tts`؛ والتشغيل التلقائي
  يُضبط في `ConversationsScreen.tsx` عبر `voiceDraftRef`
  و`setVoiceAutoplayId` في السطرين 1133 و1192.)
- **تفاصيل الخادم:** النص بحد أقصى 4000 حرف
  (`packages/contracts/contracts/__init__.py`، `VoiceTtsRequest`)،
  والنموذج `gemini-3.8-flash-lite-tts`، والصوت الافتراضي `Kore`،
  والصوت الناتج WAV (‏24 كيلوهرتز، قناة واحدة).
  المصدر: `packages/providers/providers/voice.py` و
  `apps/api/app/main.py` (السطور حول 3572).
  (تم التحقق: `VoiceTtsRequest.text` بحد `max_length=4000`،
  و`DEFAULT_TTS_MODEL` و`DEFAULT_TTS_VOICE = "Kore"`،
  و`_wav_header` الافتراضي `sample_rate=24000, channels=1`،
  و`synthesize_speech` في `voice.py`، ونقطة النهاية `speak_reply`
  في `main.py` السطر 3572.)
- **لا اختيار للصوت في الواجهة.** الواجهة البرمجية تقبل اسم صوت
  اختياريًا (`voice`)، لكن واجهة الويب ما تبعته أبدًا، فالصوت دائمًا
  الافتراضي `Kore`. لا إعداد لاختيار صوت أو سرعة أو لغة النطق.
  (تم التحقق: `synthesizeSpeech` في `voiceApi.ts` تبعت `{text}`
  فقط بلا `voice`؛ و`VoiceTtsRequest` لا تحمل إلا `text` و`voice`
  الاختياري — لا سرعة ولا لغة.)

## 3. حدود مشتركة

- **4 مكالمات صوتية بنفس الوقت كحد أقصى** (`VOICE_MAX_CONCURRENT`
  الافتراضي 4)؛ الزيادة ترجع 503 سريعًا مع «جرّب بعد لحظة».
  المصدر: `apps/api/app/main.py` (`_voice_slot`).
  (تم التحقق: `_VOICE_SLOTS = BoundedSemaphore(int(os.getenv("VOICE_MAX_CONCURRENT", "4")))`،
  و`_voice_slot` يرمي 503 برسالة «Voice is busy, try again in a moment».)
- **مهلة 20 ثانية** لكل مكالمة مع المزوّد، مع محاولة إعادة واحدة
  سريعة فقط؛ وإذا فشل المزوّد يرجع الخادم 502.
  المصدر: `packages/providers/providers/voice.py`
  (`VOICE_TIMEOUT_SECONDS` و`_post_with_retry`).
  (تم التحقق: الافتراضي `float(os.getenv("VOICE_TIMEOUT_SECONDS", "20"))`
  في `transcribe_audio` و`synthesize_speech`، و`_post_with_retry`
  بـ `max_retries=1`، و`VoiceUnavailable` تُترجم إلى 502 في `main.py`.)
- **التكلفة صفر على الخطة المجانية** حسب الكود: الاستخدام يُسجَّل
  بأغراض `voice_transcribe` و`voice_tts` ويظهر في صفحة الاستخدام،
  لكن التكلفة المسجلة 0.0 دولار. المصدر:
  `apps/api/app/services/voice.py` (`record_voice_usage`).
  (تم التحقق: `record_voice_usage` تسجّل `cost_usd=0.0` عبر
  `record_actual_usage`، وتُنادي به `main.py` بالغرضين
  `voice_transcribe` و`voice_tts`.)
- **يحتاج إذن كتابة المحادثة** (`conversation:write`) في المسارين.
  المصدر: `apps/api/app/main.py`.
  (تم التحقق: `require_perm("conversation:write")` في `transcribe_voice`
  السطر 3535 وفي `speak_reply` السطر 3576.)

## 4. ما هو غير موجود

- **لا أوامر صوتية ولا كلمة تنبيه.** لا يوجد في الكود استماع مستمر
  أو تنفيذ أوامر بالصوت؛ الصوت فقط لتسجيل رسالة أو سماع رد.
  (تم التحقق: لا `SpeechRecognition` ولا كلمة تنبيه في
  `VoiceRecorderButton.tsx` و`ConversationsScreen.tsx`؛
  `MediaRecorder` يُستخدم فقط بعد ضغطة زر.)
- **لا قراءة صوتية خارج المحادثة.** زر الاستماع موجود فقط تحت ردود
  المساعد في شاشة المحادثات؛ لا قراءة صوتية للصفحات أو المستندات.
  (تم التحقق: `TtsPlayButton` يُستخدم فقط في
  `ConversationsScreen.tsx` السطر 1468.)
- **لا تفريغ صوتي للملفات المرفقة.** التفريغ فقط للمقطع المسجَّل من
  زر الميكروفون.
  (تم التحقق: `transcribeAudio` في `voiceApi.ts` تُنادى فقط من
  `VoiceRecorderButton.tsx`؛ ورفع المرفقات في `main.py`
  يقبل الصور فقط.)
- **لا اختبار حي ناجح للقراءة الصوتية بعد.** التسجيل والتفريغ
  مكتوبان ومختبَران بوحدة اختبار
  (`apps/web/src/voice/TtsPlayButton.test.tsx` يغطي زر الاستماع،
  و`apps/web/tests/e2e/tts-button-compact.spec.ts` يغطي شكله)، لكن
  النجاح الحي الكامل لم يُسجَّل.
  (تم التحقق: اختبار الوحدة يتحقق فقط من عرض الزر والتسمية
  و`aria-label` — لا يختبر التشغيل؛ واختبار e2e يتحقق من ظهور الزر
  وحجمه والتسمية «استماع»/«Listen» عبر API وهمي؛ ولم يُسجَّل نجاح
  حي حسب `V0_1_KNOWN_LIMITS.md` السطر 19.)

## Review notes (2026-12-05)

- تحققت من كل ادعاء في هذا الملف مقابل الكود عند الالتزام `64bee44`
  (الفرع `muse/p11-verify-voice`)، وأضفت الاستشهاد بالملف والدالة
  لكل ادعاء؛ وحدّثت سطر المصدر في الأعلى من `a0ebc176` إلى `64bee44`
  لأن هذا هو الالتزام الذي تم التحقق منه فعلًا.
- **تصحيح لملاحظة سابقة:** الملاحظة القديمة قالت إن التشغيل
  التلقائي «لا يمر عبر شارة قريبًا» — هذا غير صحيح عند هذا الالتزام.
  `TtsPlayButton.tsx` يمنع التشغيل التلقائي صراحةً عندما تكون الشارة
  مفعّلة: `if (soon) return; // marked "قريبًا": never auto-fetch audio`
  في `useEffect` الخاص بالتشغيل التلقائي، والزر نفسه معطّل
  (`disabled={soon || ...}`). فلا خطر أن يشتغل الصوت تلقائيًا
  والمزوّد ما زال يرجّع 429 ما دامت `FEATURE_SOON.ttsListen: true`.
  حُذفت الملاحظة القديمة لهذا السبب.
- لم أتحقق حيًّا من أن التفريغ يعمل على الإنتاج؛ كل ما سبق من
  قراءة الكود فقط.
- الصوت الافتراضي `Kore` اسم تقني من Gemini؛ لم أجد في الكود وصفًا
  عربيًا له (ذكر/أنثى، لهجة)، فلم أضف وصفًا من عندي.
- ما لم أتحقق منه: لم أبحث في كامل الشجرة عن استخدامات أخرى
  لـ `TtsPlayButton` أو `transcribeAudio` خارج الملفات المذكورة
  أعلاه، ولم أتحقق من أن صفحة الاستخدام تعرض فعلًا أغراض
  `voice_transcribe`/`voice_tts` — التسجيل في قاعدة البيانات
  فقط هو ما تم التحقق منه (`record_voice_usage`).
