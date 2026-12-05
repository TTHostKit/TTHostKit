# 設定リファレンス

すべての設定は **Settings** ページにあり、変更するとすぐ保存されます。このページは `tthostkit/settings_schema.py` から生成されています。

**アカウントごと** の設定は、**Accounts → Overrides** で1つのアカウントだけ上書きできます。**再起動** は、アプリを再起動すると変更が反映されることを示します。

## General

| 設定 | 既定値 | 説明 |
|---|---|---|
| Language | auto | アプリの表示言語です。隣の English ボタンを押すと、いつでも英語に戻せます。 |
| Theme | Dark | ダークまたはライトの配色です。「Follow Windows」は Windows の設定に合わせます。 |
| Sidebar | Pinned open | Pinned はメニューを開いたままにします。Auto-hide はアイコンだけに縮め、ポインターを合わせると開きます。 |
| Sidebar side | Follow the language | メニューを左か右に置きます。「Follow the language」は、アラビア語とウルドゥー語では右、それ以外では左に置きます。 |
| Back and Forward bar | オン | 来た場所を表示し、右上に Back と Forward を置きます。Alt+Left、Alt+Right、マウスのサイドボタンも使えます。 |
| Start with Windows | オン | Windows にサインインすると TT HostKit が自動で開くので、ライブを見逃しません。 |
| Start minimised to tray | オン | Windows と一緒に起動したとき、ウィンドウを開かず、タスクトレイで静かに待機します。 |
| Close button hides to tray | オフ | オン：X でウィンドウをトレイアイコンに隠し、監視を続けます。オフ：X でアプリを完全に終了します。 |
| Ask before quitting | オフ | 終了前に「Are you sure?」と確認し、うっかり監視を止めないようにします。 |
| Log level | Info | Logs ページに残す詳細さです。問題を報告するとき以外は Info のままにします。 |
| Browse | オン | メニューに Browse を表示します。アプリ内で TikTok を見ないならオフにします。何も削除されません。 |
| Analytics | オン | メニューに Analytics を表示します。ライブを録画するだけならオフにします。何も削除されません。 |
| Search | オン | メニューに Search を表示します。チャットや人を検索しないならオフにします。何も削除されません。 |
| Activity | オン | メニューに Activity を表示します。イベントの一覧を読まないならオフにします。イベントは保存されたままです。 |
| Recordings | オン | メニューに Recordings を表示します。ライブを録画しないならオフにします。保存済みのファイルは残ります。 |
| Live co-pilot | オン | Analytics とライブビューアに Co-pilot ボタンを表示します。自分でライブをしないならオフにします。何も削除されません。 |

## Monitoring

| 設定 | 既定値 | 説明 |
|---|---|---|
| Profile check interval | 900 s | 各アカウントのプロフィールで、新しいフォロワー、名前、自己紹介、写真の変更を確認する間隔です。_(アカウントごと)_ |
| Posts check interval | 1200 s | 新しい動画と写真投稿を探す間隔です。_(アカウントごと)_ |
| Stories check interval | 1800 s | 新しいストーリーを探す間隔です。ストーリーは24時間で消えるので、30分ごとで十分です。_(アカウントごと)_ |
| Follower / following list interval | 86400 s | フォロワーとフォロー中のリストを読み直す間隔です。サイズが大きいので、1日1回が適切です。_(アカウントごと)_ |
| Live check interval | 60 s | 誰かがライブを始めたかを確認する間隔です。短いほど通知は早くなりますが、通信量が増えます。_(アカウントごと)_ |
| Check more often near usual live times | オン | アカウントがいつもライブを始める時間帯の前後では、確認の頻度が2倍になります（30秒より短くはなりません）。_(アカウントごと)_ |
| Jitter | 20 % | 確認の時刻に少しばらつきを加え、アプリの動きを機械的にしないようにします。 |
| Stagger between accounts | 8 s | アプリの起動時に、全員を一度に確認せず、最初の確認をずらします。 |
| Concurrent requests | 3 | 同時に実行できる確認の数です。小さいほど回線への負担が軽くなります。 |
| Request timeout | 30 s | TikTok の応答を待つ時間です。これを過ぎるとその確認を諦めます。 |
| Backoff base | 60 s | 確認に失敗したあと、再試行までこの時間待ちます。失敗するたびに待ち時間は2倍になります。 |
| Backoff ceiling | 600 s | 失敗が続くとき、再試行の間隔がこれより長くなることはありません。 |
| Alert after consecutive failures | 5 | アカウントの確認がこの回数続けて失敗したときに知らせます。 |
| Follower milestone step | 1000 | フォロワー数がキリの良い数字（例：1,000ごと）を超えたときに知らせます。0 でオフになります。_(アカウントごと)_ |
| Minimum gap between history points | 600 s | 変化がないとき、フォロワーのグラフに点を保存する間隔です。変化があれば必ず保存されます。 |

