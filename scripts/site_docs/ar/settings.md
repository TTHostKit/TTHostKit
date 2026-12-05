# مرجع الإعدادات

كل إعداد موجود في صفحة **Settings** ويُحفظ فور تغييره. تُنشأ هذه الصفحة من `tthostkit/settings_schema.py`.

يمكن تجاوز الإعدادات **الخاصة بكل حساب** لحساب واحد ضمن **Accounts → Overrides**. وتعني **إعادة التشغيل** أن التغيير يسري بعد إعادة تشغيل التطبيق.

## General

| الإعداد | الافتراضي | ملاحظات |
|---|---|---|
| Language | auto | لغة التطبيق. زر English المجاور له يعيدك دائمًا إلى الإنجليزية. |
| Theme | Dark | ألوان داكنة أو فاتحة. 'Follow Windows' يطابق إعداد Windows لديك. |
| Sidebar | Pinned open | Pinned يبقي القائمة مفتوحة. Auto-hide يصغّرها إلى أيقونات ويفتحها عند تمرير المؤشر عليها. |
| Sidebar side | Follow the language | يضع القائمة على اليسار أو اليمين. 'Follow the language' يضعها على اليمين للعربية والأردية، وعلى اليسار لغير ذلك. |
| Back and Forward bar | On | يعرض المكان الذي جئت منه، مع Back وForward في أعلى اليمين. تعمل أيضًا Alt+Left وAlt+Right وأزرار الفأرة الجانبية. |
| Start with Windows | On | يفتح TT HostKit تلقائيًا عند تسجيل دخولك إلى Windows، فلا يفوتك أي بث مباشر. |
| Start minimised to tray | On | عند بدء التشغيل مع Windows ينتظر بهدوء في منطقة الإشعارات بدل فتح نافذة. |
| Close button hides to tray | Off | On: زر X يخفي النافذة في أيقونة منطقة الإشعارات ويواصل المراقبة. Off: زر X يغلق التطبيق تمامًا. |
| Ask before quitting | Off | يسأل 'Are you sure?' قبل الإغلاق، حتى لا تتوقف المراقبة بالخطأ. |
| Log level | Info | مقدار التفاصيل التي تُسجَّل في صفحة Logs. اتركه على Info إلا إذا كنت تبلّغ عن مشكلة. |
| Browse | On | يعرض Browse في القائمة. أوقفه إذا كنت لا تتصفح TikTok داخل التطبيق؛ لا يُحذف شيء. |
| Analytics | On | يعرض Analytics في القائمة. أوقفه إذا كنت تسجّل البثوث فقط؛ لا يُحذف شيء. |
| Search | On | يعرض Search في القائمة. أوقفه إذا كنت لا تبحث في الدردشات والأشخاص؛ لا يُحذف شيء. |
| Activity | On | يعرض Activity في القائمة. أوقفه إذا كنت لا تقرأ قائمة الأحداث؛ تبقى محفوظة. |
| Recordings | On | يعرض Recordings في القائمة. أوقفه إذا كنت لا تسجّل البثوث؛ تبقى الملفات المحفوظة. |
| Live co-pilot | On | يعرض أزرار Co-pilot في Analytics وفي مشغّل البث المباشر. أوقفه إذا كنت لا تبث بنفسك؛ لا يُحذف شيء. |

## Monitoring

| الإعداد | الافتراضي | ملاحظات |
|---|---|---|
| Profile check interval | 900 s | كم مرة يُفحص ملف كل شخص بحثًا عن متابعين جدد وتغيّر الاسم والنبذة والصورة. _(لكل حساب)_ |
| Posts check interval | 1200 s | كم مرة يُبحث عن مقاطع فيديو ومنشورات صور جديدة. _(لكل حساب)_ |
| Stories check interval | 1800 s | كم مرة يُبحث عن قصص جديدة. القصص تختفي بعد 24 ساعة، فكل 30 دقيقة كافٍ. _(لكل حساب)_ |
| Follower / following list interval | 86400 s | كم مرة تُعاد قراءة قوائم المتابعين والمتابَعين. هذه القوائم كبيرة، فمرة في اليوم معقولة. _(لكل حساب)_ |
| Live check interval | 60 s | كم مرة يُفحص إن كان أحد قد بدأ بثًا مباشرًا. الفاصل الأقصر يعني تنبيهات أسرع وحركة بيانات أكثر. _(لكل حساب)_ |
| Check more often near usual live times | On | في الوقت الذي يبدأ فيه الحساب بثه عادةً، تجري الفحوص بمعدل الضعف (ولا تقل عن 30 ثانية). _(لكل حساب)_ |
| Jitter | 20 % | يضيف قدرًا يسيرًا من العشوائية إلى وقت كل فحص حتى يبدو سلوك التطبيق أقل آلية. |
| Stagger between accounts | 8 s | يوزّع الفحوص الأولى عند تشغيل التطبيق بدل فحص الجميع دفعة واحدة. |
| Concurrent requests | 3 | عدد الفحوص التي يجوز أن تعمل في الوقت نفسه. القيمة الأقل أخف على اتصالك. |
| Request timeout | 30 s | مدة انتظار رد TikTok قبل التخلي عن ذلك الفحص. |
| Backoff base | 60 s | بعد فحص فاشل، انتظر هذه المدة قبل المحاولة من جديد. وتتضاعف مدة الانتظار مع كل فشل. |
| Backoff ceiling | 600 s | أطول مدة ينتظرها التطبيق بين المحاولات حين يتكرر الفشل. |
| Alert after consecutive failures | 5 | يخبرك حين يفشل حساب في هذا العدد من الفحوص المتتالية. |
| Follower milestone step | 1000 | ينبّه حين يتجاوز المتابعون رقمًا مستديرًا، مثلًا كل 1,000. اضبطه على 0 لإيقافه. _(لكل حساب)_ |
| Minimum gap between history points | 600 s | كم مرة تُحفظ نقطة في مخطط المتابعين حين لا يتغير شيء. التغييرات تُحفظ دائمًا. |

