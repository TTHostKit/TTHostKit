# সেটিংসের রেফারেন্স

প্রতিটি সেটিং **Settings** পাতায় আছে এবং বদলানোর সঙ্গে সঙ্গে সংরক্ষিত হয়। এই পাতাটি `tthostkit/settings_schema.py` থেকে তৈরি।

**প্রতি অ্যাকাউন্ট** সেটিং **Accounts → Overrides**-এর মধ্যে একটি অ্যাকাউন্টের জন্য আলাদা করে বদলানো যায়। **রিস্টার্ট** মানে অ্যাপ রিস্টার্ট করার পর পরিবর্তনটি কাজ করে।

## General

| Setting | Default | Notes |
|---|---|---|
| Language | auto | অ্যাপের ভাষা। পাশের English বোতামটি সবসময় আবার ইংরেজিতে ফিরিয়ে আনে। |
| Theme | Dark | গাঢ় বা হালকা রং। 'Follow Windows' আপনার Windows সেটিংয়ের সঙ্গে মেলে। |
| Sidebar | Pinned open | Pinned মেনুটি খোলা রাখে। Auto-hide এটিকে আইকনে ছোট করে দেয় এবং মাউস নিলে খোলে। |
| Sidebar side | Follow the language | মেনু বাঁয়ে বা ডানে রাখে। 'Follow the language' আরবি ও উর্দুর জন্য ডানে, বাকি ভাষায় বাঁয়ে রাখে। |
| Back and Forward bar | On | আপনি কোথা থেকে এসেছেন তা দেখায়, ওপরে ডানে Back ও Forward সহ। Alt+Left, Alt+Right ও মাউসের পাশের বোতামও কাজ করে। |
| Start with Windows | On | Windows-এ সাইন ইন করলে TT HostKit নিজে থেকে খোলে, তাই কোনো লাইভ মিস হয় না। |
| Start minimised to tray | On | Windows-এর সঙ্গে শুরু হলে উইন্ডো না খুলে চুপচাপ ট্রেতে অপেক্ষা করে। |
| Close button hides to tray | Off | On হলে X উইন্ডোটি ট্রে আইকনে লুকিয়ে রাখে এবং নজর রাখা চালিয়ে যায়। Off হলে X অ্যাপটি পুরোপুরি বন্ধ করে। |
| Ask before quitting | Off | বন্ধ করার আগে 'Are you sure?' জিজ্ঞেস করে, যাতে ভুলে নজর রাখা থামিয়ে না ফেলেন। |
| Log level | Info | Logs পাতায় কতটা বিস্তারিত তথ্য যাবে। সমস্যা জানানো ছাড়া Info-তেই রাখুন। |
| Browse | On | মেনুতে Browse দেখায়। অ্যাপের ভেতরে TikTok না দেখলে বন্ধ করুন; কিছুই মোছা হয় না। |
| Analytics | On | মেনুতে Analytics দেখায়। শুধু লাইভ রেকর্ড করলে বন্ধ করুন; কিছুই মোছা হয় না। |
| Search | On | মেনুতে Search দেখায়। চ্যাট ও মানুষ না খুঁজলে বন্ধ করুন; কিছুই মোছা হয় না। |
| Activity | On | মেনুতে Activity দেখায়। ঘটনার তালিকা না পড়লে বন্ধ করুন; সেগুলো তবু জমা থাকে। |
| Recordings | On | মেনুতে Recordings দেখায়। লাইভ রেকর্ড না করলে বন্ধ করুন; আগে সংরক্ষিত ফাইল থেকে যায়। |
| Live co-pilot | On | Analytics-এ ও লাইভ ভিউয়ারে Co-pilot বোতাম দেখায়। নিজে লাইভ না করলে বন্ধ করুন; কিছুই মোছা হয় না। |

## Monitoring

| Setting | Default | Notes |
|---|---|---|
| Profile check interval | 900 s | নতুন ফলোয়ার এবং নাম, বায়ো ও ছবির পরিবর্তনের জন্য প্রতিটি মানুষের প্রোফাইল কত ঘন ঘন দেখা হবে। _(প্রতি অ্যাকাউন্ট)_ |
| Posts check interval | 1200 s | নতুন ভিডিও ও ছবির পোস্ট কত ঘন ঘন খোঁজা হবে। _(প্রতি অ্যাকাউন্ট)_ |
| Stories check interval | 1800 s | নতুন স্টোরি কত ঘন ঘন খোঁজা হবে। স্টোরি ২৪ ঘণ্টা পরে মিলিয়ে যায়, তাই প্রতি ৩০ মিনিটই যথেষ্ট। _(প্রতি অ্যাকাউন্ট)_ |
| Follower / following list interval | 86400 s | ফলোয়ার ও ফলোয়িং তালিকা কত ঘন ঘন আবার পড়া হবে। তালিকাগুলো বড়, তাই দিনে একবারই ঠিক। _(প্রতি অ্যাকাউন্ট)_ |
| Live check interval | 60 s | কেউ লাইভে এসেছে কি না কত ঘন ঘন দেখা হবে। কম মানে দ্রুত অ্যালার্ট কিন্তু বেশি ট্রাফিক। _(প্রতি অ্যাকাউন্ট)_ |
| Check more often near usual live times | On | কোনো অ্যাকাউন্ট সাধারণত যে সময়ে লাইভে আসে তার আশেপাশে চেক দ্বিগুণ ঘন ঘন চলে (৩০ সেকেন্ডের কম কখনো নয়)। _(প্রতি অ্যাকাউন্ট)_ |
| Jitter | 20 % | প্রতিটি চেকের সময়ে সামান্য এলোমেলো ভাব যোগ করে, যাতে অ্যাপ রোবটের মতো কম আচরণ করে। |
| Stagger between accounts | 8 s | অ্যাপ শুরু হলে সবাইকে একসঙ্গে না দেখে প্রথম চেকগুলো ছড়িয়ে দেয়। |
| Concurrent requests | 3 | একই সময়ে কয়টি চেক চলতে পারবে। কম হলে আপনার সংযোগের ওপর চাপ কম পড়ে। |
| Request timeout | 30 s | TikTok-এর উত্তরের জন্য কতক্ষণ অপেক্ষা করে সেই চেকটি ছেড়ে দেওয়া হবে। |
| Backoff base | 60 s | চেক ব্যর্থ হলে আবার চেষ্টার আগে এত সময় অপেক্ষা করে। প্রতিবার ব্যর্থ হলে অপেক্ষা দ্বিগুণ হয়। |
| Backoff ceiling | 600 s | কিছু বারবার ব্যর্থ হলে পুনরায় চেষ্টার মধ্যে অ্যাপ সর্বোচ্চ এত সময় অপেক্ষা করবে। |
| Alert after consecutive failures | 5 | কোনো অ্যাকাউন্টের এতগুলো চেক পরপর ব্যর্থ হলে আপনাকে জানায়। |
| Follower milestone step | 1000 | ফলোয়ার কোনো গোল সংখ্যা পেরোলে অ্যালার্ট দেয়, যেমন প্রতি ১,০০০-এ। বন্ধ করতে 0 দিন। _(প্রতি অ্যাকাউন্ট)_ |
| Minimum gap between history points | 600 s | কিছু না বদলালে ফলোয়ার চার্টে কত ঘন ঘন একটি বিন্দু সংরক্ষিত হবে। পরিবর্তন সবসময় সংরক্ষিত হয়। |