## Live

| 設定 | 既定値 | 説明 |
|---|---|---|
| Auto-connect to live chat | オン | 誰かがライブを始めると、ログインなしで静かにチャットに参加し、コメント、ギフト、ゲストを記録します。_(アカウントごと)_ |
| Auto-open live viewer | オフ | 誰かがライブを始めた瞬間に、ライブビューアのウィンドウを自動で開きます。_(アカウントごと)_ |
| Auto-record lives | オフ | すべてのライブを、お使いの PC の動画ファイルに自動で録画します。_(アカウントごと)_ |
| Viewer starts muted | オン | ライブビューアを音なしで開きます。スピーカーをクリックすると音が出ます。 |
| Viewer volume | 60 % | ライブビューアの開始時の音量です。 |
| Stream quality | Best available | 視聴と録画の画質です。下げると通信量とディスク容量を節約できます。 |
| Save chat logs | オン | 各ライブのチャット、ギフト、ゲストのコピーを保存し、あとで読めるようにします。_(アカウントごと)_ |
| Log viewer joins | オフ | ライブに入った人もすべて記録します。人を見つけるのに役立ちますが、ログがかなり大きくなります。 |
| Chat lines kept in viewer | 2000 | ビューアが画面に残すチャットの数です。古いものはスクロールで消えます。 |
| Reconnect attempts | 5 | ライブがまだ続いているのに接続が切れたとき、この回数だけ再接続を試みます。 |
| End-of-live grace | 90 s | 接続が切れたあと、ライブが本当に終わったと判断するまでこの時間待ちます。 |
| Chat keywords to alert on | auto | ライブのチャットで探す言葉や名前を、カンマで区切って入力します。誰かが言うと通知します。_(アカウントごと)_ |
| Keyword alert cooldown | 120 s | キーワードの通知のあと、同じライブで同じ言葉についてこの時間は通知しません。 |
| ffmpeg | auto | ライブを録画する無料のツールです。空のままにすると、アプリが自動で見つけます。 |
| Recordings to keep per account | 0 recordings | 各アカウントの新しい録画だけを残し、古いものはごみ箱に移します。0 ですべて残します。_(アカウントごと)_ |
| Make recordings smaller | Off: keep as recorded | ライブの終了後に録画をエンコードし直して、容量を減らします。しばらく PC のプロセッサを使います。_(アカウントごと)_ |
| Custom: quality number | 29 | Custom 用です。18 は録画のままにほぼ近く、40 はとても小さく画質が粗くなります。たいていのライブには 26 から 32 が合います。_(アカウントごと)_ |
| Custom: picture size | Keep the size | Custom 用です。映像そのものを小さくするので、最も容量を節約できます。_(アカウントごと)_ |
| Encode with | H.265: smallest | H.265 は最も小さいファイルになります。H.264 は大きくなりますが、古いスマートフォンや編集ソフトを含め、どこでも再生できます。 |
| Recording format | MP4 (remux after) | 録画のファイル形式です。MP4 はどこでも再生できます。TS は生のファイルで、PC がクラッシュしても最も安全です。 |
| Maximum recording length | 6.0 h | この時間で録画を止めます。消し忘れたライブでディスクがいっぱいになるのを防ぎます。_(アカウントごと)_ |
| Stop recording below free space | 5.0 GB | ディスクの空きがこの値に近づくと、録画を止めます。 |
| Warn when free space is below | 10.0 GB | 録画先のドライブの空きがこの値より少なくなると、録画を止める前に、録画の状況で警告します。 |

## Guests & audience

| 設定 | 既定値 | 説明 |
|---|---|---|
| Detect guests in watched rooms | オン | 複数ゲストのライブで、ホストと一緒に画面に出る人を表示します。_(アカウントごと)_ |
| Alert on every guest | オフ | ゲスト全員について通知します。オフ：自分が監視している人がゲストとして参加したときだけ通知します。 |
| Resolve guest names | オン | チャットや過去のライブで見かけた人と照合して、ゲストに名前を付けます。 |
| Audience spotting | オン | ライブのチャットで、気になる人を探し、現れたときに知らせます。 |
| Spot watched accounts in audiences | オン | Accounts の一覧にあるアカウントが、他の人のライブに現れたときも見つけます。 |
| Extra people to spot | auto | ライブで探したい他の @username を、カンマで区切って入力します。監視する必要はありません。 |
| Spot alert cooldown per person/room | 1800 s | 誰かを見つけたあと、同じライブでその人についてもう一度通知するまでこの時間待ちます。 |