## Live

| الإعداد | الافتراضي | ملاحظات |
|---|---|---|
| Auto-connect to live chat | On | عندما يبدأ أحد بثًا مباشرًا، ينضم بهدوء إلى الدردشة (دون تسجيل دخول) لتسجيل التعليقات والهدايا والضيوف. _(لكل حساب)_ |
| Auto-open live viewer | Off | يفتح نافذة مشغّل البث المباشر تلقائيًا لحظة بدء البث. _(لكل حساب)_ |
| Auto-record lives | Off | يسجّل كل بث مباشر في ملف فيديو على حاسوبك تلقائيًا. _(لكل حساب)_ |
| Viewer starts muted | On | يفتح مشغّل البث والصوت مكتوم. انقر السماعة لإلغاء الكتم. |
| Viewer volume | 60 % | مستوى الصوت الابتدائي لمشغّل البث. |
| Stream quality | Best available | جودة الفيديو للمشاهدة والتسجيل. الجودة الأقل تستهلك إنترنت ومساحة قرص أقل. |
| Save chat logs | On | يحفظ نسخة من دردشة كل بث وهداياه وضيوفه لتقرأها لاحقًا. _(لكل حساب)_ |
| Log viewer joins | Off | يسجّل أيضًا كل من يدخل البث. مفيد لرصد الأشخاص، لكنه يجعل السجلات أكبر بكثير. |
| Chat lines kept in viewer | 2000 | عدد رسائل الدردشة التي يبقيها المشغّل على الشاشة. الأقدم منها تختفي بالتمرير. |
| Reconnect attempts | 5 | إذا انقطع الاتصال بالبث وهو ما زال مستمرًا، يحاول إعادة الاتصال بهذا العدد من المرات. |
| End-of-live grace | 90 s | بعد انقطاع الاتصال، ينتظر هذه المدة قبل أن يقرر أن البث انتهى فعلًا. |
| Chat keywords to alert on | auto | كلمات أو أسماء يُصغى إليها في دردشات البث، مفصولة بفواصل. يصلك تنبيه حين تُقال إحداها. _(لكل حساب)_ |
| Keyword alert cooldown | 120 s | بعد تنبيه كلمة مفتاحية، يصمت عن الكلمة نفسها في البث نفسه طوال هذه المدة. |
| ffmpeg | auto | الأداة المجانية التي تسجّل البثوث. اتركه فارغًا وسيجدها التطبيق لك. |
| Recordings to keep per account | 0 recordings | يُحتفظ بأحدث تسجيلات كل حساب فقط؛ والأقدم تنتقل إلى سلة المحذوفات. 0 يبقيها كلها. _(لكل حساب)_ |
| Make recordings smaller | Off: keep as recorded | بعد انتهاء البث، يعيد ترميز التسجيل ليشغل مساحة أقل. يستخدم معالج الحاسوب لبعض الوقت. _(لكل حساب)_ |
| Custom: quality number | 29 | لخيار Custom. 18 يقارب التسجيل الأصلي، و40 صغير جدًا وغير حاد. من 26 إلى 32 يناسب معظم البثوث. _(لكل حساب)_ |
| Custom: picture size | Keep the size | لخيار Custom. يصغّر الصورة نفسها، وهذا يوفّر أكبر مساحة. _(لكل حساب)_ |
| Encode with | H.265: smallest | H.265 يعطي أصغر ملف. H.264 أكبر لكنه يعمل على كل شيء، بما في ذلك الهواتف القديمة وبرامج المونتاج. |
| Recording format | MP4 (remux after) | نوع ملف التسجيلات. MP4 يعمل في كل مكان. TS هو الملف الخام وأسلم إذا تعطل الحاسوب. |
| Maximum recording length | 6.0 h | يوقف التسجيل بعد هذه المدة، حتى لا يملأ بث منسي قرصك. _(لكل حساب)_ |
| Stop recording below free space | 5.0 GB | يوقف التسجيل إذا اقترب قرصك من الامتلاء بهذا القدر. |
| Warn when free space is below | 10.0 GB | تحذّر حالة التسجيل حين تقل المساحة الحرة في قرص التسجيلات عن هذا القدر، قبل أن يضطر التسجيل إلى التوقف. |

## Guests & audience

