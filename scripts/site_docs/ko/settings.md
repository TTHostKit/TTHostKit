# 설정 참조

모든 설정은 **Settings** 페이지에 있으며 바꾸는 즉시 저장됩니다. 이 페이지는 `tthostkit/settings_schema.py`에서 생성됩니다.

**Per-account** 설정은 **Accounts → Overrides**에서 계정별로 덮어쓸 수 있습니다. **Restart**는 앱을 다시 시작한 뒤에 적용된다는 뜻입니다.

## General

| 설정 | 기본값 | 설명 |
|---|---|---|
| Language | auto | 앱의 언어입니다. 옆에 있는 English 버튼을 누르면 언제든 영어로 돌아갑니다. |
| Theme | Dark | 어두운 색 또는 밝은 색입니다. 'Follow Windows'는 Windows 설정을 따릅니다. |
| Sidebar | Pinned open | Pinned는 메뉴를 계속 열어 둡니다. Auto-hide는 아이콘만 보이게 줄였다가 마우스를 올리면 엽니다. |
| Sidebar side | Follow the language | 메뉴를 왼쪽 또는 오른쪽에 둡니다. 'Follow the language'는 아랍어와 우르두어에서는 오른쪽, 그 외에는 왼쪽에 둡니다. |
| Back and Forward bar | On | 어디서 왔는지를 오른쪽 위의 뒤로, 앞으로 버튼과 함께 보여 줍니다. Alt+Left, Alt+Right와 마우스 옆 버튼도 작동합니다. |
| Start with Windows | On | Windows에 로그인하면 TT HostKit을 자동으로 열어, 라이브를 놓치지 않게 합니다. |
| Start minimised to tray | On | Windows와 함께 시작할 때 창을 열지 않고 트레이에서 조용히 기다립니다. |
| Close button hides to tray | Off | On: X를 누르면 창이 트레이 아이콘으로 숨고 계속 지켜봅니다. Off: X를 누르면 앱이 완전히 종료됩니다. |
| Ask before quitting | Off | 종료하기 전에 '정말 종료할까요?'라고 물어, 실수로 감시가 멈추지 않게 합니다. |
| Log level | Info | Logs 페이지에 얼마나 자세히 기록할지 정합니다. 문제를 신고할 때가 아니면 Info로 두세요. |
| Browse | On | 메뉴에 Browse를 표시합니다. 앱 안에서 TikTok을 보지 않는다면 끄세요. 아무것도 삭제되지 않습니다. |
| Analytics | On | 메뉴에 Analytics를 표시합니다. 라이브 녹화만 한다면 끄세요. 아무것도 삭제되지 않습니다. |
| Search | On | 메뉴에 Search를 표시합니다. 채팅과 사람을 검색하지 않는다면 끄세요. 아무것도 삭제되지 않습니다. |
| Activity | On | 메뉴에 Activity를 표시합니다. 이벤트 목록을 읽지 않는다면 끄세요. 이벤트는 계속 보관됩니다. |
| Recordings | On | 메뉴에 Recordings를 표시합니다. 라이브를 녹화하지 않는다면 끄세요. 이미 저장된 파일은 그대로 남습니다. |
| Live co-pilot | On | Analytics와 라이브 뷰어에 Co-pilot 버튼을 표시합니다. 직접 라이브를 하지 않는다면 끄세요. 아무것도 삭제되지 않습니다. |

## Monitoring

| 설정 | 기본값 | 설명 |
|---|---|---|
| Profile check interval | 900 s | 새 팔로워, 이름, 소개, 사진 변경을 확인하려고 각 사람의 프로필을 얼마나 자주 살펴볼지 정합니다. _(per-account)_ |
| Posts check interval | 1200 s | 새 동영상과 사진 게시물을 얼마나 자주 찾을지 정합니다. _(per-account)_ |
| Stories check interval | 1800 s | 새 스토리를 얼마나 자주 찾을지 정합니다. 스토리는 24시간 뒤에 사라지므로 30분마다면 충분합니다. _(per-account)_ |
| Follower / following list interval | 86400 s | 팔로워와 팔로잉 목록을 얼마나 자주 다시 읽을지 정합니다. 목록이 커서 하루에 한 번이 적당합니다. _(per-account)_ |
| Live check interval | 60 s | 누가 라이브를 시작했는지 얼마나 자주 확인할지 정합니다. 짧을수록 알림은 빠르지만 통신량이 늘어납니다. _(per-account)_ |
| Check more often near usual live times | On | 계정이 보통 라이브를 시작하는 시간대 즈음에는 확인을 두 배 더 자주 합니다(30초보다 짧아지지는 않습니다). _(per-account)_ |
| Jitter | 20 % | 각 확인 시각에 약간의 무작위성을 더해 앱이 로봇처럼 보이지 않게 합니다. |
| Stagger between accounts | 8 s | 앱을 시작할 때 모두를 한꺼번에 확인하지 않고 첫 확인을 나누어 진행합니다. |
| Concurrent requests | 3 | 동시에 실행할 수 있는 확인의 수입니다. 낮을수록 내 연결에 부담이 적습니다. |
| Request timeout | 30 s | TikTok의 응답을 기다리다 그 확인을 포기하기까지의 시간입니다. |
| Backoff base | 60 s | 확인에 실패하면 다시 시도하기 전에 이만큼 기다립니다. 실패할 때마다 대기 시간이 두 배가 됩니다. |
| Backoff ceiling | 600 s | 계속 실패할 때 앱이 재시도 사이에 기다리는 가장 긴 시간입니다. |
| Alert after consecutive failures | 5 | 한 계정이 이 횟수만큼 연달아 확인에 실패하면 알려 줍니다. |
| Follower milestone step | 1000 | 팔로워가 1,000마다처럼 딱 떨어지는 숫자를 넘으면 알려 줍니다. 0으로 두면 꺼집니다. _(per-account)_ |
| Minimum gap between history points | 600 s | 변화가 없을 때 팔로워 차트에 점을 저장하는 간격입니다. 변화가 있으면 항상 저장됩니다. |