## Followers & following

| 設定 | 既定値 | 説明 |
|---|---|---|
| Cache follower and following lists | オン | 各アカウントをフォローしている人と、そのアカウントがフォローしている人のコピーを保存し、検索や変更の確認ができるようにします。_(アカウントごと)_ |
| Cache followers | オン | フォローしている人のリストを含めます。_(アカウントごと)_ |
| Cache following | オン | フォローされている人のリストを含めます。_(アカウントごと)_ |
| Most people kept per list | 20000 | リスト1つにつき、この人数で読み込みを止めます。非常に大きなリストは時間がかかり、リクエストも多くなります。_(アカウントごと)_ |
| Pause between pages | 1.5 s | リストのページごとの短い待ち時間です。TikTok に速すぎるアクセスをしないようにします。 |

## Insights & clips

| 設定 | 既定値 | 説明 |
|---|---|---|
| Value of one diamond | 0.005 | ギフトのダイヤ1個がおよそいくらになるかで、収益の見積もりに使います。実際の支払いは異なります。_(アカウントごと)_ |
| Currency symbol | $ | 収益の見積もりの横に表示する通貨記号です。_(アカウントごと)_ |
| Clip lead-in | 15 s | クリップを作るとき、ハイライトの前に残す動画の長さです。 |
| Clip lead-out | 20 s | クリップを作るとき、ハイライトの後に残す動画の長さです。 |
| Clip export | Instant, lossless | Instant は速く、画質をそのまま保ちますが、1秒ほど早く始まることがあります。Frame-accurate は正確ですが、遅くなります。 |
| Chat subtitle display time | 4.0 s | 書き出したチャット字幕で、各メッセージを画面に出しておく時間です。 |
| Gone quiet after | 3 lives | 上位サポーターが、あなたのライブをこの回数続けて欠席すると「gone quiet」の印が付きます。 |
| Follower attribution window | 172800 s | 新しいフォロワーや離れたフォロワーは、この時間内で直前のライブか投稿によるものとみなします。 |
| Highlight reel length | 60 s | 自動で作るハイライトリールのおよその長さです。 |
| Captions on reel moments | オン | リールの各場面に「Gift burst」などの短いキャプションを表示します。 |
| Vertical reel (9:16) | オン | TikTok、Reels、Shorts 向けに縦長（9:16）のリールを作ります。オフにすると録画の形のままです。 |

## Goals & reports

| 設定 | 既定値 | 説明 |
|---|---|---|
| Monthly diamond goal | 0 | Analytics に、これに対するペースを表示します。0 は目標なしです。アカウントごとに別々の目標を設定できます。_(アカウントごと)_ |
| Monthly follower goal | 0 | 1か月で増やしたいフォロワーの数です。0 は目標なしです。アカウントごとに別々の目標を設定できます。_(アカウントごと)_ |
| Make a monthly report | オン | 毎月の初めに、ライブをしたすべてのホストについて、前の月の1ページのレポートを保存します。 |
| Tell me about unusual lives | オン | ライブのあとに、記録的なライブ、間が空いたあとに戻ってきた上位ギフター、普段をかなり下回ったライブを知らせます。 |
| Raise the live goal when it is reached | オフ | 目標に達するたびに、Co-pilot の目標が下のステップ分だけ上がります。_(アカウントごと)_ |
| Raise it by | 25 % | 次の目標をどれだけ高くするかです。_(アカウントごと)_ |
| Never raise it past | 0 | 0 は上限なしです。_(アカウントごと)_ |
| Show take-home money | オフ | 推定額の横に、プラットフォームの取り分と代理店の手数料を引いたあとの手取りを表示します。_(アカウントごと)_ |
| Platform's share | 0.0 % | ダイヤの価値のうち、プラットフォームが受け取る割合です。ダイヤの値がすでに受け取る額なら 0 にします。_(アカウントごと)_ |
| Agency's fee | 0.0 % | プラットフォームの取り分を引いた残りから差し引かれます。_(アカウントごと)_ |
| Show the forecast | オン | Analytics → Overview に、予定した時間で得られるダイヤの見積もりを表示します。 |
| Hours I plan to go live | 10.0 h | 予測の対象となる時間数です。_(アカウントごと)_ |
| Base it on my last | 12 lives | 見積もりに使う、直近のライブの数です。 |
| Ideal length: lives needed | 2 lives | ライブのある区間は、少なくともこの数のライブがその長さ続いたときに初めて評価されます。 |
| Ideal length: tailing off means | 40 % | ペースが最高の区間のこの割合を下回り続けると、勢いが落ちたとみなします。 |
| Hosts side by side: measures | auto | すべて表示するなら空のままにします。次から選びます：lives、hours、diamonds、value、rate、gifters、peak、viewers、comments、follows。 |
| Rival to compare with | auto | このアプリが監視している別のホストの @username です。空の場合は、視聴者の重なりが最も多い監視中のホストになります。_(アカウントごと)_ |
| Posts: a live counts as following if within | 24 h | 投稿から次のライブの開始までの時間です。 |
| Posts: compare with my last | 10 lives | 普段の値は、その前のこの数のライブの中間のペースです。 |
| Posts: a gap needs at least | 2 posts | 投稿とライブ開始の間隔が最適と判定されるには、少なくともこの数の投稿が必要です。 |
| Posts: your usual needs at least | 5 posts | 同じ経過時間の数値がある他の投稿が少なくともこの数あるときだけ、投稿が普段より上か下かを判定します。 |
| Posts: a best day or hour needs at least | 3 posts | 曜日や時間帯が投稿のベストタイムと呼ばれるには、少なくともこの数の投稿が必要です。 |
| Posts: taking off means | 3.0 times usual | 最近の投稿の再生数が、同じ経過時間でのアカウントの普段の数のこの倍数に達すると、伸びているとみなします。小さくすると、通知が増えます。_(アカウントごと)_ |
| Best times: diamonds per viewer hour | オン | Best times のヒートマップに、この指標を追加します。 |
| Message for a supporter gone quiet | Hi {name}, we have missed you in {host}'s lives. Hope to see you again soon! | 自分で送れるように、クリップボードにコピーされます。{name}、{username}、{host}、{days} が使えます。_(アカウントごと)_ |