| الإعداد | الافتراضي | ملاحظات |
|---|---|---|
| Detect guests in watched rooms | On | يعرض من ينضم إلى المضيف على الشاشة في البثوث متعددة الضيوف. _(لكل حساب)_ |
| Alert on every guest | Off | تنبيه لكل ضيف. Off: ينبّه فقط حين ينضم ضيفًا شخص تراقبه. |
| Resolve guest names | On | ينسب أسماء إلى الضيوف بمطابقتهم مع أشخاص شوهدوا في الدردشة أو في بثوث سابقة. |
| Audience spotting | On | يراقب دردشات البث بحثًا عن الأشخاص الذين تهتم بهم ويخبرك حين يظهرون. |
| Spot watched accounts in audiences | On | يرصد أيضًا الحسابات الموجودة في قائمة Accounts حين تظهر في بث شخص آخر. |
| Extra people to spot | auto | أسماء @username أخرى يُبحث عنها في البثوث، مفصولة بفواصل. لا تحتاج إلى مراقبتها. |
| Spot alert cooldown per person/room | 1800 s | بعد رصد شخص، ينتظر هذه المدة قبل التنبيه عنه مرة أخرى في البث نفسه. |

## Followers & following

| الإعداد | الافتراضي | ملاحظات |
|---|---|---|
| Cache follower and following lists | On | يحتفظ بنسخة ممّن يتابع كل حساب ومن يتابعهم، لتتمكن من البحث ورؤية التغييرات. _(لكل حساب)_ |
| Cache followers | On | يشمل قائمة من يتابعونه. _(لكل حساب)_ |
| Cache following | On | يشمل قائمة من يتابعهم. _(لكل حساب)_ |
| Most people kept per list | 20000 | يتوقف عن قراءة القائمة بعد هذا العدد من الأشخاص. القوائم الضخمة تستغرق وقتًا طويلًا وطلبات كثيرة. _(لكل حساب)_ |
| Pause between pages | 1.5 s | وقفة قصيرة بين كل صفحة وأخرى من القائمة، حتى لا يُرهَق TikTok بطلبات سريعة جدًا. |

## Insights & clips

| الإعداد | الافتراضي | ملاحظات |
|---|---|---|
| Value of one diamond | 0.005 | تقريبًا ما تدرّه ماسة هدية واحدة، ويُستخدم في تقدير الأرباح. المدفوعات الفعلية تتفاوت. _(لكل حساب)_ |
| Currency symbol | $ | رمز العملة الظاهر بجانب تقديرات الأرباح. _(لكل حساب)_ |
| Clip lead-in | 15 s | مقدار الفيديو الذي يُبقى قبل اللحظة البارزة عند إنشاء مقطع. |
| Clip lead-out | 20 s | مقدار الفيديو الذي يُبقى بعد اللحظة البارزة عند إنشاء مقطع. |
| Clip export | Instant, lossless | Instant سريع ويحافظ على الجودة كاملة لكنه قد يبدأ قبل اللحظة بثانية. Frame-accurate دقيق لكنه أبطأ. |
| Chat subtitle display time | 4.0 s | مدة بقاء كل رسالة دردشة على الشاشة في ترجمات الدردشة المصدَّرة. |
| Gone quiet after | 3 lives | يوسَم أحد كبار الداعمين بأنه 'gone quiet' بعد أن يفوته هذا العدد من بثوثك المتتالية. |
| Follower attribution window | 172800 s | يُنسب المتابع الجديد أو المفقود إلى آخر بث أو منشور خلال هذه المدة قبله. |
| Highlight reel length | 60 s | الطول التقريبي لمقطع أبرز اللحظات التلقائي. |
| Captions on reel moments | On | يعرض تعليقًا قصيرًا على كل لحظة في المقطع، مثل 'Gift burst'. |
| Vertical reel (9:16) | On | يجعل المقطع طوليًا (9:16) لـ TikTok وReels وShorts. Off يُبقي شكل التسجيل. |

## Goals & reports