## Live

| Setting | Default | Notes |
|---|---|---|
| Auto-connect to live chat | On | কেউ লাইভে এলে চুপচাপ (লগইন ছাড়া) চ্যাটে ঢুকে মন্তব্য, গিফট ও গেস্ট লগ করে। _(প্রতি অ্যাকাউন্ট)_ |
| Auto-open live viewer | Off | কেউ লাইভে আসামাত্র লাইভ ভিউয়ার উইন্ডো নিজে থেকে খোলে। _(প্রতি অ্যাকাউন্ট)_ |
| Auto-record lives | Off | প্রতিটি লাইভ নিজে থেকে আপনার পিসিতে ভিডিও ফাইলে রেকর্ড করে। _(প্রতি অ্যাকাউন্ট)_ |
| Viewer starts muted | On | লাইভ ভিউয়ার শব্দ বন্ধ অবস্থায় খোলে। শব্দ চালাতে স্পিকারে ক্লিক করুন। |
| Viewer volume | 60 % | লাইভ ভিউয়ারের শুরুর ভলিউম। |
| Stream quality | Best available | দেখা ও রেকর্ডের জন্য ভিডিওর মান। কম হলে ইন্টারনেট ও ডিস্ক কম লাগে। |
| Save chat logs | On | প্রতিটি লাইভের চ্যাট, গিফট ও গেস্টের একটি কপি রাখে, যাতে পরে পড়তে পারেন। _(প্রতি অ্যাকাউন্ট)_ |
| Log viewer joins | Off | লাইভে যারা ঢোকে তাদেরও লগ করে। মানুষ চিনে রাখতে কাজে লাগে, কিন্তু লগ অনেক বড় হয়ে যায়। |
| Chat lines kept in viewer | 2000 | ভিউয়ার স্ক্রিনে কয়টি চ্যাট বার্তা ধরে রাখে। পুরনোগুলো স্ক্রল করে সরে যায়। |
| Reconnect attempts | 5 | তারা লাইভে থাকা অবস্থায় সংযোগ ছিঁড়ে গেলে এতবার আবার সংযোগের চেষ্টা করে। |
| End-of-live grace | 90 s | সংযোগ ছিঁড়ে যাওয়ার পর লাইভ সত্যিই শেষ কি না ঠিক করার আগে এত সময় অপেক্ষা করে। |
| Chat keywords to alert on | auto | লাইভ চ্যাটে যে শব্দ বা নাম শুনতে চান, কমা দিয়ে আলাদা করে। কেউ বললে আপনি অ্যালার্ট পান। _(প্রতি অ্যাকাউন্ট)_ |
| Keyword alert cooldown | 120 s | কীওয়ার্ড অ্যালার্টের পর একই লাইভে একই শব্দের জন্য এত সময় চুপ থাকে। |
| ffmpeg | auto | লাইভ রেকর্ড করার বিনামূল্যের টুল। খালি রাখলে অ্যাপ নিজেই এটি খুঁজে নেয়। |
| Recordings to keep per account | 0 recordings | প্রতিটি অ্যাকাউন্টের শুধু নতুনতম রেকর্ডিংগুলো রাখা হয়; পুরনোগুলো রিসাইকেল বিনে যায়। 0 হলে সব রাখে। _(প্রতি অ্যাকাউন্ট)_ |
| Make recordings smaller | Off: keep as recorded | লাইভ শেষ হলে রেকর্ডিং আবার এনকোড করে, যাতে কম জায়গা নেয়। কিছুক্ষণ পিসির প্রসেসর ব্যবহার করে। _(প্রতি অ্যাকাউন্ট)_ |
| Custom: quality number | 29 | Custom-এর জন্য। 18 প্রায় রেকর্ডের মতোই, 40 খুব ছোট ও ঝাপসা। বেশিরভাগ লাইভের জন্য 26 থেকে 32 ঠিক। _(প্রতি অ্যাকাউন্ট)_ |
| Custom: picture size | Keep the size | Custom-এর জন্য। ছবিটিকেই ছোট করে, যাতে সবচেয়ে বেশি জায়গা বাঁচে। _(প্রতি অ্যাকাউন্ট)_ |
| Encode with | H.265: smallest | H.265 সবচেয়ে ছোট ফাইল বানায়। H.264 বড়, কিন্তু পুরনো ফোন ও এডিটরসহ সবকিছুতে চলে। |
| Recording format | MP4 (remux after) | রেকর্ডিংয়ের ফাইলের ধরন। MP4 সবখানে চলে। TS হলো কাঁচা ফাইল এবং পিসি ক্র্যাশ করলে সবচেয়ে নিরাপদ। |
| Maximum recording length | 6.0 h | এত সময় পরে রেকর্ডিং থামায়, যাতে ভুলে যাওয়া লাইভ আপনার ডিস্ক ভরে না ফেলে। _(প্রতি অ্যাকাউন্ট)_ |
| Stop recording below free space | 5.0 GB | ডিস্ক এতটা ভরে এলে রেকর্ডিং থামায়। |
| Warn when free space is below | 10.0 GB | রেকর্ডিংয়ের ড্রাইভে ফাঁকা জায়গা এর চেয়ে কম হলে, রেকর্ডিং থামানোর আগেই, Recording status সতর্ক করে। |

## Guests & audience