## Live helpers

| 設定 | 既定値 | 説明 |
|---|---|---|
| Warn when the room is emptying | オン | 視聴者やチャットが急に減ると、Co-pilot が警告します。 |
| Warn at a fall of | 30 % | 視聴者やチャットがどれだけ減ったら落ち込みとみなすかです。 |
| Measured over | 120 s | 減少を測る期間です。 |
| Then stay quiet for | 300 s | 1回の落ち込みで何度も警告しないようにします。 |
| Watch | Viewers and chat | 視聴者数、チャットの量、またはその両方のどれを見るかです。 |
| Tell me when a top supporter arrives | オン | 下のセグメントの人があなたのライブに入ると、Co-pilot に表示します。 |
| Which supporters | Whale, Regular | Analytics → Gifters のセグメントです：Whale、Regular、New、Lapsed、One-time、Occasional。 |
| Sound | No sound | 上位サポーターが来たときに、この PC で鳴らす音です。 |
| Show the battle gap | オン | バトルバーの下に、差、それぞれの得点ペース、追いつくために必要な点数を表示します。 |
| Highlight the last | 30 s | バトルの最後の数秒を強調表示します。 |
| Scoring rate measured over | 30 s | バトルバーの下の得点ペースを、この時間で平均します。 |
| Hide repeated messages | オン | 何度も繰り返されるメッセージを、Co-pilot のリストから外します。 |
| Repeated at least | 3 times | 同じメッセージがこの回数現れると非表示にします。 |
| Within | 60 s | 繰り返しがこの時間内に起きた場合が対象です。 |
| My warn words | auto | あなた自身のリストです。Co-pilot は、その言葉を含むコメントに印を付けます。TikTok のルールについては何も示しません。 |
| Moderator view | オフ | 金額の数字を除いた Co-pilot です。ライブルームで手伝う人向けです。 |
| Panels to show | alerts, questions, returning, first, goal | 次のどれでも指定できます：alerts、questions、returning、first、goal。 |
| Digest after every live | オン | ライブが終わると、トップシーン、視聴者が最も減った場面、新しい上位ギフター、いくつかの提案を保存します。 |
| Top moments to list | 5 | ダイジェストに載せる、ライブのベストシーンの数です。 |
| Drop-offs to list | 3 | ダイジェストに載せる、視聴者の大きな減少の数です。 |
| A drop-off is a fall of | 20 % | 視聴者が1分から次の1分までにこの割合だけ減ることです。 |
| Top gifters to check for new faces | 5 | ダイジェストは、この人数の上位ギフターの中の新顔を挙げます。 |
| Overlays for OBS | オフ | この PC だけに、目標バー、ギフターのランキング、最近のギフト、投票結果、プレゼント企画の当選者の5つのブラウザソースページを配信します。_(再起動)_ |
| Port | 8765 | ページはこの PC の http://127.0.0.1:<port>/ にあります。_(再起動)_ |
| Leaderboard rows | 5 | ランキングのオーバーレイに表示するギフターの数です。 |
| Recent gifts shown | 6 | 最近のギフトのオーバーレイに表示する、最新ギフトの数です。 |
| Gift-tier triggers | オフ | ギフトがランクに達すると、他のツール向けに Triggers/events.jsonl とオーバーレイサーバーに1行書き込みます。 |
| Tiers (diamonds) | 100, 1000, 5000 | ギフトは、達した最も高いランクを発火します。 |
| Remind me before a planned live | 15 min | 週間プラン（co-pilot → Before you go live）の枠の、この時間前に通知します。0 は通知なしです。 |
| Speak alerts during a live | オフ | ライブ用に Co-pilot を開いている間、下で選んだイベントを PC が読み上げます。ライブ自体には何も送られません。 |
| Mute voice alerts for now | オフ | 選択を変えずに、音声と効果音を消します。Co-pilot のスピーカーボタンでも同じことができます。 |
| A gift arrives | Say it | 下の金額以上のギフトが届いたときの動作です。送り主とギフト名を読み上げるか、短い音を鳴らします。 |
| Only gifts worth at least | 100 diamonds | これより小さいギフトは無音にし、バラの連続で話が遮られないようにします。 |
| A top supporter arrives | Say it | 選んだセグメント（上の Supporter arrives）の人が入ってきたとき：「Maya is here」と言うか、短い音を鳴らします。 |
| A new follower | Nothing | ライブ中に誰かがフォローしたときの動作です。既定ではオフです。にぎやかなライブでは、読み上げが多くなりすぎます。 |
| A question in chat | Nothing | 疑問符で終わるコメントを読み上げます。既定ではオフです。 |
| Voice volume | 80 % | 音声の大きさです。効果音は、システムの音量に従います。 |
| Voice speed | 0 | 0 は音声の標準の速さです。小さいほど遅く、大きいほど速くなります。 |
| Voice | auto | インストール済みの音声の名前です。空の場合はシステムの既定の音声になります。Co-pilot の Voice alerts にある一覧から選べます。 |
| Pause between lines | 1.5 s | 各行を読み上げたあとの無音の時間です。通知が重ならないようにします。 |
| Lines that may wait | 5 | これより多くの行が待っているときは、最も古いものを捨てます。ギフトの嵐でも、何分も話し続けないようにします。 |