| الإعداد | الافتراضي | ملاحظات |
|---|---|---|
| Monthly diamond goal | 0 | يعرض Analytics وتيرتك مقارنةً به. 0 = بلا هدف. لكل حساب هدفه الخاص. _(لكل حساب)_ |
| Monthly follower goal | 0 | عدد المتابعين الجدد المراد كسبهم في الشهر. 0 = بلا هدف. لكل حساب هدفه الخاص. _(لكل حساب)_ |
| Make a monthly report | On | في مطلع كل شهر يُحفظ تقرير من صفحة واحدة عن الشهر الماضي لكل مضيف بثّ. |
| Tell me about unusual lives | On | بعد البث: رقم قياسي، أو مُهدٍ كبير عاد بعد غياب، أو بث أقل بكثير من معتادك. |
| Raise the live goal when it is reached | Off | يرتفع هدف co-pilot بالخطوة الموضحة أدناه في كل مرة تبلغه. _(لكل حساب)_ |
| Raise it by | 25 % | مقدار ارتفاع الهدف التالي. _(لكل حساب)_ |
| Never raise it past | 0 | 0 = بلا حد. _(لكل حساب)_ |
| Show take-home money | Off | يضيف ما تحتفظ به بعد حصة المنصة ورسوم وكالتك، بجانب القيمة التقديرية. _(لكل حساب)_ |
| Platform's share | 0.0 % | الجزء من قيمة الماسة الذي تحتفظ به المنصة. 0 إذا كانت قيمة الماسة لديك هي ما تتسلمه فعلًا. _(لكل حساب)_ |
| Agency's fee | 0.0 % | تُؤخذ من المتبقي بعد حصة المنصة. _(لكل حساب)_ |
| Show the forecast | On | تقدير للماسات في الساعات التي تخطط لها، في Analytics → Overview. |
| Hours I plan to go live | 10.0 h | التوقع يخص هذا العدد من الساعات. _(لكل حساب)_ |
| Base it on my last | 12 lives | عدد البثوث الأخيرة التي يعتمد عليها التقدير. |
| Ideal length: lives needed | 2 lives | يُحكم على مقطع زمني من البث مرة واحدة حين يستمر هذا العدد من البثوث على الأقل بتلك المدة. |
| Ideal length: tailing off means | 40 % | يُعدّ المعدل متراجعًا حين يبقى دون هذه النسبة من أفضل مقطع لديك. |
| Hosts side by side: measures | auto | اتركه فارغًا لعرض الكل. اختر من: lives, hours, diamonds, value, rate, gifters, peak, viewers, comments, follows. |
| Rival to compare with | auto | @username لمضيف آخر يراقبه التطبيق. فارغ = المضيف المراقَب الذي تتشاركان معه أكثر المشاهدين. _(لكل حساب)_ |
| Posts: a live counts as following if within | 24 h | الساعات بين منشور وبداية البث التالي. |
| Posts: compare with my last | 10 lives | معتادك هو المعدل الأوسط لهذا العدد من البثوث السابقة. |
| Posts: a gap needs at least | 2 posts | لا تُسمّى الفترة بين النشر والبث الأفضل إلا بهذا العدد من المنشورات على الأقل. |
| Posts: your usual needs at least | 5 posts | لا يُعدّ المنشور فوق معتادك أو دونه إلا إذا كان لهذا العدد على الأقل من المنشورات الأخرى قراءة في العمر نفسه. |
| Posts: a best day or hour needs at least | 3 posts | لا يُسمّى يوم أو ساعة أفضل وقت للنشر إلا إذا كان فيه هذا العدد من المنشورات على الأقل. |
| Posts: taking off means | 3.0 times usual | يُعدّ المنشور الأخير منطلقًا حين تبلغ مشاهداته هذا العدد من أضعاف معتاد الحساب في العمر نفسه. القيمة الأقل تعني تنبيهات أكثر. _(لكل حساب)_ |
| Best times: diamonds per viewer hour | On | يضيف هذا المقياس إلى الخريطة الحرارية Best times. |
| Message for a supporter gone quiet | Hi {name}, we have missed you in {host}'s lives. Hope to see you again soon! | يُنسخ إلى الحافظة لترسله بنفسك. يمكنك استخدام {name} و{username} و{host} و{days}. _(لكل حساب)_ |

## Live helpers