| Setting | Default | Notes |
|---|---|---|
| Detect guests in watched rooms | On | একাধিক গেস্টের লাইভে হোস্টের সঙ্গে কে যোগ দিল তা স্ক্রিনে দেখায়। _(প্রতি অ্যাকাউন্ট)_ |
| Alert on every guest | Off | প্রতিটি গেস্টের জন্য অ্যালার্ট। Off হলে আপনি যাদের নজরে রাখেন তাদের কেউ গেস্ট হয়ে যোগ দিলেই শুধু অ্যালার্ট। |
| Resolve guest names | On | চ্যাটে বা আগের লাইভে দেখা মানুষের সঙ্গে মিলিয়ে গেস্টদের নাম বসায়। |
| Audience spotting | On | যাদের আপনি গুরুত্ব দেন তাদের জন্য লাইভ চ্যাটে নজর রাখে এবং তারা এলে জানায়। |
| Spot watched accounts in audiences | On | আপনার Accounts তালিকার অ্যাকাউন্টগুলো অন্য কারও লাইভে দেখা গেলে সেটিও ধরে। |
| Extra people to spot | auto | লাইভে খুঁজে দেখার জন্য অন্য @username, কমা দিয়ে আলাদা করে। তাদের নজরে রাখতে হবে না। |
| Spot alert cooldown per person/room | 1800 s | কাউকে দেখতে পাওয়ার পর একই লাইভে তার সম্পর্কে আবার অ্যালার্টের আগে এত সময় অপেক্ষা করে। |

## Followers & following

| Setting | Default | Notes |
|---|---|---|
| Cache follower and following lists | On | প্রতিটি অ্যাকাউন্টকে কারা ফলো করে ও সে কাদের ফলো করে তার একটি কপি রাখে, যাতে খুঁজতে ও পরিবর্তন দেখতে পারেন। _(প্রতি অ্যাকাউন্ট)_ |
| Cache followers | On | যারা তাদের ফলো করে সেই তালিকা ধরে। _(প্রতি অ্যাকাউন্ট)_ |
| Cache following | On | তারা যাদের ফলো করে সেই তালিকা ধরে। _(প্রতি অ্যাকাউন্ট)_ |
| Most people kept per list | 20000 | এতজন মানুষের পর তালিকা পড়া থামায়। বিশাল তালিকায় অনেক সময় ও অনেক রিকোয়েস্ট লাগে। _(প্রতি অ্যাকাউন্ট)_ |
| Pause between pages | 1.5 s | তালিকার প্রতিটি পাতার মাঝে ছোট বিরতি, যাতে TikTok-এ খুব দ্রুত চাপ না পড়ে। |

## Insights & clips

| Setting | Default | Notes |
|---|---|---|
| Value of one diamond | 0.005 | একটি গিফট ডায়মন্ড মোটামুটি কত আয় করে, আয়ের আনুমানিক হিসাবে ব্যবহৃত। আসল পেমেন্ট ভিন্ন হয়। _(প্রতি অ্যাকাউন্ট)_ |
| Currency symbol | $ | আয়ের আনুমানিক হিসাবের পাশে দেখানো মুদ্রার চিহ্ন। _(প্রতি অ্যাকাউন্ট)_ |
| Clip lead-in | 15 s | ক্লিপ বানানোর সময় হাইলাইটের আগের কতটা ভিডিও রাখা হবে। |
| Clip lead-out | 20 s | ক্লিপ বানানোর সময় হাইলাইটের পরের কতটা ভিডিও রাখা হবে। |
| Clip export | Instant, lossless | Instant দ্রুত এবং পুরো মান রাখে, কিন্তু এক সেকেন্ড আগে শুরু হতে পারে। Frame-accurate ঠিক জায়গায় কাটে কিন্তু ধীর। |
| Chat subtitle display time | 4.0 s | এক্সপোর্ট করা চ্যাট সাবটাইটেলে প্রতিটি চ্যাট বার্তা কতক্ষণ স্ক্রিনে থাকে। |
| Gone quiet after | 3 lives | কোনো শীর্ষ সমর্থক আপনার এতগুলো লাইভ পরপর মিস করলে তাকে 'gone quiet' চিহ্ন দেওয়া হয়। |
| Follower attribution window | 172800 s | নতুন বা হারানো ফলোয়ারের কৃতিত্ব তার আগের এই সময়ের মধ্যে শেষ লাইভ বা পোস্টকে দেওয়া হয়। |
| Highlight reel length | 60 s | স্বয়ংক্রিয় হাইলাইট রিল মোটামুটি কত লম্বা হবে। |
| Captions on reel moments | On | রিলের প্রতিটি মুহূর্তে একটি ছোট ক্যাপশন দেখায়, যেমন 'Gift burst'। |
| Vertical reel (9:16) | On | TikTok, Reels ও Shorts-এর জন্য রিলটি লম্বা (৯:১৬) করে। Off হলে রেকর্ডিংয়ের আকারই থাকে। |

## Goals & reports