## Live co-pilot

| 設定 | 既定値 | 説明 |
|---|---|---|
| Goal | Diamonds | ライブ中に Co-pilot ウィンドウの進捗バーが数えるものです。 |
| Goal target | 1000 | 1回のライブで達成したい数です。0 にすると目標バーを隠します。 |
| Question stays open for | 180 s | 答えのない質問が、消えるまで Co-pilot に残る時間です。 |
| Window opacity | 92 % | Co-pilot ウィンドウの透け具合です。他のアプリの上に置いたままにできます。 |
| Text size | 13 px | Co-pilot ウィンドウの文字の大きさです。 |
| Open when my account goes live | オフ | 下のアカウントがライブを始めると、Co-pilot を自動で開きます。 |
| My account | auto | あなた自身の @username です。Co-pilot はこのアカウントをホストとして扱います。 |

## Weekly digest

| 設定 | 既定値 | 説明 |
|---|---|---|
| Make a weekly digest | オン | 週に1回、成長、ベストライブ、上位サポーター、ベストタイムをまとめた1ページを作ります。 |
| Day | Monday | 週間ダイジェストを作る曜日です。 |
| Time | 09:00 | 週間ダイジェストを作る時刻です。 |
| Send headline to phone | オン | スマートフォンへの通知がオンなら、主な数字もスマートフォンに送ります。 |
| Open the digest when it is ready | オフ | ダイジェストができたら、すぐにブラウザでそのページを開きます。 |

## Posts