| الإعداد | الافتراضي | ملاحظات |
|---|---|---|
| Warn when the room is emptying | On | يحذّر co-pilot حين ينخفض عدد المشاهدين أو الدردشة بسرعة. |
| Warn at a fall of | 30 % | حجم الانخفاض في المشاهدين أو الدردشة الذي يُعدّ هبوطًا. |
| Measured over | 120 s | الفترة الزمنية التي يُقاس عليها الانخفاض. |
| Then stay quiet for | 300 s | حتى لا يتكرر التحذير مرة بعد مرة بسبب هبوط واحد. |
| Watch | Viewers and chat | هل يُراقب عدد المشاهدين أم معدل الدردشة أم كلاهما. |
| Tell me when a top supporter arrives | On | يظهر في co-pilot حين ينضم إلى بثك شخص من الفئات الواردة أدناه. |
| Which supporters | Whale, Regular | فئات من Analytics → Gifters: Whale, Regular, New, Lapsed, One-time, Occasional. |
| Sound | No sound | صوت يُشغَّل على هذا الحاسوب حين يصل أحد كبار الداعمين. |
| Show the battle gap | On | تحت شريط المعركة: الفارق، وسرعة تسجيل كل جانب، وما تحتاجه للتعادل. |
| Highlight the last | 30 s | تُبرَز الثواني الأخيرة من المعركة. |
| Scoring rate measured over | 30 s | تُحسب معدلات التسجيل تحت شريط المعركة كمتوسط على هذه المدة. |
| Hide repeated messages | On | الرسالة المتكررة كثيرًا تُستبعد من قوائم co-pilot. |
| Repeated at least | 3 times | عدد مرات ظهور الرسالة نفسها قبل أن تُخفى. |
| Within | 60 s | يجب أن يقع التكرار خلال هذه المدة. |
| My warn words | auto | قائمتك الخاصة. يعلّم co-pilot التعليق الذي يحتوي إحداها. ولا يقول شيئًا عن قواعد TikTok. |
| Moderator view | Off | co-pilot بلا أرقام مالية، لمن يساعد في الغرفة. |
| Panels to show | alerts, questions, returning, first, goal | أي من: alerts, questions, returning, first, goal. |
| Digest after every live | On | أبرز اللحظات وأكبر حالات التراجع والمُهدون الجدد الكبار وبعض الاقتراحات، تُحفظ عند انتهاء البث. |
| Top moments to list | 5 | عدد أفضل لحظات البث التي يسردها الملخص. |
| Drop-offs to list | 3 | عدد أكبر انخفاضات المشاهدين التي يسردها الملخص. |
| A drop-off is a fall of | 20 % | انخفاض المشاهدين بهذه النسبة من دقيقة إلى التي تليها. |
| Top gifters to check for new faces | 5 | يسمّي الملخص أي وجه جديد بين هذا العدد من كبار المُهدين. |
| Overlays for OBS | Off | يقدّم خمس صفحات مصدر متصفح على هذا الحاسوب فقط: شريط الهدف، ولوحة صدارة المُهدين، وآخر الهدايا، ونتائج الاستطلاع، وفائز السحب. _(إعادة تشغيل)_ |
| Port | 8765 | الصفحات على http://127.0.0.1:<port>/ على هذا الحاسوب. _(إعادة تشغيل)_ |
| Leaderboard rows | 5 | عدد المُهدين الذين تعرضهم لوحة الصدارة. |
| Recent gifts shown | 6 | عدد آخر الهدايا التي تعرضها طبقة آخر الهدايا. |
| Gift-tier triggers | Off | يكتب سطرًا في Triggers/events.jsonl وفي خادم الطبقات حين تبلغ هدية مستوى معينًا، لتستخدمه أدوات أخرى. |
| Tiers (diamonds) | 100, 1000, 5000 | تُطلق الهدية أعلى مستوى تبلغه. |
| Remind me before a planned live | 15 min | تنبيه قبل موعد في خطتك الأسبوعية بهذه المدة (co-pilot → Before you go live). 0 = بلا تذكيرات. |
| Speak alerts during a live | Off | ما دام co-pilot مفتوحًا لبث، ينطق الحاسوب الأحداث المختارة أدناه. لا يُرسل شيء إلى البث نفسه. |
| Mute voice alerts for now | Off | يُسكت الكلام والأصوات دون تغيير اختياراتك. زر السماعة في co-pilot يفعل الشيء نفسه. |
| A gift arrives | Say it | ما يحدث عند وصول هدية بحجم الحد الموضح أدناه أو أكثر: يُنطق اسم مُرسلها واسمها، أو يُشغَّل صوت قصير. |
| Only gifts worth at least | 100 diamonds | الهدايا الأصغر تبقى صامتة، حتى لا يتحدث سيل من الورود فوق صوتك. |
| A top supporter arrives | Say it | عندما ينضم شخص من الفئات التي اخترتها (Supporter arrives، أعلاه): 'Maya is here'، أو صوت قصير. |
| A new follower | Nothing | عندما يتابعك أحد أثناء البث. متوقف افتراضيًا: في بث مزدحم يعني كلامًا كثيرًا. |
| A question in chat | Nothing | عندما ينتهي تعليق بعلامة استفهام، يُقرأ بصوت عالٍ. متوقف افتراضيًا. |
| Voice volume | 80 % | مدى علو الصوت. الأصوات الأخرى تتبع مستوى صوت نظامك. |
| Voice speed | 0 | 0 هي السرعة العادية للصوت. الأقل أبطأ، والأعلى أسرع. |
| Voice | auto | اسم صوت مثبّت. فارغ = الصوت الافتراضي لنظامك. اختر من قائمة في Voice alerts داخل co-pilot. |
| Pause between lines | 1.5 s | صمت يُترك بعد كل سطر منطوق، حتى لا تتداخل التنبيهات. |
| Lines that may wait | 5 | حين يزيد عدد الأسطر المنتظرة عن هذا، يُسقط الأقدم، حتى لا يتكلم سيل الهدايا دقائق طويلة. |

## Live co-pilot

| الإعداد | الافتراضي | ملاحظات |
|---|---|---|
| Goal | Diamonds | ما يعدّه شريط التقدم في نافذة co-pilot أثناء البث. |
| Goal target | 1000 | الرقم الذي تريد بلوغه في بث واحد. 0 يخفي شريط الهدف. |
| Question stays open for | 180 s | مدة بقاء سؤال لم يُجَب عنه في co-pilot قبل أن يسقط. |
| Window opacity | 92 % | مدى شفافية نافذة co-pilot، لتتمكن من إبقائها فوق تطبيقات أخرى. |
| Text size | 13 px | حجم النص في نافذة co-pilot. |
| Open when my account goes live | Off | يفتح co-pilot تلقائيًا حين يبدأ الحساب الموضح أدناه بثًا. |
| My account | auto | @username الخاص بك. يعامل co-pilot هذا الحساب على أنه المضيف. |

## Weekly digest

| الإعداد | الافتراضي | ملاحظات |
|---|---|---|
| Make a weekly digest | On | مرة في الأسبوع يُعدّ ملخص من صفحة واحدة عن النمو وأفضل بث وكبار الداعمين وأفضل وقت. |
| Day | Monday | اليوم الذي يُعدّ فيه الملخص الأسبوعي. |
| Time | 09:00 | ساعة اليوم التي يُعدّ فيها الملخص الأسبوعي. |
| Send headline to phone | On | يرسل أيضًا الأرقام الرئيسية إلى هاتفك، إذا كانت تنبيهات الهاتف مفعّلة. |
| Open the digest when it is ready | Off | يفتح صفحة الملخص في متصفحك فور إعداده. |

## Posts