| Setting | Default | Notes |
|---|---|---|
| Monthly diamond goal | 0 | Analytics এর বিপরীতে আপনার গতি দেখায়। 0 = কোনো লক্ষ্য নেই। প্রতিটি অ্যাকাউন্টের নিজের লক্ষ্য থাকতে পারে। _(প্রতি অ্যাকাউন্ট)_ |
| Monthly follower goal | 0 | এক মাসে কতজন নতুন ফলোয়ার পেতে চান। 0 = কোনো লক্ষ্য নেই। প্রতিটি অ্যাকাউন্টের নিজের লক্ষ্য থাকতে পারে। _(প্রতি অ্যাকাউন্ট)_ |
| Make a monthly report | On | প্রতি মাসের শুরুতে, যে হোস্ট লাইভে এসেছে তাদের প্রত্যেকের জন্য আগের মাসের এক পাতার রিপোর্ট সংরক্ষিত হয়। |
| Tell me about unusual lives | On | লাইভের পর: কোনো রেকর্ড, বিরতির পর ফিরে আসা শীর্ষ গিফটার, বা আপনার স্বাভাবিকের চেয়ে অনেক কম কোনো লাইভ। |
| Raise the live goal when it is reached | Off | আপনি লক্ষ্যে পৌঁছালেই co-pilot-এর লক্ষ্য নিচের ধাপ অনুযায়ী ওপরে ওঠে। _(প্রতি অ্যাকাউন্ট)_ |
| Raise it by | 25 % | পরবর্তী লক্ষ্য কতটা বেশি হবে। _(প্রতি অ্যাকাউন্ট)_ |
| Never raise it past | 0 | 0 = কোনো সীমা নেই। _(প্রতি অ্যাকাউন্ট)_ |
| Show take-home money | Off | আনুমানিক মূল্যের পাশে প্ল্যাটফর্মের অংশ ও আপনার এজেন্সির ফি কাটার পর আপনি কত পান তা যোগ করে। _(প্রতি অ্যাকাউন্ট)_ |
| Platform's share | 0.0 % | ডায়মন্ডের মূল্যের যে অংশ প্ল্যাটফর্ম রাখে। আপনার ডায়মন্ড মূল্য যদি আগেই আপনার প্রাপ্য অঙ্ক হয়, তাহলে 0। _(প্রতি অ্যাকাউন্ট)_ |
| Agency's fee | 0.0 % | প্ল্যাটফর্মের অংশের পর যা বাকি থাকে তা থেকে নেওয়া হয়। _(প্রতি অ্যাকাউন্ট)_ |
| Show the forecast | On | আপনার পরিকল্পিত ঘণ্টার জন্য ডায়মন্ডের একটি আনুমানিক হিসাব, Analytics → Overview-তে। |
| Hours I plan to go live | 10.0 h | পূর্বাভাসটি এতটা সময়ের জন্য। _(প্রতি অ্যাকাউন্ট)_ |
| Base it on my last | 12 lives | হিসাবে সাম্প্রতিক কয়টি লাইভ ব্যবহার হবে। |
| Ideal length: lives needed | 2 lives | লাইভের কোনো অংশের বিচার তখনই হয় যখন অন্তত এতগুলো লাইভ ততক্ষণ চলেছে। |
| Ideal length: tailing off means | 40 % | হার তখন কমে গেছে ধরা হয় যখন তা আপনার সেরা অংশের এই শতাংশের নিচে থাকে। |
| Hosts side by side: measures | auto | সবকিছুর জন্য খালি রাখুন। বেছে নিন: lives, hours, diamonds, value, rate, gifters, peak, viewers, comments, follows। |
| Rival to compare with | auto | এই অ্যাপ যার ওপর নজর রাখে এমন অন্য হোস্টের @username। খালি = যে নজরে-রাখা হোস্টের সঙ্গে আপনার সবচেয়ে বেশি দর্শক মেলে। _(প্রতি অ্যাকাউন্ট)_ |
| Posts: a live counts as following if within | 24 h | একটি পোস্ট ও পরবর্তী লাইভ শুরুর মধ্যবর্তী ঘণ্টা। |
| Posts: compare with my last | 10 lives | আপনার স্বাভাবিক হলো এর আগের এতগুলো লাইভের মাঝের হার। |
| Posts: a gap needs at least | 2 posts | পোস্ট করা ও লাইভে আসার মাঝের বিরতিকে সেরা বলা হয় শুধু এতগুলো পোস্ট থাকলে। |
| Posts: your usual needs at least | 5 posts | একই বয়সে অন্তত এতগুলো অন্য পোস্টের তথ্য থাকলেই একটি পোস্টকে আপনার স্বাভাবিকের ওপরে বা নিচে বলা হয়। |
| Posts: a best day or hour needs at least | 3 posts | কোনো দিন বা ঘণ্টাকে পোস্ট করার সেরা সময় বলা হয় শুধু তাতে অন্তত এতগুলো পোস্ট থাকলে। |
| Posts: taking off means | 3.0 times usual | একই বয়সে অ্যাকাউন্টের স্বাভাবিকের এত গুণে ভিউ পৌঁছালে সাম্প্রতিক পোস্টটি ছড়িয়ে পড়ছে ধরা হয়। কম করলে অ্যালার্ট বেশি আসে। _(প্রতি অ্যাকাউন্ট)_ |
| Best times: diamonds per viewer hour | On | Best times হিটম্যাপে এই পরিমাপটি যোগ করে। |
| Message for a supporter gone quiet | Hi {name}, we have missed you in {host}'s lives. Hope to see you again soon! | ক্লিপবোর্ডে কপি হয়, যাতে আপনি নিজে পাঠাতে পারেন। আপনি {name}, {username}, {host} ও {days} ব্যবহার করতে পারেন। _(প্রতি অ্যাকাউন্ট)_ |

## Live helpers