## Live

| 설정 | 기본값 | 설명 |
|---|---|---|
| Auto-connect to live chat | On | 누군가 라이브를 시작하면 로그인 없이 조용히 채팅에 들어가 댓글, 선물, 게스트를 기록합니다. _(per-account)_ |
| Auto-open live viewer | Off | 누군가 라이브를 시작하는 순간 라이브 뷰어 창을 자동으로 엽니다. _(per-account)_ |
| Auto-record lives | Off | 모든 라이브를 내 PC의 동영상 파일로 자동 녹화합니다. _(per-account)_ |
| Viewer starts muted | On | 라이브 뷰어가 소리를 끈 채로 열립니다. 스피커를 클릭하면 소리가 켜집니다. |
| Viewer volume | 60 % | 라이브 뷰어의 시작 음량입니다. |
| Stream quality | Best available | 시청과 녹화의 화질입니다. 낮추면 인터넷과 디스크 공간을 덜 씁니다. |
| Save chat logs | On | 나중에 읽을 수 있도록 각 라이브의 채팅, 선물, 게스트 사본을 보관합니다. _(per-account)_ |
| Log viewer joins | Off | 라이브에 들어오는 모든 사람도 기록합니다. 사람을 찾아내는 데 유용하지만 로그가 훨씬 커집니다. |
| Chat lines kept in viewer | 2000 | 뷰어가 화면에 유지하는 채팅 메시지의 수입니다. 오래된 것은 위로 밀려 사라집니다. |
| Reconnect attempts | 5 | 상대가 아직 라이브 중인데 연결이 끊기면 이 횟수만큼 다시 연결을 시도합니다. |
| End-of-live grace | 90 s | 연결이 끊긴 뒤 라이브가 정말 끝났다고 판단하기 전에 이만큼 기다립니다. |
| Chat keywords to alert on | auto | 라이브 채팅에서 귀 기울일 단어나 이름을 쉼표로 구분해 적습니다. 그 말이 나오면 알려 줍니다. _(per-account)_ |
| Keyword alert cooldown | 120 s | 키워드 알림 뒤 같은 라이브에서 같은 단어에 대해 이 시간 동안은 조용히 있습니다. |
| ffmpeg | auto | 라이브를 녹화하는 무료 도구입니다. 비워 두면 앱이 알아서 찾습니다. |
| Recordings to keep per account | 0 recordings | 각 계정의 최신 녹화만 보관하고 오래된 것은 휴지통으로 보냅니다. 0이면 모두 보관합니다. _(per-account)_ |
| Make recordings smaller | Off: keep as recorded | 라이브가 끝난 뒤 녹화를 다시 인코딩해 공간을 덜 차지하게 합니다. 한동안 PC의 프로세서를 사용합니다. _(per-account)_ |
| Custom: quality number | 29 | Custom용입니다. 18은 녹화 그대로에 가깝고 40은 아주 작고 흐릿합니다. 대부분의 라이브에는 26에서 32가 알맞습니다. _(per-account)_ |
| Custom: picture size | Keep the size | Custom용입니다. 화면 크기 자체를 줄여서 공간을 가장 많이 절약합니다. _(per-account)_ |
| Encode with | H.265: smallest | H.265는 가장 작은 파일을 만듭니다. H.264는 더 크지만 오래된 휴대폰과 편집기를 포함해 어디서나 재생됩니다. |
| Recording format | MP4 (remux after) | 녹화 파일 형식입니다. MP4는 어디서나 재생됩니다. TS는 원본 파일이며 PC가 멈췄을 때 가장 안전합니다. |
| Maximum recording length | 6.0 h | 잊어버린 라이브가 디스크를 채우지 않도록 이 시간이 지나면 녹화를 멈춥니다. _(per-account)_ |
| Stop recording below free space | 5.0 GB | 디스크가 이 정도로 꽉 차면 녹화를 멈춥니다. |
| Warn when free space is below | 10.0 GB | 녹화 드라이브의 남은 공간이 이보다 적으면, 녹화가 멈춰야 하기 전에 녹화 상태에서 경고합니다. |

## Guests & audience