| الإعداد | الافتراضي | ملاحظات |
|---|---|---|
| Track posts | On | يراقب مقاطع الفيديو ومنشورات الصور الجديدة. _(لكل حساب)_ |
| Auto-download new posts | On | يحفظ كل منشور جديد على حاسوبك فور ظهوره. _(لكل حساب)_ |
| Download existing posts at first check | Off | يحفظ أيضًا المنشورات التي كانت موجودة حين أضفت الحساب. _(لكل حساب)_ |
| Track stories | On | يراقب القصص الجديدة. _(لكل حساب)_ |
| Auto-download stories | On | يحفظ القصص على حاسوبك قبل أن تختفي بعد 24 ساعة. _(لكل حساب)_ |
| Posts examined per check | 30 | عدد أحدث المنشورات التي يُنظر فيها في كل فحص. 30 كافٍ ما لم ينشر الشخص كثيرًا. |
| yt-dlp format | bv*+ba/b | متقدم: أي جودة فيديو تختارها أداة التنزيل. اتركه كما هو إلا إذا كنت تعرف أنك تحتاج إلى تغييره. |
| gallery-dl fallback for photo posts | On | يستخدم أداة تنزيل ثانية لعروض الصور حين تعجز الأولى. |
| Download timeout | 600 s | يتخلى عن تنزيل واحد إذا استغرق أكثر من هذه المدة. |
| Download sub-folder | {handle} | كيف تُرتَّب التنزيلات في مجلدات، مثلًا مجلد لكل حساب. |
| Latest posts shown for an account | 12 posts | عدد المنشورات التي تعرضها صفحة Overview للحساب في البداية. المزيد يضيف العدد نفسه مرة أخرى. لكل حساب إعداده الخاص. _(لكل حساب)_ |
| Track post performance | On | يسجّل مشاهدات كل منشور حديث وإعجاباته عبر الزمن، لترى سرعة نموه. _(لكل حساب)_ |
| Sample views and likes every | 3600 s | كم مرة تُدوَّن المشاهدات والإعجابات. تُقرأ أثناء فحص المنشورات المعتاد. _(لكل حساب)_ |
| Track each post for | 14 days | المنشورات الأقدم من هذه المدة لم تعد تؤخذ منها عينات. |

## Notifications

| الإعداد | الافتراضي | ملاحظات |
|---|---|---|
| Alerts on | On | Off: لا نوافذ منبثقة ولا تنبيهات هاتف. يمكن إيقاف كل حساب على حدة؛ ويبقى نشاطه مسجَّلًا. _(لكل حساب)_ |
| Windows toasts | On | يعرض إشعارات منبثقة على هذا الحاسوب. |
| Toast sound | On | يشغّل صوتًا مع كل إشعار منبثق. |
| Which sound | Windows default | الصوت الذي يُشغَّل مع التنبيه. لكل حساب صوته الخاص، لتعرف من هو دون أن تنظر. _(لكل حساب)_ |
| My own sound file | auto | ملف .wav يُشغَّل عند اختيار 'My own sound file'. لكل حساب ملفه الخاص. _(لكل حساب)_ |
| ntfy push to phone | Off | يرسل التنبيهات إلى هاتفك عبر تطبيق ntfy المجاني. امسح رمز QR أعلاه لإعداده. |
| ntfy server | https://ntfy.sh | خدمة ntfy المستخدمة. اتركها ntfy.sh إلا إذا كنت تشغّل خادمك الخاص. |
| ntfy topic | auto | اسم قناتك الخاصة لتنبيهات الهاتف. كل من يعرفه يستطيع قراءتها، فأبقِه سرًّا. |
| ntfy access token | auto | لا حاجة إليه إلا إذا كنت تشغّل خادم ntfy خاصًا محميًا بكلمة مرور. |
| Attach cover/avatar images | On | يضيف صورة الملف الشخصي أو غلاف الفيديو إلى تنبيهات الهاتف. |
| Discord alerts for a team | Off | يرسل التنبيهات المحددة تحت Events إلى قناة Discord. كل من في تلك القناة يستطيع قراءتها. |
| Discord webhook link | auto | الصق رابط webhook من إعدادات القناة (Integrations, Webhooks). أبقِه خاصًا: فهو يتيح لأي شخص النشر هناك. |
| Telegram alerts for a team | Off | يرسل التنبيهات المحددة تحت Events إلى دردشة Telegram عبر البوت الخاص بك. كل من في تلك الدردشة يستطيع قراءتها. |
| Telegram bot token | auto | الرمز الذي أعطاك إياه BotFather لبوتك. أبقِه خاصًا: فهو يتيح لأي شخص الإرسال باسم البوت. |
| Telegram chat ID | auto | رقم الدردشة أو المجموعة التي ينشر فيها البوت (ويبدأ رقم المجموعة بـ -)، أو @channelname عام. |
| Do not disturb | Off | يُسكت كل التنبيهات. يبقى كل شيء مسجَّلًا في Activity. |
| Quiet hours | Off | يشغّل ساعات الهدوء، مثلًا أثناء الليل. |
| Quiet from | 23:00 | وقت بدء ساعات الهدوء. |
| Quiet until | 07:30 | وقت انتهاء ساعات الهدوء. |
| During quiet hours | Deliver silently | ما يحدث في ساعات الهدوء: تصل التنبيهات بصمت، أو تُحجب، أو لا يمر إلا البث المباشر. |
| Toast 'Mute' button duration | 60 min | مدة إسكات التنبيهات بزر Mute في الإشعار المنبثق. |

### Per-event notifications