| Setting | Default | Notes |
|---|---|---|
| Warn when the room is emptying | On | দর্শক বা চ্যাট দ্রুত কমলে co-pilot সতর্ক করে। |
| Warn at a fall of | 30 % | দর্শক বা চ্যাট কতটা কমলে তা পতন ধরা হবে। |
| Measured over | 120 s | যে সময়ের মধ্যে পতন মাপা হয়। |
| Then stay quiet for | 300 s | যাতে একটি মন্দা বারবার সতর্ক না করে। |
| Watch | Viewers and chat | দর্শক সংখ্যা, চ্যাটের হার, না দুটোই দেখা হবে। |
| Tell me when a top supporter arrives | On | নিচের সেগমেন্টের কেউ আপনার লাইভে যোগ দিলে co-pilot-এ দেখায়। |
| Which supporters | Whale, Regular | Analytics → Gifters থেকে সেগমেন্ট: Whale, Regular, New, Lapsed, One-time, Occasional। |
| Sound | No sound | কোনো শীর্ষ সমর্থক এলে এই পিসিতে বাজে এমন একটি শব্দ। |
| Show the battle gap | On | ব্যাটল বারের নিচে: ব্যবধান, প্রতিটি পক্ষ কত দ্রুত স্কোর করছে, আর সমান হতে আপনার কী দরকার। |
| Highlight the last | 30 s | ব্যাটলের শেষ সেকেন্ডগুলো হাইলাইট করা হয়। |
| Scoring rate measured over | 30 s | ব্যাটল বারের নিচের স্কোরের হার এই সময়ের গড়ে হিসাব করা হয়। |
| Hide repeated messages | On | খুব বেশি বার আসা বার্তা co-pilot-এর তালিকা থেকে বাদ রাখা হয়। |
| Repeated at least | 3 times | একই বার্তা কতবার এলে তা লুকানো হবে। |
| Within | 60 s | পুনরাবৃত্তিগুলো এত সময়ের মধ্যে হতে হবে। |
| My warn words | auto | আপনার নিজের তালিকা। এর কোনো শব্দ থাকলে co-pilot মন্তব্যটি চিহ্নিত করে। TikTok-এর নিয়ম নিয়ে এটি কিছু বলে না। |
| Moderator view | Off | টাকার অঙ্ক ছাড়া co-pilot, যিনি রুমে সাহায্য করছেন তাঁর জন্য। |
| Panels to show | alerts, questions, returning, first, goal | এগুলোর যেকোনোটি: alerts, questions, returning, first, goal। |
| Digest after every live | On | সেরা মুহূর্ত, সবচেয়ে বড় দর্শক পতন, নতুন শীর্ষ গিফটার ও কিছু পরামর্শ, লাইভ শেষ হলে সংরক্ষিত হয়। |
| Top moments to list | 5 | ডাইজেস্টে লাইভের কয়টি সেরা মুহূর্ত তালিকাভুক্ত হবে। |
| Drop-offs to list | 3 | ডাইজেস্টে দর্শক কমার কয়টি সবচেয়ে বড় ঘটনা তালিকাভুক্ত হবে। |
| A drop-off is a fall of | 20 % | এক মিনিট থেকে পরের মিনিটে দর্শক এই শতাংশ কমে গেলে। |
| Top gifters to check for new faces | 5 | এতজন শীর্ষ গিফটারের মধ্যে নতুন কেউ থাকলে ডাইজেস্ট তার নাম বলে। |
| Overlays for OBS | Off | শুধু এই পিসিতে পাঁচটি ব্রাউজার-সোর্স পাতা চালু করে: লক্ষ্যের বার, গিফটার লিডারবোর্ড, সাম্প্রতিক গিফট, পোলের ফল ও গিভঅ্যাওয়ের বিজয়ী। _(রিস্টার্ট)_ |
| Port | 8765 | পাতাগুলো এই পিসিতে http://127.0.0.1:<port>/ ঠিকানায় আছে। _(রিস্টার্ট)_ |
| Leaderboard rows | 5 | লিডারবোর্ড ওভারলে কতজন গিফটার দেখায়। |
| Recent gifts shown | 6 | সাম্প্রতিক-গিফট ওভারলে সবচেয়ে নতুন কয়টি গিফট দেখায়। |
| Gift-tier triggers | Off | কোনো গিফট একটি টিয়ারে পৌঁছালে অন্য টুলের জন্য Triggers/events.jsonl-এ ও ওভারলে সার্ভারে একটি লাইন লেখে। |
| Tiers (diamonds) | 100, 1000, 5000 | একটি গিফট যে সর্বোচ্চ টিয়ারে পৌঁছায় সেটিই চালু হয়। |
| Remind me before a planned live | 15 min | আপনার সাপ্তাহিক পরিকল্পনার (co-pilot → Before you go live) কোনো স্লটের এত আগে একটি অ্যালার্ট। 0 = কোনো রিমাইন্ডার নেই। |
| Speak alerts during a live | Off | লাইভের জন্য co-pilot খোলা থাকলে, পিসি নিচে বেছে নেওয়া ঘটনাগুলো মুখে বলে। লাইভে নিজে কিছুই পাঠানো হয় না। |
| Mute voice alerts for now | Off | আপনার পছন্দ না বদলেই কথা ও শব্দ বন্ধ করে। co-pilot-এর স্পিকার বোতামও একই কাজ করে। |
| A gift arrives | Say it | নিচের মাপের সমান বা তার বেশি একটি গিফট এলে কী হবে: তার প্রেরক ও নাম বলা হয়, বা একটি ছোট শব্দ বাজে। |
| Only gifts worth at least | 100 diamonds | ছোট গিফটগুলো চুপ থাকে, যাতে একগাদা গোলাপ আপনার কথার ওপর কথা না বলে। |
| A top supporter arrives | Say it | আপনার বেছে নেওয়া সেগমেন্টের (ওপরের Supporter arrives) কেউ যোগ দিলে: 'Maya is here', বা একটি ছোট শব্দ। |
| A new follower | Nothing | লাইভ চলাকালীন কেউ ফলো করলে। ডিফল্টে বন্ধ: ব্যস্ত লাইভে এতে অনেক কথা হয়ে যায়। |
| A question in chat | Nothing | কোনো মন্তব্য প্রশ্নচিহ্নে শেষ হলে সেটি পড়ে শোনানো হয়। ডিফল্টে বন্ধ। |
| Voice volume | 80 % | কণ্ঠ কতটা জোরে হবে। শব্দ আপনার সিস্টেমের ভলিউম ব্যবহার করে। |
| Voice speed | 0 | 0 হলো কণ্ঠের স্বাভাবিক গতি। কম মানে ধীর, বেশি মানে দ্রুত। |
| Voice | auto | ইনস্টল করা একটি কণ্ঠের নাম। খালি = আপনার সিস্টেমের ডিফল্ট। co-pilot-এর Voice alerts-এর তালিকা থেকে বেছে নিন। |
| Pause between lines | 1.5 s | প্রতিটি বলা লাইনের পর রাখা নীরবতা, যাতে অ্যালার্ট কখনো একসঙ্গে মিশে না যায়। |
| Lines that may wait | 5 | এর চেয়ে বেশি লাইন অপেক্ষায় থাকলে সবচেয়ে পুরনোটি বাদ যায়, যাতে গিফটের ঝড়ে কণ্ঠ কয়েক মিনিট কথা না বলে। |

## Live co-pilot

| Setting | Default | Notes |
|---|---|---|
| Goal | Diamonds | লাইভ চলাকালীন co-pilot উইন্ডোর অগ্রগতির বার কী গোনে। |
| Goal target | 1000 | এক লাইভে যে সংখ্যায় পৌঁছাতে চান। 0 হলে লক্ষ্যের বার লুকানো থাকে। |
| Question stays open for | 180 s | উত্তর না পাওয়া প্রশ্ন সরে যাওয়ার আগে co-pilot-এ কতক্ষণ থাকে। |
| Window opacity | 92 % | co-pilot উইন্ডো কতটা স্বচ্ছ, যাতে অন্য অ্যাপের ওপরে রাখতে পারেন। |
| Text size | 13 px | co-pilot উইন্ডোর লেখার আকার। |
| Open when my account goes live | Off | নিচের অ্যাকাউন্টটি লাইভে এলে co-pilot নিজে থেকে খোলে। |
| My account | auto | আপনার নিজের @username। co-pilot এই অ্যাকাউন্টকে হোস্ট হিসেবে ধরে। |

## Weekly digest