| 설정 | 기본값 | 설명 |
|---|---|---|
| Detect guests in watched rooms | On | 여러 게스트가 나오는 라이브에서 호스트와 함께 화면에 나오는 사람을 보여 줍니다. _(per-account)_ |
| Alert on every guest | Off | 모든 게스트에 대해 알립니다. Off: 내가 지켜보는 사람이 게스트로 들어올 때만 알립니다. |
| Resolve guest names | On | 채팅이나 이전 라이브에서 본 사람과 맞춰 보며 게스트의 이름을 채웁니다. |
| Audience spotting | On | 라이브 채팅에서 내가 신경 쓰는 사람을 지켜보다가 나타나면 알려 줍니다. |
| Spot watched accounts in audiences | On | Accounts 목록에 있는 계정이 다른 사람의 라이브에 나타날 때도 찾아냅니다. |
| Extra people to spot | auto | 라이브에서 찾아볼 다른 @username을 쉼표로 구분해 적습니다. 그 사람들을 따로 지켜볼 필요는 없습니다. |
| Spot alert cooldown per person/room | 1800 s | 누군가를 발견한 뒤, 같은 라이브에서 그 사람에 대해 다시 알리기까지 이만큼 기다립니다. |

## Followers & following

| 설정 | 기본값 | 설명 |
|---|---|---|
| Cache follower and following lists | On | 각 계정의 팔로워와 팔로잉 사본을 보관해 검색하고 변화를 볼 수 있게 합니다. _(per-account)_ |
| Cache followers | On | 그 계정을 팔로우하는 사람의 목록을 포함합니다. _(per-account)_ |
| Cache following | On | 그 계정이 팔로우하는 사람의 목록을 포함합니다. _(per-account)_ |
| Most people kept per list | 20000 | 목록 하나에서 이 인원까지 읽고 멈춥니다. 아주 큰 목록은 시간이 오래 걸리고 요청도 많이 필요합니다. _(per-account)_ |
| Pause between pages | 1.5 s | TikTok에 너무 빠르게 요청하지 않도록 목록의 각 페이지 사이에 두는 짧은 휴식입니다. |

## Insights & clips

| 설정 | 기본값 | 설명 |
|---|---|---|
| Value of one diamond | 0.005 | 선물 다이아몬드 하나가 대략 얼마를 버는지 나타내며 수익 추정에 쓰입니다. 실제 지급액은 다를 수 있습니다. _(per-account)_ |
| Currency symbol | $ | 수익 추정 옆에 표시되는 통화 기호입니다. _(per-account)_ |
| Clip lead-in | 15 s | 클립을 만들 때 하이라이트 앞에 남길 영상의 길이입니다. |
| Clip lead-out | 20 s | 클립을 만들 때 하이라이트 뒤에 남길 영상의 길이입니다. |
| Clip export | Instant, lossless | Instant는 빠르고 화질을 그대로 유지하지만 1초쯤 일찍 시작할 수 있습니다. Frame-accurate는 정확하지만 더 느립니다. |
| Chat subtitle display time | 4.0 s | 내보낸 채팅 자막에서 각 채팅 메시지가 화면에 머무는 시간입니다. |
| Gone quiet after | 3 lives | 상위 후원자가 내 라이브를 이 횟수만큼 연달아 오지 않으면 'gone quiet'으로 표시합니다. |
| Follower attribution window | 172800 s | 새 팔로워나 잃은 팔로워는 그 직전 이 시간 안의 마지막 라이브나 게시물 덕분으로 봅니다. |
| Highlight reel length | 60 s | 자동 하이라이트 릴의 대략적인 길이입니다. |
| Captions on reel moments | On | 릴의 각 장면에 'Gift burst' 같은 짧은 자막을 표시합니다. |
| Vertical reel (9:16) | On | TikTok, Reels, Shorts에 맞게 릴을 세로(9:16)로 만듭니다. Off면 녹화의 비율을 그대로 둡니다. |

## Goals & reports