| 設定 | 既定値 | 説明 |
|---|---|---|
| Track posts | オン | 新しい動画と写真投稿を見張ります。_(アカウントごと)_ |
| Auto-download new posts | オン | 新しい投稿が現れるとすぐ、お使いの PC に保存します。_(アカウントごと)_ |
| Download existing posts at first check | オフ | アカウントを追加した時点ですでにあった投稿も保存します。_(アカウントごと)_ |
| Track stories | オン | 新しいストーリーを見張ります。_(アカウントごと)_ |
| Auto-download stories | オン | 24時間で消える前に、ストーリーをお使いの PC に保存します。_(アカウントごと)_ |
| Posts examined per check | 30 | 確認のたびに調べる、最新の投稿の数です。たくさん投稿する人でなければ、30 で十分です。 |
| yt-dlp format | bv*+ba/b | 上級者向け：ダウンローダーが選ぶ画質です。変える必要があると分かっていなければ、そのままにします。 |
| gallery-dl fallback for photo posts | オン | 最初のツールで取れない写真スライドショーに、2つ目のダウンロードツールを使います。 |
| Download timeout | 600 s | 1つのダウンロードがこれより長くかかったら、諦めます。 |
| Download sub-folder | {handle} | ダウンロードをフォルダーに振り分ける方法です。例：アカウントごとに1つのフォルダー。 |
| Latest posts shown for an account | 12 posts | アカウントの Overview に最初に表示する投稿の数です。「もっと見る」で同じ数だけ追加されます。アカウントごとに別々の値を設定できます。_(アカウントごと)_ |
| Track post performance | オン | 最近の各投稿の再生数といいねを時間とともに記録し、どれだけ速く伸びたかが分かるようにします。_(アカウントごと)_ |
| Sample views and likes every | 3600 s | 再生数といいねを記録する間隔です。通常の投稿の確認の中で読み取られます。_(アカウントごと)_ |
| Track each post for | 14 days | これより古い投稿は、もう記録しません。 |

## Notifications

| 設定 | 既定値 | 説明 |
|---|---|---|
| Alerts on | オン | オフ：ポップアップもスマートフォンへの通知も出ません。アカウントごとにオフにすることもでき、その場合も活動は記録されます。_(アカウントごと)_ |
| Windows toasts | オン | この PC にポップアップ通知を表示します。 |
| Toast sound | オン | ポップアップごとに音を鳴らします。 |
| Which sound | Windows default | 通知で鳴らす音です。アカウントごとに別の音を設定でき、見なくても誰か分かります。_(アカウントごと)_ |
| My own sound file | auto | 「My own sound file」を選んだときに鳴らす .wav ファイルです。アカウントごとに別のファイルを設定できます。_(アカウントごと)_ |
| ntfy push to phone | オフ | 無料の ntfy アプリで、スマートフォンに通知を送ります。上の QR コードを読み取って設定します。 |
| ntfy server | https://ntfy.sh | 使用する ntfy のサービスです。自分でサーバーを運用していなければ、ntfy.sh のままにします。 |
| ntfy topic | auto | スマートフォン通知用の、あなただけのチャンネル名です。知っている人は誰でも通知を読めるので、秘密にしてください。 |
| ntfy access token | auto | パスワードで保護した自分の ntfy サーバーを運用している場合にだけ必要です。 |
| Attach cover/avatar images | オン | スマートフォンの通知に、プロフィール写真や動画のカバーを付けます。 |
| Discord alerts for a team | オフ | Events でチェックした通知を Discord のチャンネルに送ります。そのチャンネルの全員が読めます。 |
| Discord webhook link | auto | チャンネルの設定（Integrations、Webhooks）にある webhook のリンクを貼り付けます。これがあれば誰でもそこに投稿できるので、非公開にしてください。 |
| Telegram alerts for a team | オフ | Events でチェックした通知を、あなた自身のボットを通じて Telegram のチャットに送ります。そのチャットの全員が読めます。 |
| Telegram bot token | auto | BotFather がボットに発行したトークンです。これがあれば誰でもボットとして送信できるので、非公開にしてください。 |
| Telegram chat ID | auto | ボットが投稿するチャットやグループの番号（グループは - で始まります）、または公開の @channelname です。 |
| Do not disturb | オフ | すべての通知を止めます。すべて Activity には記録されます。 |
| Quiet hours | オフ | たとえば夜間に、静かな時間帯を設けます。 |
| Quiet from | 23:00 | 静かな時間帯が始まる時刻です。 |
| Quiet until | 07:30 | 静かな時間帯が終わる時刻です。 |
| During quiet hours | Deliver silently | 静かな時間帯の動作です：通知を無音で届ける、保留する、またはライブだけ通します。 |
| Toast 'Mute' button duration | 60 min | ポップアップの Mute ボタンで、通知を止めておく時間です。 |

### イベントごとの通知