| الحدث | Windows toast | الهاتف (ntfy) | أولوية ntfy |
|---|---|---|---|
| Account went live | On | On | 4 |
| Live ended | Off | Off | 2 |
| New post | On | On | 3 |
| A post is taking off | On | On | 3 |
| New story | On | On | 3 |
| Guest joined a watched host | On | Off | 3 |
| Watched account is a guest elsewhere | On | On | 4 |
| Watched person spotted in a live audience | On | On | 3 |
| Keyword said in a live chat | On | Off | 3 |
| Nickname changed | On | On | 3 |
| Bio changed | On | Off | 2 |
| Avatar changed | On | Off | 2 |
| Follower milestone | On | Off | 2 |
| Recording finished | On | Off | 2 |
| Post downloaded | Off | Off | 1 |
| Repeated errors / account unreachable | On | Off | 3 |
| TT HostKit update available | On | Off | 2 |
| Weekly digest ready | On | On | 3 |
| A record live (most diamonds or viewers yet) | On | On | 3 |
| A top gifter is back after a gap | On | Off | 3 |
| A live far below your usual | Off | Off | 2 |
| Monthly report ready | On | Off | 2 |
| Digest after a live ready | On | Off | 2 |
| A live was not recorded, or only in part | On | On | 4 |
| A planned live is about to start | On | On | 4 |

## Phone app

| الإعداد | الافتراضي | ملاحظات |
|---|---|---|
| Phone app | Off | يقدّم TT HostKit بحجم الهاتف للهواتف التي تقرنها بمسح رمز. على شبكة Wi-Fi الخاصة بك فقط؛ ومتوقف افتراضيًا. |
| Let the phone make changes | On | On: يستطيع الهاتف المقترن الإيقاف المؤقت والفحص والتسجيل وإضافة الحسابات. Off: يستطيع الاطلاع فقط. ولا يستطيع الحذف أبدًا. |
| Port | 8787 | المنفذ الذي يُقدَّم عليه تطبيق الهاتف. قد يطلب Windows مرة واحدة السماح به على الشبكات الخاصة: وافق. |
| Pairing key | auto | السر داخل رمز الاقتران. كل من على شبكة Wi-Fi لديك ويملكه يستطيع فتح تطبيق الهاتف، فأبقِه خاصًا. |
| Show notes about viewers in the phone app | Off | On: تظهر الملاحظات عن المشاهدين في تطبيق الهاتف لكل المقترنين. Off: تبقى على هذا الحاسوب فقط. |
| View-only people may write notes | Off | On: يستطيع أصحاب وصول الاطلاع فقط كتابة ملاحظات المشاهدين وملاحظات التسليم أيضًا. ولا يزالون عاجزين عن تغيير أي شيء آخر. |

## Capture

| الإعداد | الافتراضي | ملاحظات |
|---|---|---|
| Screenshot shortcut | Ctrl+Shift+S | يعمل في كل نافذة من التطبيق. فارغ = بلا اختصار. |
| Copy each screenshot to the clipboard | On | جاهزة للصق في دردشة أو محرر. |
| Screenshots folder | auto | فارغ = <data>/Screenshots. مجلد لكل حساب بداخله. |
| Record shortcut | Ctrl+Shift+R | يبدأ تسجيل النافذة الأمامية ويوقفه. فارغ = بلا اختصار. |
| Record sound | On | ما يشغّله الحاسوب (البث أو إعادة العرض كما تسمعه) يدخل في التسجيل. |
| Recording shape | As the window | الشكل الثابت يُلائم النافذة داخل ذلك الإطار. |
| Save the last | 30 s | مقدار ما يقصّه اختصار 'Save the last seconds' من البث من التسجيل الجاري. |
| Save the last seconds shortcut | Ctrl+Shift+L | فارغ = بلا اختصار. |
| Card size | 9:16 vertical, 1080x1920 (TikTok, Reels, Shorts) | شكل بطاقات المشاركة والبطاقات المتحركة. |
| Show the TikTok safe-zone guide | Off | يعلّم موضع أزرار TikTok وتعليقها، في وضع العرض وفي معاينات البطاقات. ولا يظهر أبدًا في ملف محفوظ. |
| Presentation mode shortcut | Ctrl+Shift+P | فارغ = بلا اختصار. مفتاح Esc يخرج دائمًا من وضع العرض. |
| Text size in presentation mode | 125 % | النص الأكبر أوضح على الهاتف. 100 % هو الحجم العادي. |
| Stamp captures with the brand | On | يضيف شريطًا رفيعًا بصورة المضيف ومعرّفه واسمك تحت لقطات الشاشة وصور اللوحات وتسجيلات ذلك المضيف. _(لكل حساب)_ |
| Brand colour | #7C6CFF | لون بصيغة #RRGGBB. يُستخدم في البطاقات والختم. _(لكل حساب)_ |
| Second brand colour | #22D3EE | لون بصيغة #RRGGBB. _(لكل حساب)_ |
| Editor's credit | auto | مثلًا: Edit by @yourname. يظهر صغيرًا على البطاقات والختم. _(لكل حساب)_ |
| Hashtags for captions | #tiktoklive #live | تُضاف إلى كل تعليق مكتوب مسبقًا. _(لكل حساب)_ |

## TikTok account

| الإعداد | الافتراضي | ملاحظات |
|---|---|---|
| Use my sign-in for checks | Off | يتيح للفحوص والتنزيلات رؤية ما يستطيع حسابك رؤيته. Off هو الأسلم: فقد يقيّد TikTok الحسابات التي تستخدمها أدوات. |