| 설정 | 기본값 | 설명 |
|---|---|---|
| Monthly diamond goal | 0 | Analytics에서 이 목표 대비 내 진행 속도를 보여 줍니다. 0 = 목표 없음. 계정마다 따로 정할 수 있습니다. _(per-account)_ |
| Monthly follower goal | 0 | 한 달에 늘리고 싶은 새 팔로워 수입니다. 0 = 목표 없음. 계정마다 따로 정할 수 있습니다. _(per-account)_ |
| Make a monthly report | On | 매달 초에, 라이브를 한 모든 호스트에 대해 지난달의 한 페이지짜리 보고서를 저장합니다. |
| Tell me about unusual lives | On | 라이브가 끝난 뒤, 기록 경신, 한동안 없던 상위 선물러의 복귀, 평소보다 훨씬 낮은 라이브를 알려 줍니다. |
| Raise the live goal when it is reached | Off | 목표를 달성할 때마다 Co-pilot의 목표가 아래의 단계만큼 올라갑니다. _(per-account)_ |
| Raise it by | 25 % | 다음 목표를 얼마나 더 높일지 정합니다. _(per-account)_ |
| Never raise it past | 0 | 0 = 제한 없음. _(per-account)_ |
| Show take-home money | Off | 예상 가치 옆에, 플랫폼의 몫과 소속사의 수수료를 뺀 뒤 내게 남는 금액을 추가로 보여 줍니다. _(per-account)_ |
| Platform's share | 0.0 % | 다이아몬드 가치 중 플랫폼이 가져가는 부분입니다. 내 다이아몬드 가치가 이미 실제로 받는 금액이라면 0입니다. _(per-account)_ |
| Agency's fee | 0.0 % | 플랫폼의 몫을 뺀 나머지에서 가져가는 비율입니다. _(per-account)_ |
| Show the forecast | On | 계획한 시간에 대한 다이아몬드 추정치를 Analytics → Overview에 표시합니다. |
| Hours I plan to go live | 10.0 h | 예측은 이 시간만큼을 기준으로 합니다. _(per-account)_ |
| Base it on my last | 12 lives | 추정에 사용할 최근 라이브의 수입니다. |
| Ideal length: lives needed | 2 lives | 라이브의 한 구간은 이 횟수 이상의 라이브가 그만큼 이어졌을 때 한 번 평가됩니다. |
| Ideal length: tailing off means | 40 % | 속도가 내 최고 구간의 이 비율 아래로 계속 머물면 시들해진 것입니다. |
| Hosts side by side: measures | auto | 비워 두면 전부입니다. lives, hours, diamonds, value, rate, gifters, peak, viewers, comments, follows 중에서 고르세요. |
| Rival to compare with | auto | 이 앱이 지켜보는 다른 호스트의 @username입니다. 비우면 시청자를 가장 많이 공유하는 호스트입니다. _(per-account)_ |
| Posts: a live counts as following if within | 24 h | 게시물과 다음 라이브 시작 사이의 시간입니다. |
| Posts: compare with my last | 10 lives | 평소 수준은 그 이전 이 횟수의 라이브의 중간 값입니다. |
| Posts: a gap needs at least | 2 posts | 게시와 라이브 사이의 간격은 게시물이 이 수 이상일 때만 최고로 꼽습니다. |
| Posts: your usual needs at least | 5 posts | 같은 경과 시간에 측정값이 있는 다른 게시물이 이 수 이상일 때만 게시물을 평소보다 높음 또는 낮음으로 판단합니다. |
| Posts: a best day or hour needs at least | 3 posts | 요일이나 시간대는 게시물이 이 수 이상일 때만 게시하기 가장 좋은 때로 꼽습니다. |
| Posts: taking off means | 3.0 times usual | 최근 게시물의 조회수가 같은 경과 시간의 계정 평소 수준의 이 배수에 이르면 뜨는 중입니다. 낮출수록 알림이 더 자주 옵니다. _(per-account)_ |
| Best times: diamonds per viewer hour | On | 이 지표를 Best times 히트맵에 추가합니다. |
| Message for a supporter gone quiet | Hi {name}, we have missed you in {host}'s lives. Hope to see you again soon! | 직접 보낼 수 있도록 클립보드에 복사됩니다. {name}, {username}, {host}, {days}를 쓸 수 있습니다. _(per-account)_ |

## Live helpers