| イベント | Windows toast | スマートフォン (ntfy) | ntfy の優先度 |
|---|---|---|---|
| アカウントがライブを開始 | オン | オン | 4 |
| ライブが終了 | オフ | オフ | 2 |
| 新しい投稿 | オン | オン | 3 |
| 投稿が伸びている | オン | オン | 3 |
| 新しいストーリー | オン | オン | 3 |
| 監視中のホストにゲストが参加 | オン | オフ | 3 |
| 監視中のアカウントが他の場所でゲストに | オン | オン | 4 |
| 監視中の人がライブの視聴者の中で見つかった | オン | オン | 3 |
| ライブのチャットでキーワードが言われた | オン | オフ | 3 |
| ニックネームが変更された | オン | オン | 3 |
| 自己紹介が変更された | オン | オフ | 2 |
| アバターが変更された | オン | オフ | 2 |
| フォロワーのマイルストーン | オン | オフ | 2 |
| 録画が完了 | オン | オフ | 2 |
| 投稿をダウンロードした | オフ | オフ | 1 |
| エラーの繰り返し／アカウントに接続できない | オン | オフ | 3 |
| TT HostKit の更新があります | オン | オフ | 2 |
| 週間ダイジェストの準備完了 | オン | オン | 3 |
| 記録的なライブ（ダイヤまたは視聴者が過去最多） | オン | オン | 3 |
| 上位ギフターが間を空けて戻ってきた | オン | オフ | 3 |
| 普段をかなり下回ったライブ | オフ | オフ | 2 |
| 月間レポートの準備完了 | オン | オフ | 2 |
| ライブ後のダイジェストの準備完了 | オン | オフ | 2 |
| ライブが録画されなかった、または一部のみ | オン | オン | 4 |
| 予定したライブがまもなく始まる | オン | オン | 4 |

## Phone app

| 設定 | 既定値 | 説明 |
|---|---|---|
| Phone app | オフ | コードを読み取ってペアリングしたスマートフォンに、スマートフォンサイズの TT HostKit を配信します。自宅の Wi-Fi の中だけで使え、既定ではオフです。 |
| Let the phone make changes | オン | オン：ペアリングしたスマートフォンから、一時停止、確認、録画、アカウントの追加ができます。オフ：見るだけです。削除は一切できません。 |
| Port | 8787 | スマートフォンアプリを配信するポートです。Windows がプライベートネットワークでの許可を一度尋ねることがあります。許可してください。 |
| Pairing key | auto | ペアリングコードに含まれる秘密の値です。これを持つ Wi-Fi 内の誰でもスマートフォンアプリを開けるので、非公開にしてください。 |
| Show notes about viewers in the phone app | オフ | オン：視聴者についてのメモを、ペアリングしたすべての人のスマートフォンアプリに表示します。オフ：この PC だけに残ります。 |
| View-only people may write notes | オフ | オン：閲覧のみの人も、視聴者のメモと引き継ぎメモを書けます。それ以外は変更できません。 |

## Capture

| 設定 | 既定値 | 説明 |
|---|---|---|
| Screenshot shortcut | Ctrl+Shift+S | アプリのどのウィンドウでも使えます。空にするとショートカットなしです。 |
| Copy each screenshot to the clipboard | オン | チャットや編集ソフトに、すぐ貼り付けられます。 |
| Screenshots folder | auto | 空の場合は <data>/Screenshots です。その中にアカウントごとに1つのフォルダーが作られます。 |
| Record shortcut | Ctrl+Shift+R | 手前にあるウィンドウの録画を開始・停止します。空にするとショートカットなしです。 |
| Record sound | オン | PC が再生している音（聞こえているままのライブやリプレイ）を録画に入れます。 |
| Recording shape | As the window | 形を固定すると、ウィンドウがその枠の中に収まります。 |
| Save the last | 30 s | 「Save the last seconds」ショートカットで、実行中の録画から切り出すライブの長さです。 |
| Save the last seconds shortcut | Ctrl+Shift+L | 空にするとショートカットなしです。 |
| Card size | 9:16 vertical, 1080x1920 (TikTok, Reels, Shorts) | シェアカードとアニメーションカードの形です。 |
| Show the TikTok safe-zone guide | オフ | プレゼンテーションモードとカードのプレビューで、TikTok 自身のボタンやキャプションが置かれる場所を示します。保存されるファイルには入りません。 |
| Presentation mode shortcut | Ctrl+Shift+P | 空にするとショートカットなしです。Esc でいつでもプレゼンテーションモードを終了できます。 |
| Text size in presentation mode | 125 % | 文字が大きいほど、スマートフォンで読みやすくなります。100 % は通常の大きさです。 |
| Stamp captures with the brand | オン | そのホストのスクリーンショット、パネルの画像、録画の下に、ホストの写真、ハンドル、あなたのクレジットを入れた細い帯を追加します。_(アカウントごと)_ |
| Brand colour | #7C6CFF | #RRGGBB 形式の色です。カードとスタンプに使います。_(アカウントごと)_ |
| Second brand colour | #22D3EE | #RRGGBB 形式の色です。_(アカウントごと)_ |
| Editor's credit | auto | 例：Edit by @yourname。カードとスタンプに小さく表示します。_(アカウントごと)_ |
| Hashtags for captions | #tiktoklive #live | 下書きするすべてのキャプションに追加します。_(アカウントごと)_ |