| Setting | Default | Notes |
|---|---|---|
| Make a weekly digest | On | সপ্তাহে একবার বৃদ্ধি, সেরা লাইভ, শীর্ষ সমর্থক ও সেরা সময়ের এক পাতার সারাংশ বানায়। |
| Day | Monday | সাপ্তাহিক ডাইজেস্ট কোন দিন বানানো হবে। |
| Time | 09:00 | সাপ্তাহিক ডাইজেস্ট দিনের কোন সময়ে বানানো হবে। |
| Send headline to phone | On | ফোন অ্যালার্ট চালু থাকলে প্রধান সংখ্যাগুলোও আপনার ফোনে পাঠায়। |
| Open the digest when it is ready | Off | তৈরি হওয়ামাত্র ডাইজেস্টের পাতা আপনার ব্রাউজারে খোলে। |

## Posts

| Setting | Default | Notes |
|---|---|---|
| Track posts | On | নতুন ভিডিও ও ছবির পোস্টের ওপর নজর রাখে। _(প্রতি অ্যাকাউন্ট)_ |
| Auto-download new posts | On | প্রতিটি নতুন পোস্ট আসামাত্র আপনার পিসিতে সংরক্ষণ করে। _(প্রতি অ্যাকাউন্ট)_ |
| Download existing posts at first check | Off | অ্যাকাউন্ট যোগ করার সময় আগে থেকে থাকা পোস্টগুলোও সংরক্ষণ করে। _(প্রতি অ্যাকাউন্ট)_ |
| Track stories | On | নতুন স্টোরির ওপর নজর রাখে। _(প্রতি অ্যাকাউন্ট)_ |
| Auto-download stories | On | ২৪ ঘণ্টা পরে মিলিয়ে যাওয়ার আগেই স্টোরি আপনার পিসিতে সংরক্ষণ করে। _(প্রতি অ্যাকাউন্ট)_ |
| Posts examined per check | 30 | প্রতিটি চেকে সবচেয়ে নতুন কয়টি পোস্ট দেখা হবে। কেউ খুব বেশি পোস্ট না করলে 30-ই যথেষ্ট। |
| yt-dlp format | bv*+ba/b | উন্নত: ডাউনলোডার কোন ভিডিওর মান বেছে নেবে। বদলানোর দরকার আছে বলে না জানলে যেমন আছে তেমনই রাখুন। |
| gallery-dl fallback for photo posts | On | প্রথম টুল না পারলে ছবির স্লাইডশোর জন্য দ্বিতীয় একটি ডাউনলোড টুল ব্যবহার করে। |
| Download timeout | 600 s | একটি ডাউনলোড এর চেয়ে বেশি সময় নিলে সেটি ছেড়ে দেয়। |
| Download sub-folder | {handle} | ডাউনলোড কীভাবে ফোল্ডারে সাজানো হবে, যেমন প্রতি অ্যাকাউন্টে একটি ফোল্ডার। |
| Latest posts shown for an account | 12 posts | একটি অ্যাকাউন্টের Overview শুরুতে কয়টি পোস্ট দেখায়। More চাপলে একই সংখ্যা আবার যোগ হয়। প্রতিটি অ্যাকাউন্টের নিজের মান থাকতে পারে। _(প্রতি অ্যাকাউন্ট)_ |
| Track post performance | On | প্রতিটি সাম্প্রতিক পোস্টের ভিউ ও লাইক সময়ের সঙ্গে নথিভুক্ত করে, যাতে দেখতে পারেন তা কত দ্রুত বেড়েছে। _(প্রতি অ্যাকাউন্ট)_ |
| Sample views and likes every | 3600 s | ভিউ ও লাইক কত ঘন ঘন নোট করা হবে। এগুলো স্বাভাবিক পোস্ট চেকের সময়ে পড়া হয়। _(প্রতি অ্যাকাউন্ট)_ |
| Track each post for | 14 days | এর চেয়ে পুরনো পোস্টের আর নমুনা নেওয়া হয় না। |

## Notifications

| Setting | Default | Notes |
|---|---|---|
| Alerts on | On | Off হলে কোনো পপ-আপ ও ফোন অ্যালার্ট থাকে না। প্রতিটি অ্যাকাউন্ট আলাদা করে বন্ধ করা যায়; তার কার্যকলাপ তবু নথিভুক্ত থাকে। _(প্রতি অ্যাকাউন্ট)_ |
| Windows toasts | On | এই পিসিতে পপ-আপ নোটিফিকেশন দেখায়। |
| Toast sound | On | প্রতিটি পপ-আপের সঙ্গে শব্দ বাজায়। |
| Which sound | Windows default | অ্যালার্টে যে শব্দ বাজে। প্রতিটি অ্যাকাউন্টের নিজের শব্দ থাকতে পারে, যাতে না দেখেই বোঝা যায় এটি কার। _(প্রতি অ্যাকাউন্ট)_ |
| My own sound file | auto | 'My own sound file' বেছে নিলে যে .wav ফাইলটি বাজবে। প্রতিটি অ্যাকাউন্টের নিজের থাকতে পারে। _(প্রতি অ্যাকাউন্ট)_ |
| ntfy push to phone | Off | বিনামূল্যের ntfy অ্যাপ দিয়ে আপনার ফোনে অ্যালার্ট পাঠায়। সেট আপ করতে ওপরের QR কোড স্ক্যান করুন। |
| ntfy server | https://ntfy.sh | যে ntfy সেবা ব্যবহার হবে। নিজের সার্ভার না চালালে ntfy.sh-ই রাখুন। |
| ntfy topic | auto | ফোন অ্যালার্টের জন্য আপনার ব্যক্তিগত চ্যানেলের নাম। যে জানে সে-ই অ্যালার্টগুলো পড়তে পারে, তাই এটি গোপন রাখুন। |
| ntfy access token | auto | শুধু তখনই লাগে যখন আপনি পাসওয়ার্ড-সুরক্ষিত নিজের ntfy সার্ভার চালান। |
| Attach cover/avatar images | On | ফোন অ্যালার্টে প্রোফাইল ছবি বা ভিডিওর কভার যোগ করে। |
| Discord alerts for a team | Off | Events-এর নিচে টিক দেওয়া অ্যালার্টগুলো একটি Discord চ্যানেলে পাঠায়। সেই চ্যানেলের সবাই সেগুলো পড়তে পারে। |
| Discord webhook link | auto | চ্যানেলের সেটিংস (Integrations, Webhooks) থেকে webhook লিংকটি পেস্ট করুন। এটি গোপন রাখুন: এটি দিয়ে যে কেউ সেখানে পোস্ট করতে পারে। |
| Telegram alerts for a team | Off | Events-এর নিচে টিক দেওয়া অ্যালার্টগুলো আপনার নিজের বটের মাধ্যমে একটি Telegram চ্যাটে পাঠায়। সেই চ্যাটের সবাই সেগুলো পড়তে পারে। |
| Telegram bot token | auto | BotFather আপনার বটের জন্য যে টোকেনটি দিয়েছে। এটি গোপন রাখুন: এটি দিয়ে যে কেউ বট হয়ে বার্তা পাঠাতে পারে। |
| Telegram chat ID | auto | বট যে চ্যাট বা গ্রুপে পোস্ট করে তার নম্বর (গ্রুপের নম্বর - দিয়ে শুরু), বা একটি পাবলিক @channelname। |
| Do not disturb | Off | প্রতিটি অ্যালার্ট বন্ধ করে। সবকিছু তবু Activity-তে নথিভুক্ত থাকে। |
| Quiet hours | Off | নীরব সময় চালু করে, যেমন রাতভর। |
| Quiet from | 23:00 | নীরব সময় কখন শুরু হয়। |
| Quiet until | 07:30 | নীরব সময় কখন শেষ হয়। |
| During quiet hours | Deliver silently | নীরব সময়ে কী হবে: অ্যালার্ট নিঃশব্দে আসে, আটকে রাখা হয়, বা শুধু লাইভগুলো আসে। |
| Toast 'Mute' button duration | 60 min | পপ-আপের Mute বোতাম কতক্ষণ অ্যালার্ট বন্ধ রাখে। |