| 설정 | 기본값 | 설명 |
|---|---|---|
| Warn when the room is emptying | On | 시청자나 채팅이 빠르게 줄면 Co-pilot이 경고합니다. |
| Warn at a fall of | 30 % | 시청자나 채팅이 얼마나 줄어야 하락으로 칠지 정합니다. |
| Measured over | 120 s | 하락을 측정하는 시간 구간입니다. |
| Then stay quiet for | 300 s | 한 번의 침체로 경고가 반복되지 않게 합니다. |
| Watch | Viewers and chat | 시청자 수, 채팅 속도, 또는 둘 다를 지켜볼지 정합니다. |
| Tell me when a top supporter arrives | On | 아래 구분에 속한 사람이 내 라이브에 들어오면 Co-pilot에 표시합니다. |
| Which supporters | Whale, Regular | Analytics → Gifters의 구분입니다: Whale, Regular, New, Lapsed, One-time, Occasional. |
| Sound | No sound | 상위 후원자가 도착하면 이 PC에서 재생되는 소리입니다. |
| Show the battle gap | On | 배틀 바 아래에 점수 차, 양쪽의 득점 속도, 동점이 되기 위해 필요한 점수를 표시합니다. |
| Highlight the last | 30 s | 배틀의 마지막 몇 초를 강조합니다. |
| Scoring rate measured over | 30 s | 배틀 바 아래의 득점 속도는 이 시간 동안의 평균입니다. |
| Hide repeated messages | On | 너무 자주 반복되는 메시지는 Co-pilot의 목록에서 제외합니다. |
| Repeated at least | 3 times | 같은 메시지가 몇 번 나타나야 숨길지 정합니다. |
| Within | 60 s | 반복은 이 시간 안에 일어나야 합니다. |
| My warn words | auto | 내가 만든 목록입니다. Co-pilot은 그중 하나가 들어 있는 댓글을 표시합니다. TikTok의 규정에 대해서는 아무 말도 하지 않습니다. |
| Moderator view | Off | 방에서 돕는 사람을 위해 금액 수치가 없는 Co-pilot입니다. |
| Panels to show | alerts, questions, returning, first, goal | alerts, questions, returning, first, goal 중 아무거나 고를 수 있습니다. |
| Digest after every live | On | 최고의 장면, 가장 큰 이탈 구간, 새 상위 선물러, 몇 가지 제안을 라이브가 끝날 때 저장합니다. |
| Top moments to list | 5 | 요약에 나열할 그 라이브의 최고 장면 수입니다. |
| Drop-offs to list | 3 | 요약에 나열할 시청자가 가장 크게 줄어든 구간의 수입니다. |
| A drop-off is a fall of | 20 % | 시청자가 1분에서 다음 1분 사이에 이 비율만큼 줄어든 경우입니다. |
| Top gifters to check for new faces | 5 | 요약은 이 수의 상위 선물러 중 새로 들어온 사람을 알려 줍니다. |
| Overlays for OBS | Off | 이 PC에서만 다섯 개의 브라우저 소스 페이지를 제공합니다: 목표 바, 선물러 순위표, 최근 선물, 투표 결과, 경품 당첨자. _(restart)_ |
| Port | 8765 | 이 PC에서 페이지 주소는 http://127.0.0.1:<port>/ 입니다. _(restart)_ |
| Leaderboard rows | 5 | 순위표 오버레이에 표시할 선물러의 수입니다. |
| Recent gifts shown | 6 | 최근 선물 오버레이에 표시할 최신 선물의 수입니다. |
| Gift-tier triggers | Off | 선물이 한 단계에 도달하면 다른 도구가 쓸 수 있도록 Triggers/events.jsonl과 오버레이 서버에 한 줄을 씁니다. |
| Tiers (diamonds) | 100, 1000, 5000 | 선물은 도달한 가장 높은 단계를 작동시킵니다. |
| Remind me before a planned live | 15 min | 주간 계획(co-pilot → Before you go live)의 시간대 이만큼 전에 알립니다. 0 = 알림 없음. |
| Speak alerts during a live | Off | 라이브를 위해 Co-pilot이 열려 있는 동안 아래에서 고른 이벤트를 PC가 소리 내어 말합니다. 라이브 자체에는 아무것도 전송되지 않습니다. |
| Mute voice alerts for now | Off | 선택한 내용은 그대로 두고 음성과 소리를 끕니다. Co-pilot의 스피커 버튼도 같은 일을 합니다. |
| A gift arrives | Say it | 아래 크기 이상의 선물이 도착했을 때의 동작입니다: 보낸 사람과 선물 이름을 말하거나 짧은 소리를 재생합니다. |
| Only gifts worth at least | 100 diamonds | 이보다 작은 선물은 조용히 넘어가, 장미가 쏟아져도 내 말과 겹치지 않습니다. |
| A top supporter arrives | Say it | 내가 고른 구분(위의 Supporter arrives)의 사람이 들어오면 'Maya is here'라고 말하거나 짧은 소리를 냅니다. |
| A new follower | Nothing | 라이브 중에 누군가 팔로우할 때입니다. 사람이 많은 라이브에서는 말이 너무 많아져 기본값은 꺼져 있습니다. |
| A question in chat | Nothing | 댓글이 물음표로 끝나면 소리 내어 읽어 줍니다. 기본값은 꺼져 있습니다. |
| Voice volume | 80 % | 음성의 크기입니다. 소리는 시스템 음량을 따릅니다. |
| Voice speed | 0 | 0은 음성의 보통 속도입니다. 낮으면 느리고 높으면 빠릅니다. |
| Voice | auto | 설치된 음성의 이름입니다. 비우면 시스템 기본값입니다. Co-pilot의 Voice alerts에서 목록으로 고르세요. |
| Pause between lines | 1.5 s | 알림이 이어져 들리지 않도록 말한 줄마다 두는 무음입니다. |
| Lines that may wait | 5 | 대기 중인 줄이 이보다 많아지면 가장 오래된 것을 버려, 선물이 쏟아져도 몇 분씩 말하지 않게 합니다. |

## Live co-pilot

| 설정 | 기본값 | 설명 |
|---|---|---|
| Goal | Diamonds | 라이브 중 Co-pilot 창의 진행 바가 세는 대상입니다. |
| Goal target | 1000 | 한 번의 라이브에서 달성하고 싶은 수입니다. 0이면 목표 바를 숨깁니다. |
| Question stays open for | 180 s | 답하지 않은 질문이 사라지기 전에 Co-pilot에 머무는 시간입니다. |
| Window opacity | 92 % | Co-pilot 창이 얼마나 비치는지 정해, 다른 앱 위에 두고 쓸 수 있게 합니다. |
| Text size | 13 px | Co-pilot 창의 글자 크기입니다. |
| Open when my account goes live | Off | 아래 계정이 라이브를 시작하면 Co-pilot을 자동으로 엽니다. |
| My account | auto | 내 @username입니다. Co-pilot은 이 계정을 호스트로 취급합니다. |

## Weekly digest