## Network

| الإعداد | الافتراضي | ملاحظات |
|---|---|---|
| Proxy | auto | اتركه فارغًا إذا كانت VPN تغطي الحاسوب كله. لا تملأه إلا إذا كنت تستخدم تطبيق بروكسي. _(إعادة تشغيل)_ |
| Browser impersonation | Chrome | أي متصفح يتظاهر التطبيق بأنه هو عند التخاطب مع TikTok. Chrome هو الأفضل. |
| Pause checks while offline | On | إذا تعذّر الوصول إلى TikTok (مثلًا VPN متوقفة)، توقف الفحوص بدل تراكم الأخطاء. |
| Offline retry | 20 s | أثناء انقطاع الاتصال، كم مرة يُختبر إن كان TikTok قد صار في المتناول من جديد. |

## Storage

| الإعداد | الافتراضي | ملاحظات |
|---|---|---|
| Data folder | auto | المجلد الرئيسي لبيانات التطبيق. اتركه فارغًا لموقع Windows القياسي. _(إعادة تشغيل)_ |
| Downloads folder | auto | مكان المنشورات والقصص المحفوظة. اتركه فارغًا لإبقائها في مجلد البيانات. _(إعادة تشغيل)_ |
| Recordings folder | auto | مكان البثوث المسجَّلة. اختر قرصًا كبيرًا إذا كنت تسجّل كثيرًا. _(إعادة تشغيل)_ |
| Chat logs folder | auto | مكان دردشات البث المحفوظة. _(إعادة تشغيل)_ |
| Keep logs for | 14 days | تُحذف ملفات السجل القديمة بعد هذا العدد من الأيام. |
| Keep cache for | 30 days | تُمسح الملفات المؤقتة (الصور والمعاينات) بعد هذا العدد من الأيام. |
| Keep activity for | 365 days | تُزال مدخلات Activity الأقدم من هذه المدة. |
| Clean up automatically | Off | يطبّق القواعد أدناه من تلقاء نفسه بضع مرات في اليوم. Off: لا يُزال شيء مما يلي حتى تنظّف بنفسك. |
| Keep recordings for | 0 days | التسجيلات الأقدم من هذه المدة تنتقل إلى سلة المحذوفات. 0 يبقيها للأبد. |
| Most space for recordings | 0 GB | حين تشغل التسجيلات مساحة أكبر من هذه، يُزال الأقدم أولًا. 0 يعني بلا حد. |
| Keep saved posts for | 0 days | المنشورات والقصص المحفوظة الأقدم من هذه المدة تنتقل إلى سلة المحذوفات. 0 يبقيها للأبد. |
| Keep chat and gifts of lives for | 0 days | البثوث الأقدم تفقد دردشتها وهداياها، فتخرج من Replay وSearch وInsights. 0 يبقيها للأبد. |
| Keep clips for | 0 days | المقاطع ومقاطع أبرز اللحظات الأقدم من هذه المدة تنتقل إلى سلة المحذوفات. 0 يبقيها للأبد. |
| Keep exports for | 0 days | الملفات المصدَّرة الأقدم من هذه المدة تنتقل إلى سلة المحذوفات. 0 يبقيها للأبد. |
| Keep screenshots and app recordings for | 0 days | لقطات الشاشة وتسجيلات التطبيق والبطاقات الأقدم من هذه المدة تنتقل إلى سلة المحذوفات. 0 يبقيها للأبد. |
| Keep follower history for | 0 days | تُزال نقاط مخطط المتابعين الأقدم من هذه المدة. 0 يبقي السجل كاملًا. |
| Keep post view samples for | 0 days | تُزال قراءات مشاهدات المنشورات الأقدم من هذه المدة. 0 يبقيها كلها. |
| Keep "no longer listed" followers for | 0 days | الأشخاص الذين غادروا قائمة المتابعين يُنسَون بعد هذه المدة. 0 يبقيهم للأبد. |
| Keep remembered viewers for | 0 days | المشاهدون الذين لم يُرَوا في بث طوال هذه المدة يُنسَون. 0 يبقيهم للأبد. |

## Updates

| الإعداد | الافتراضي | ملاحظات |
|---|---|---|
| Check GitHub for app updates | On | يبحث عن إصدار أحدث من TT HostKit مرة في اليوم. |
| Install app updates automatically | Off | يثبّت الإصدارات الجديدة من تلقاء نفسه. Off: يُسأل أولًا. ولا يحدّث أبدًا أثناء تسجيل. |
| Include pre-releases | Off | يعرض أيضًا إصدارات تجريبية قبل اكتمالها. اتركه متوقفًا للاستقرار. |
| Auto-update tools | On | يُبقي أدوات التنزيل محدّثة. TikTok يتغير كثيرًا، وهذا يحافظ على عمل الأشياء. |
| Check every | 24 h | كم مرة يُبحث عن تحديثات. |
| Update yt-dlp | On | يُبقي أداة تنزيل الفيديو محدّثة. |
| Update gallery-dl | On | يُبقي أداة تنزيل الصور محدّثة. |
| Update TikTokLive | Within 7.x only | يُبقي أداة دردشة البث محدّثة. 'Within 7.x' يتجنب التغييرات الكبيرة التي قد تعطّل ميزات. |