### Per-event notifications

| Event | Windows toast | Phone (ntfy) | ntfy priority |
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

| Setting | Default | Notes |
|---|---|---|
| Phone app | Off | কোড স্ক্যান করে পেয়ার করা ফোনগুলোকে ফোনের মাপের TT HostKit দেয়। শুধু আপনার নিজের Wi-Fi-তে; ডিফল্টে বন্ধ। |
| Let the phone make changes | On | On হলে পেয়ার করা ফোন থামাতে, চেক করতে, রেকর্ড করতে ও অ্যাকাউন্ট যোগ করতে পারে। Off হলে শুধু দেখতে পারে। এটি কখনো কিছু মুছতে পারে না। |
| Port | 8787 | যে পোর্টে ফোন অ্যাপ চালু থাকে। Windows একবার প্রাইভেট নেটওয়ার্কে এটি অনুমোদন করতে বলতে পারে: হ্যাঁ বলুন। |
| Pairing key | auto | পেয়ারিং কোডের ভেতরের গোপন চাবি। আপনার Wi-Fi-তে যার কাছে এটি আছে সে-ই ফোন অ্যাপ খুলতে পারে, তাই এটি গোপন রাখুন। |
| Show notes about viewers in the phone app | Off | On হলে দর্শকদের নিয়ে নোট ফোন অ্যাপে পেয়ার করা সবাইকে দেখায়। Off হলে সেগুলো শুধু এই পিসিতে থাকে। |
| View-only people may write notes | Off | On হলে শুধু-দেখার মানুষও দর্শকদের নোট ও হ্যান্ডওভার নোট লিখতে পারে। তারা তবু আর কিছুই বদলাতে পারে না। |

## Capture

| Setting | Default | Notes |
|---|---|---|
| Screenshot shortcut | Ctrl+Shift+S | অ্যাপের প্রতিটি উইন্ডোতে কাজ করে। খালি = কোনো শর্টকাট নেই। |
| Copy each screenshot to the clipboard | On | চ্যাট বা এডিটরে পেস্ট করার জন্য তৈরি থাকে। |
| Screenshots folder | auto | খালি = <data>/Screenshots। এর ভেতরে প্রতি অ্যাকাউন্টের জন্য একটি ফোল্ডার। |
| Record shortcut | Ctrl+Shift+R | সামনের উইন্ডোর রেকর্ডিং শুরু ও বন্ধ করে। খালি = কোনো শর্টকাট নেই। |
| Record sound | On | পিসি যা বাজাচ্ছে (লাইভ বা রিপ্লে, যেমন আপনি শোনেন) তা রেকর্ডিংয়ে যায়। |
| Recording shape | As the window | নির্দিষ্ট আকার বেছে নিলে উইন্ডোটি সেই ফ্রেমের ভেতরে বসে। |
| Save the last | 30 s | 'Save the last seconds' শর্টকাট চলমান রেকর্ডিং থেকে লাইভের কতটা অংশ কেটে নেয়। |
| Save the last seconds shortcut | Ctrl+Shift+L | খালি = কোনো শর্টকাট নেই। |
| Card size | 9:16 vertical, 1080x1920 (TikTok, Reels, Shorts) | শেয়ার কার্ড ও অ্যানিমেটেড কার্ডের আকার। |
| Show the TikTok safe-zone guide | Off | প্রেজেন্টেশন মোডে ও কার্ডের প্রিভিউতে TikTok-এর নিজের বোতাম ও ক্যাপশন কোথায় বসে তা চিহ্নিত করে। সংরক্ষিত ফাইলে কখনোই নয়। |
| Presentation mode shortcut | Ctrl+Shift+P | খালি = কোনো শর্টকাট নেই। Esc সবসময় প্রেজেন্টেশন মোড থেকে বের করে। |
| Text size in presentation mode | 125 % | বড় লেখা ফোনে ভালো পড়া যায়। 100 % স্বাভাবিক আকার। |
| Stamp captures with the brand | On | ওই হোস্টের স্ক্রিনশট, প্যানেলের ছবি ও রেকর্ডিংয়ের নিচে হোস্টের ছবি, হ্যান্ডেল ও আপনার কৃতিত্বসহ একটি সরু ফিতা যোগ করে। _(প্রতি অ্যাকাউন্ট)_ |
| Brand colour | #7C6CFF | #RRGGBB আকারে একটি রং। কার্ডে ও স্ট্যাম্পে ব্যবহৃত হয়। _(প্রতি অ্যাকাউন্ট)_ |
| Second brand colour | #22D3EE | #RRGGBB আকারে একটি রং। _(প্রতি অ্যাকাউন্ট)_ |
| Editor's credit | auto | যেমন: Edit by @yourname। কার্ডে ও স্ট্যাম্পে ছোট করে দেখানো হয়। _(প্রতি অ্যাকাউন্ট)_ |
| Hashtags for captions | #tiktoklive #live | তৈরি করা প্রতিটি ক্যাপশনে যোগ হয়। _(প্রতি অ্যাকাউন্ট)_ |

## TikTok account