| 설정 | 기본값 | 설명 |
|---|---|---|
| Make a weekly digest | On | 일주일에 한 번 성장, 최고의 라이브, 상위 후원자, 최적의 시간을 한 페이지로 요약합니다. |
| Day | Monday | 주간 요약을 만드는 요일입니다. |
| Time | 09:00 | 주간 요약을 만드는 시각입니다. |
| Send headline to phone | On | 휴대폰 알림이 켜져 있으면 핵심 숫자도 휴대폰으로 보냅니다. |
| Open the digest when it is ready | Off | 요약이 만들어지는 즉시 브라우저에서 요약 페이지를 엽니다. |

## Posts

| 설정 | 기본값 | 설명 |
|---|---|---|
| Track posts | On | 새 동영상과 사진 게시물을 지켜봅니다. _(per-account)_ |
| Auto-download new posts | On | 새 게시물이 올라오는 즉시 내 PC에 저장합니다. _(per-account)_ |
| Download existing posts at first check | Off | 계정을 추가했을 때 이미 있던 게시물도 저장합니다. _(per-account)_ |
| Track stories | On | 새 스토리를 지켜봅니다. _(per-account)_ |
| Auto-download stories | On | 24시간 뒤 사라지기 전에 스토리를 내 PC에 저장합니다. _(per-account)_ |
| Posts examined per check | 30 | 확인할 때마다 가장 최근 게시물 몇 개를 살펴볼지 정합니다. 게시물을 아주 많이 올리는 사람이 아니면 30이면 충분합니다. |
| yt-dlp format | bv*+ba/b | 고급: 다운로더가 고르는 영상 화질입니다. 바꿔야 한다는 것을 확실히 알지 못하면 그대로 두세요. |
| gallery-dl fallback for photo posts | On | 첫 번째 도구로 안 될 때 사진 슬라이드쇼에 두 번째 다운로드 도구를 사용합니다. |
| Download timeout | 600 s | 하나의 다운로드가 이보다 오래 걸리면 포기합니다. |
| Download sub-folder | {handle} | 다운로드를 폴더로 나누는 방식입니다. 예: 계정마다 폴더 하나. |
| Latest posts shown for an account | 12 posts | 계정의 Overview에 처음 보여 줄 게시물의 수입니다. 더 보기를 누르면 같은 수가 추가됩니다. 계정마다 따로 정할 수 있습니다. _(per-account)_ |
| Track post performance | On | 최근 각 게시물의 조회수와 좋아요를 시간에 따라 기록해 얼마나 빨리 늘었는지 볼 수 있게 합니다. _(per-account)_ |
| Sample views and likes every | 3600 s | 조회수와 좋아요를 얼마나 자주 기록할지 정합니다. 일반 게시물 확인 때 읽습니다. _(per-account)_ |
| Track each post for | 14 days | 이보다 오래된 게시물은 더 이상 수집하지 않습니다. |

## Notifications

| 설정 | 기본값 | 설명 |
|---|---|---|
| Alerts on | On | Off: 팝업도 휴대폰 알림도 없습니다. 계정마다 따로 끌 수 있으며, 그 활동은 계속 기록됩니다. _(per-account)_ |
| Windows toasts | On | 이 PC에 팝업 알림을 표시합니다. |
| Toast sound | On | 팝업마다 소리를 재생합니다. |
| Which sound | Windows default | 알림이 재생하는 소리입니다. 계정마다 따로 정할 수 있어, 보지 않고도 누구인지 알 수 있습니다. _(per-account)_ |
| My own sound file | auto | 'My own sound file'을 고르면 재생할 .wav 파일입니다. 계정마다 따로 정할 수 있습니다. _(per-account)_ |
| ntfy push to phone | Off | 무료 ntfy 앱으로 알림을 휴대폰에 보냅니다. 위의 QR 코드를 스캔해 설정하세요. |
| ntfy server | https://ntfy.sh | 사용할 ntfy 서비스입니다. 직접 운영하지 않는다면 ntfy.sh로 두세요. |
| ntfy topic | auto | 휴대폰 알림용 비공개 채널 이름입니다. 아는 사람은 누구나 알림을 읽을 수 있으니 비밀로 하세요. |
| ntfy access token | auto | 비밀번호로 보호되는 자체 ntfy 서버를 운영할 때만 필요합니다. |
| Attach cover/avatar images | On | 휴대폰 알림에 프로필 사진이나 동영상 커버를 붙입니다. |
| Discord alerts for a team | Off | Events에서 체크한 알림을 Discord 채널로 보냅니다. 그 채널의 모든 사람이 읽을 수 있습니다. |
| Discord webhook link | auto | 채널 설정(Integrations, Webhooks)의 웹훅 링크를 붙여 넣으세요. 비공개로 두세요. 이 링크가 있으면 누구나 그곳에 글을 올릴 수 있습니다. |
| Telegram alerts for a team | Off | Events에서 체크한 알림을 내 봇을 통해 Telegram 채팅으로 보냅니다. 그 채팅의 모든 사람이 읽을 수 있습니다. |
| Telegram bot token | auto | BotFather가 내 봇에 준 토큰입니다. 비공개로 두세요. 이 토큰이 있으면 누구나 봇인 것처럼 보낼 수 있습니다. |
| Telegram chat ID | auto | 봇이 글을 올리는 채팅이나 그룹의 번호(그룹은 -로 시작함) 또는 공개 @channelname입니다. |
| Do not disturb | Off | 모든 알림을 끕니다. 모든 내용은 Activity에 계속 기록됩니다. |
| Quiet hours | Off | 예를 들어 밤사이의 방해 금지 시간을 켭니다. |
| Quiet from | 23:00 | 방해 금지 시간이 시작되는 시각입니다. |
| Quiet until | 07:30 | 방해 금지 시간이 끝나는 시각입니다. |
| During quiet hours | Deliver silently | 방해 금지 시간 동안의 동작입니다: 알림이 소리 없이 도착하거나, 보류되거나, 라이브만 통과합니다. |
| Toast 'Mute' button duration | 60 min | 팝업의 Mute 버튼이 알림을 끄는 시간입니다. |