## TikTok account

| 設定 | 既定値 | 説明 |
|---|---|---|
| Use my sign-in for checks | オフ | 確認とダウンロードで、あなたのアカウントが見られるものを見られるようにします。オフが最も安全です。ツールが使うアカウントを TikTok が制限することがあります。 |

## Network

| 設定 | 既定値 | 説明 |
|---|---|---|
| Proxy | auto | VPN が PC 全体を覆っているなら、空のままにします。プロキシアプリを使う場合だけ入力します。_(再起動)_ |
| Browser impersonation | Chrome | TikTok と通信するとき、アプリがどのブラウザのふりをするかです。Chrome が最もよく動作します。 |
| Pause checks while offline | オン | TikTok に接続できないとき（たとえば VPN がオフのとき）、エラーをためずに確認を一時停止します。 |
| Offline retry | 20 s | オフラインの間、TikTok にまた接続できるかを試す間隔です。 |

## Storage

| 設定 | 既定値 | 説明 |
|---|---|---|
| Data folder | auto | アプリのデータのメインフォルダーです。空のままにすると、Windows の標準の場所になります。_(再起動)_ |
| Downloads folder | auto | 保存した投稿とストーリーの保存先です。空のままにすると、データフォルダーの中に残ります。_(再起動)_ |
| Recordings folder | auto | 録画したライブの保存先です。たくさん録画するなら、大きなドライブを選びます。_(再起動)_ |
| Chat logs folder | auto | 保存したライブのチャットの保存先です。_(再起動)_ |
| Keep logs for | 14 days | 古いログファイルは、この日数のあとに削除されます。 |
| Keep cache for | 30 days | 一時ファイル（画像やプレビュー）は、この日数のあとに消去されます。 |
| Keep activity for | 365 days | Activity のエントリは、この日数より古いと削除されます。 |
| Clean up automatically | オフ | 下のルールを、1日に数回、自動で適用します。オフ：手動で整理するまで、下のものは何も削除されません。 |
| Keep recordings for | 0 days | これより古い録画はごみ箱に移されます。0 ならずっと残します。 |
| Most space for recordings | 0 GB | 録画がこれより多くの容量を使うと、古いものから順に削除されます。0 は上限なしです。 |
| Keep saved posts for | 0 days | これより古い保存済みの投稿とストーリーはごみ箱に移されます。0 ならずっと残します。 |
| Keep chat and gifts of lives for | 0 days | これより古いライブはチャットとギフトが削除され、Replay、Search、Insights から消えます。0 ならずっと残します。 |
| Keep clips for | 0 days | これより古いクリップとハイライトリールはごみ箱に移されます。0 ならずっと残します。 |
| Keep exports for | 0 days | これより古い書き出しファイルはごみ箱に移されます。0 ならずっと残します。 |
| Keep screenshots and app recordings for | 0 days | これより古いスクリーンショット、アプリの録画、カードはごみ箱に移されます。0 ならずっと残します。 |
| Keep follower history for | 0 days | これより古いフォロワーグラフの点は削除されます。0 なら履歴をすべて残します。 |
| Keep post view samples for | 0 days | これより古い投稿の再生数の記録は削除されます。0 ならすべて残します。 |
| Keep "no longer listed" followers for | 0 days | フォロワーのリストから消えた人は、この日数のあとに忘れられます。0 ならずっと残します。 |
| Keep remembered viewers for | 0 days | この期間ライブで見かけなかった視聴者は忘れられます。0 ならずっと残します。 |

## Updates

| 設定 | 既定値 | 説明 |
|---|---|---|
| Check GitHub for app updates | オン | 1日に1回、TT HostKit の新しいバージョンがないか確認します。 |
| Install app updates automatically | オフ | 新しいバージョンを自動でインストールします。オフ：先に確認が出ます。録画中には更新しません。 |
| Include pre-releases | オフ | 完成前のテスト版も案内します。安定性を重視するならオフのままにします。 |
| Auto-update tools | オン | ダウンロード用のツールを最新に保ちます。TikTok は頻繁に変わるので、これで動作を保てます。 |
| Check every | 24 h | 更新を確認する間隔です。 |
| Update yt-dlp | オン | 動画ダウンローダーを最新に保ちます。 |
| Update gallery-dl | オン | 写真ダウンローダーを最新に保ちます。 |
| Update TikTokLive | Within 7.x only | ライブチャット用ツールを最新に保ちます。「Within 7.x」は、機能を壊しかねない大きな変更を避けます。 |