| Setting | Default | Notes |
|---|---|---|
| Use my sign-in for checks | Off | আপনার অ্যাকাউন্ট যা দেখতে পায় চেক ও ডাউনলোডও তা দেখতে দেয়। Off সবচেয়ে নিরাপদ: টুল ব্যবহার করা অ্যাকাউন্টে TikTok সীমা দিতে পারে। |

## Network

| Setting | Default | Notes |
|---|---|---|
| Proxy | auto | আপনার VPN পুরো পিসি ঢেকে রাখলে খালি রাখুন। শুধু প্রক্সি অ্যাপ ব্যবহার করলেই এটি পূরণ করুন। _(রিস্টার্ট)_ |
| Browser impersonation | Chrome | TikTok-এর সঙ্গে কথা বলার সময় অ্যাপ কোন ব্রাউজার সাজে। Chrome সবচেয়ে ভালো চলে। |
| Pause checks while offline | On | TikTok-এ পৌঁছানো না গেলে (যেমন VPN বন্ধ), ত্রুটি জমতে না দিয়ে চেক থামিয়ে রাখে। |
| Offline retry | 20 s | অফলাইন থাকলে TikTok আবার পৌঁছানো যায় কি না কত ঘন ঘন পরীক্ষা করা হবে। |

## Storage

| Setting | Default | Notes |
|---|---|---|
| Data folder | auto | অ্যাপের ডেটার মূল ফোল্ডার। Windows-এর সাধারণ স্থানের জন্য খালি রাখুন। _(রিস্টার্ট)_ |
| Downloads folder | auto | সংরক্ষিত পোস্ট ও স্টোরি যেখানে যায়। ডেটা ফোল্ডারে রাখতে খালি রাখুন। _(রিস্টার্ট)_ |
| Recordings folder | auto | রেকর্ড করা লাইভ যেখানে যায়। বেশি রেকর্ড করলে বড় একটি ড্রাইভ বেছে নিন। _(রিস্টার্ট)_ |
| Chat logs folder | auto | সংরক্ষিত লাইভ চ্যাট যেখানে যায়। _(রিস্টার্ট)_ |
| Keep logs for | 14 days | এত দিন পরে পুরনো লগ ফাইল মুছে ফেলা হয়। |
| Keep cache for | 30 days | এত দিন পরে অস্থায়ী ফাইল (ছবি, প্রিভিউ) পরিষ্কার করা হয়। |
| Keep activity for | 365 days | এর চেয়ে পুরনো Activity এন্ট্রি সরিয়ে ফেলা হয়। |
| Clean up automatically | Off | নিচের নিয়মগুলো দিনে কয়েকবার নিজে থেকে প্রয়োগ করে। Off হলে আপনি হাতে পরিষ্কার না করা পর্যন্ত নিচের কিছুই সরানো হয় না। |
| Keep recordings for | 0 days | এর চেয়ে পুরনো রেকর্ডিং রিসাইকেল বিনে যায়। 0 হলে চিরদিন রাখে। |
| Most space for recordings | 0 GB | রেকর্ডিং এর চেয়ে বেশি জায়গা নিলে সবচেয়ে পুরনোগুলো আগে যায়। 0 মানে কোনো সীমা নেই। |
| Keep saved posts for | 0 days | এর চেয়ে পুরনো সংরক্ষিত পোস্ট ও স্টোরি রিসাইকেল বিনে যায়। 0 হলে চিরদিন রাখে। |
| Keep chat and gifts of lives for | 0 days | পুরনো লাইভ তাদের চ্যাট ও গিফট হারায়, তাই সেগুলো Replay, Search ও Insights থেকে বাদ পড়ে। 0 হলে চিরদিন রাখে। |
| Keep clips for | 0 days | এর চেয়ে পুরনো ক্লিপ ও হাইলাইট রিল রিসাইকেল বিনে যায়। 0 হলে চিরদিন রাখে। |
| Keep exports for | 0 days | এর চেয়ে পুরনো এক্সপোর্ট করা ফাইল রিসাইকেল বিনে যায়। 0 হলে চিরদিন রাখে। |
| Keep screenshots and app recordings for | 0 days | এর চেয়ে পুরনো স্ক্রিনশট, অ্যাপ রেকর্ডিং ও কার্ড রিসাইকেল বিনে যায়। 0 হলে চিরদিন রাখে। |
| Keep follower history for | 0 days | এর চেয়ে পুরনো ফলোয়ার চার্টের বিন্দু সরিয়ে ফেলা হয়। 0 হলে পুরো ইতিহাস রাখে। |
| Keep post view samples for | 0 days | এর চেয়ে পুরনো পোস্টের ভিউয়ের তথ্য সরিয়ে ফেলা হয়। 0 হলে সব রাখে। |
| Keep "no longer listed" followers for | 0 days | যারা ফলোয়ার তালিকা ছেড়ে গেছে তাদের এত সময় পরে ভুলে যাওয়া হয়। 0 হলে চিরদিন রাখে। |
| Keep remembered viewers for | 0 days | যে দর্শককে এত সময় কোনো লাইভে দেখা যায়নি তাকে ভুলে যাওয়া হয়। 0 হলে চিরদিন রাখে। |

## Updates

| Setting | Default | Notes |
|---|---|---|
| Check GitHub for app updates | On | দিনে একবার TT HostKit-এর নতুন সংস্করণ আছে কি না দেখে। |
| Install app updates automatically | Off | নতুন সংস্করণ নিজে থেকে ইনস্টল করে। Off হলে আগে আপনাকে জিজ্ঞেস করা হয়। রেকর্ডিং চলাকালীন এটি কখনো আপডেট করে না। |
| Include pre-releases | Off | শেষ হওয়ার আগের পরীক্ষামূলক সংস্করণও দেয়। স্থিতিশীলতার জন্য বন্ধ রাখুন। |
| Auto-update tools | On | ডাউনলোড টুলগুলো হালনাগাদ রাখে। TikTok প্রায়ই বদলায়, তাই এটি সবকিছু চালু রাখে। |
| Check every | 24 h | আপডেট কত ঘন ঘন দেখা হবে। |
| Update yt-dlp | On | ভিডিও ডাউনলোডার হালনাগাদ রাখে। |
| Update gallery-dl | On | ছবির ডাউনলোডার হালনাগাদ রাখে। |
| Update TikTokLive | Within 7.x only | লাইভ-চ্যাট টুল হালনাগাদ রাখে। 'Within 7.x' বড় পরিবর্তন এড়ায়, যা ফিচার ভেঙে দিতে পারে। |