### Per-event notifications

| 이벤트 | Windows 토스트 | 휴대폰 (ntfy) | ntfy 우선순위 |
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

| 설정 | 기본값 | 설명 |
|---|---|---|
| Phone app | Off | 코드를 스캔해 연결한 휴대폰에 휴대폰 크기의 TT HostKit을 제공합니다. 내 Wi-Fi에서만 작동하며 기본값은 꺼짐입니다. |
| Let the phone make changes | On | On: 연결된 휴대폰이 일시정지, 확인, 녹화, 계정 추가를 할 수 있습니다. Off: 보기만 할 수 있습니다. 삭제는 절대 할 수 없습니다. |
| Port | 8787 | 휴대폰 앱이 제공되는 포트입니다. Windows가 비공개 네트워크에서 허용할지 한 번 물을 수 있으니 허용하세요. |
| Pairing key | auto | 연결 코드 안에 들어 있는 비밀 값입니다. 이 값을 가진 내 Wi-Fi의 누구나 휴대폰 앱을 열 수 있으니 비공개로 두세요. |
| Show notes about viewers in the phone app | Off | On: 시청자에 대한 메모가 연결된 모든 사람의 휴대폰 앱에 표시됩니다. Off: 이 PC에서만 볼 수 있습니다. |
| View-only people may write notes | Off | On: 보기 전용인 사람도 시청자 메모와 인수인계 메모를 쓸 수 있습니다. 그 외에는 여전히 아무것도 바꿀 수 없습니다. |

## Capture

| 설정 | 기본값 | 설명 |
|---|---|---|
| Screenshot shortcut | Ctrl+Shift+S | 앱의 모든 창에서 작동합니다. 비우면 단축키가 없습니다. |
| Copy each screenshot to the clipboard | On | 채팅이나 편집기에 바로 붙여 넣을 수 있게 준비됩니다. |
| Screenshots folder | auto | 비우면 <data>/Screenshots입니다. 그 안에 계정마다 폴더가 하나씩 생깁니다. |
| Record shortcut | Ctrl+Shift+R | 맨 앞에 있는 창의 녹화를 시작하고 멈춥니다. 비우면 단축키가 없습니다. |
| Record sound | On | PC가 재생하는 소리(들리는 그대로의 라이브나 다시보기)가 녹화에 들어갑니다. |
| Recording shape | As the window | 고정된 비율을 고르면 창이 그 틀 안에 맞춰집니다. |
| Save the last | 30 s | 'Save the last seconds' 단축키가 진행 중인 녹화에서 라이브의 마지막 얼마만큼을 잘라낼지 정합니다. |
| Save the last seconds shortcut | Ctrl+Shift+L | 비우면 단축키가 없습니다. |
| Card size | 9:16 vertical, 1080x1920 (TikTok, Reels, Shorts) | 공유 카드와 애니메이션 카드의 비율입니다. |
| Show the TikTok safe-zone guide | Off | 발표 모드와 카드 미리보기에서 TikTok 자체 버튼과 캡션이 놓이는 위치를 표시합니다. 저장되는 파일에는 절대 들어가지 않습니다. |
| Presentation mode shortcut | Ctrl+Shift+P | 비우면 단축키가 없습니다. Esc는 항상 발표 모드를 끝냅니다. |
| Text size in presentation mode | 125 % | 큰 글자는 휴대폰에서 더 잘 읽힙니다. 100 %가 보통 크기입니다. |
| Stamp captures with the brand | On | 그 호스트의 스크린샷, 패널 사진, 녹화 아래에 호스트의 사진, 핸들, 내 크레딧이 들어간 얇은 띠를 추가합니다. _(per-account)_ |
| Brand colour | #7C6CFF | #RRGGBB 형식의 색입니다. 카드와 띠에 사용됩니다. _(per-account)_ |
| Second brand colour | #22D3EE | #RRGGBB 형식의 색입니다. _(per-account)_ |
| Editor's credit | auto | 예: Edit by @yourname. 카드와 띠에 작게 표시됩니다. _(per-account)_ |
| Hashtags for captions | #tiktoklive #live | 작성되는 모든 캡션에 추가됩니다. _(per-account)_ |

## TikTok account

| 설정 | 기본값 | 설명 |
|---|---|---|
| Use my sign-in for checks | Off | 확인과 다운로드가 내 계정이 볼 수 있는 것을 볼 수 있게 합니다. Off가 가장 안전합니다. TikTok은 도구가 사용하는 계정을 제한할 수 있습니다. |

## Network

| 설정 | 기본값 | 설명 |
|---|---|---|
| Proxy | auto | VPN이 PC 전체를 덮는다면 비워 두세요. 프록시 앱을 쓸 때만 채우세요. _(restart)_ |
| Browser impersonation | Chrome | 앱이 TikTok과 통신할 때 어떤 브라우저인 척할지 정합니다. Chrome이 가장 잘 작동합니다. |
| Pause checks while offline | On | TikTok에 연결할 수 없으면(예: VPN이 꺼짐) 오류를 쌓지 않고 확인을 일시정지합니다. |
| Offline retry | 20 s | 오프라인인 동안 TikTok에 다시 연결할 수 있는지 얼마나 자주 시험할지 정합니다. |

## Storage

| 설정 | 기본값 | 설명 |
|---|---|---|
| Data folder | auto | 앱 데이터의 기본 폴더입니다. 비워 두면 표준 Windows 위치를 씁니다. _(restart)_ |
| Downloads folder | auto | 저장한 게시물과 스토리가 가는 곳입니다. 비워 두면 데이터 폴더에 보관합니다. _(restart)_ |
| Recordings folder | auto | 녹화한 라이브가 가는 곳입니다. 녹화를 많이 한다면 큰 드라이브를 고르세요. _(restart)_ |
| Chat logs folder | auto | 저장한 라이브 채팅이 가는 곳입니다. _(restart)_ |
| Keep logs for | 14 days | 오래된 로그 파일은 이 일수가 지나면 삭제됩니다. |
| Keep cache for | 30 days | 임시 파일(사진, 미리보기)은 이 일수가 지나면 지워집니다. |
| Keep activity for | 365 days | Activity에서 이보다 오래된 항목은 제거됩니다. |
| Clean up automatically | Off | 아래의 규칙을 하루에 몇 번 저절로 적용합니다. Off: 직접 정리하기 전에는 아래의 어떤 것도 제거되지 않습니다. |
| Keep recordings for | 0 days | 이보다 오래된 녹화는 휴지통으로 갑니다. 0이면 영원히 보관합니다. |
| Most space for recordings | 0 GB | 녹화가 이보다 많은 공간을 차지하면 가장 오래된 것부터 지웁니다. 0은 제한 없음입니다. |
| Keep saved posts for | 0 days | 이보다 오래된 저장된 게시물과 스토리는 휴지통으로 갑니다. 0이면 영원히 보관합니다. |
| Keep chat and gifts of lives for | 0 days | 이보다 오래된 라이브는 채팅과 선물을 잃어 Replay, Search, Insights에서 사라집니다. 0이면 영원히 보관합니다. |
| Keep clips for | 0 days | 이보다 오래된 클립과 하이라이트 릴은 휴지통으로 갑니다. 0이면 영원히 보관합니다. |
| Keep exports for | 0 days | 이보다 오래된 내보낸 파일은 휴지통으로 갑니다. 0이면 영원히 보관합니다. |
| Keep screenshots and app recordings for | 0 days | 이보다 오래된 스크린샷, 앱 녹화, 카드는 휴지통으로 갑니다. 0이면 영원히 보관합니다. |
| Keep follower history for | 0 days | 이보다 오래된 팔로워 차트의 점은 제거됩니다. 0이면 전체 기록을 보관합니다. |
| Keep post view samples for | 0 days | 이보다 오래된 게시물 조회수 기록은 제거됩니다. 0이면 모두 보관합니다. |
| Keep "no longer listed" followers for | 0 days | 팔로워 목록에서 사라진 사람은 이 시간이 지나면 잊혀집니다. 0이면 영원히 보관합니다. |
| Keep remembered viewers for | 0 days | 이 기간 동안 라이브에서 보이지 않은 시청자는 잊혀집니다. 0이면 영원히 보관합니다. |

## Updates

| 설정 | 기본값 | 설명 |
|---|---|---|
| Check GitHub for app updates | On | 하루에 한 번 TT HostKit의 새 버전을 확인합니다. |
| Install app updates automatically | Off | 새 버전을 저절로 설치합니다. Off: 먼저 물어봅니다. 녹화 중에는 절대 업데이트하지 않습니다. |
| Include pre-releases | Off | 완성되기 전의 테스트 버전도 제공합니다. 안정성을 원하면 꺼 두세요. |
| Auto-update tools | On | 다운로드 도구를 최신으로 유지합니다. TikTok이 자주 바뀌므로 이렇게 하면 계속 작동합니다. |
| Check every | 24 h | 업데이트를 얼마나 자주 확인할지 정합니다. |
| Update yt-dlp | On | 동영상 다운로더를 최신으로 유지합니다. |
| Update gallery-dl | On | 사진 다운로더를 최신으로 유지합니다. |
| Update TikTokLive | Within 7.x only | 라이브 채팅 도구를 최신으로 유지합니다. 'Within 7.x'는 기능을 망가뜨릴 수 있는 큰 변화를 피합니다. |
