# 문제 해결

## 먼저 해 볼 것: 대부분의 문제를 해결하는 세 가지 확인

1. **Logs를 보세요.** About → **Open logs**(또는 Ctrl+Shift+G)가 무엇이 왜 실패했는지 쉬운 말로 알려 줍니다. 파일은 `<data folder>\Logs`에 있습니다.
2. **사이드바 맨 아래를 확인하세요.** 앱이 지켜보는 중인지, 일시정지인지, 오프라인인지, TikTok이 제한하는 중인지 알려 줍니다.
3. **버전을 확인하세요.** **About**에 버전이 표시되고 업데이트 버튼이 있습니다. 많은 오류는 최신 버전에서 이미 고쳐져 있습니다.

아래에서 문제가 생기는 곳별로 찾아보세요. 각 줄은 보이는 증상, 원인, 해결 방법을 알려 줍니다.

- [설치와 시작](#installing-and-starting)
- [언어](#language)
- [TikTok에 연결](#connecting-to-tiktok)
- [PC의 알림](#alerts-on-the-pc)
- [휴대폰의 알림](#alerts-on-your-phone)
- [휴대폰 앱](#the-phone-app)
- [녹화](#recording)
- [시청과 다시보기](#watching-and-replay)
- [사람, 목록, 숫자](#people-lists-and-numbers)
- [저장 공간](#storage)
- [업데이트](#updating)
- [Mac에서](#on-a-mac)
- [설정 초기화](#reset-the-settings)
- [문제 신고](#report-a-problem)

## 설치와 시작

| 보이는 증상 | 원인 | 해결 방법 |
|---|---|---|
| 파란 상자: **Windows protected your PC** | 설치 프로그램이 유료 인증서로 서명되지 않아, 소규모 개발자의 새 프로그램처럼 Windows가 경고함 | **More info**를 누르고 **Run anyway**를 누르세요. 먼저 파일을 확인할 수 있습니다: [다운로드 페이지](https://tthostkit.github.io/download.html)의 "Check your download"를 보세요. |
| PowerShell 줄이 모든 것을 내려받은 뒤 아무것도 설정되지 않음 | 예전 설치 줄은 Windows의 기본 스크립트 정책을 쓰는 PC에서 설정 단계를 실행하지 못했음 | 같은 줄을 다시 실행하세요. 이제 그 정책이 허용하는 방식으로 설정을 시작하며, 한 단계가 실패하면 그렇다고 분명히 알려 줍니다. |
| 설치가 몇 분 동안 멈춘 것처럼 보임 | 첫 설치는 앱이 실행되는 데 필요한 부품을 내려받음 | 그대로 두세요. 인터넷이 필요하고 보통 몇 분이 걸립니다. |
| 앱이 시작되지 않음 | 파일이나 패키지가 손상됨 | 설치 프로그램을 다시 실행하세요. 데이터와 설정은 유지한 채 앱을 복구합니다. 그다음 `Logs\tthostkit.log`를 보세요. |
| 바탕화면 아이콘이 아무 반응이 없거나 두 개임 | 바탕화면이 OneDrive로 PC들 사이에 공유되고, 아이콘이 다른 PC에서 만들어졌음 | **TT HostKit (this PC's name)**이라는 아이콘이나 시작 메뉴 항목을 쓰세요. 2.0.6 버전부터 설치 프로그램이 PC마다 따로 아이콘을 만듭니다. |
| 앱은 열리지만 계정이나 데이터가 없음 | 다른 데이터 폴더를 읽고 있음 | Settings → Storage → **Data folder**: 비어 있으면 기본값입니다. 내 데이터가 있는 폴더를 다시 가리키고 앱을 다시 시작하세요. |
| 쓰던 페이지가 메뉴에서 사라짐 | **Show these areas**로 숨겨졌음 | Settings → Essentials → **Show these areas**: 다시 켜세요. 아무것도 삭제되지 않았습니다. |
| Logs가 메뉴에 없음 | About 안으로 옮겨졌음 | About → **Open logs**, 또는 Ctrl+Shift+G. |
| Ctrl+숫자가 전과 다른 페이지를 엶 | 숫자는 메뉴를 따르는데 메뉴에 Recordings가 추가되었음 | Ctrl+1부터 Ctrl+9는 Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search, Settings이고, Ctrl+0은 About입니다. |
| 창이 닫히는데 앱은 계속 실행 중임 | **Close button hides to tray** 설정 때문임 | 트레이 아이콘을 마우스 오른쪽 버튼으로 클릭 → **Quit**, 또는 Settings → General에서 그 설정을 끄세요. |

## 언어

| 보이는 증상 | 원인 | 해결 방법 |
|---|---|---|
| 앱이 읽을 수 없는 언어로 나옴 | 언어를 잘못 골랐거나, 앱이 PC의 언어를 따랐음 | 트레이 아이콘을 마우스 오른쪽 버튼으로 클릭 → 지구본 아이콘이 있고 "· Language"로 끝나는 항목 → 목록의 맨 앞인 **English**. 또는 Settings → General을 열면 첫 번째 설정 옆의 **English**라고 표시된 버튼은 항상 영어로 적혀 있습니다. 앱이 즉시 바뀝니다. |
| 글자가 빈 상자로 나옴 | PC에 그 문자의 글꼴이 없음. Windows 11에는 앱의 모든 언어용 글꼴이 있지만 오래된 Windows에는 없을 수 있음 | 위 줄처럼 영어로 돌아가세요. Windows Settings → Time & language에서 그 언어를 추가하면 글꼴이 설치될 수 있으니, 그다음 다시 고르세요. 언어와 Windows 버전을 적어 [신고해 주세요](#report-a-problem). |
| 일부 텍스트가 여전히 영어임 | 채팅, 이름, 선물 이름은 TikTok이 보내는 그대로 표시됨. 몇몇 시스템 버튼(Yes, No, Cancel)과 입력하는 키워드는 영어로 남음. 도움말과 웹사이트는 영어만 있음 | 정상입니다. 앱의 문장 전체가 영어로 남아 있다면 번역이 빠진 것입니다: [신고해 주세요](#report-a-problem). [Why is some text still in English?](faq.md#why-is-some-text-still-in-english)를 보세요. |
| 번역이 틀렸거나 어색함 | 번역은 기계 번역이며 아직 원어민의 검토를 거치지 않았음 | [신고해 주세요](#report-a-problem). 또는 직접 고칠 수도 있습니다: [A translation is wrong. How do I fix it?](faq.md#a-translation-is-wrong-how-do-i-fix-it)를 보세요. |
| 언어를 바꾼 뒤에도 창이 예전 언어로 남음 | 따로 열려 있는 창(다시보기, Co-pilot, 라이브 뷰어)은 텍스트를 유지함 | 그 창을 닫았다가 다시 여세요. |
| Activity의 오래된 알림이 다른 언어로 나옴 | 알림은 만들어질 때의 언어로 저장됨 | 정상입니다. 새 알림은 새 언어를 씁니다. |
| 휴대폰 앱이 PC와 다른 언어임 | 그 휴대폰에서 언어를 골랐음 | 휴대폰에서: More → Language → **Same as the PC**. |
| 설정이 내가 입력한 단어를 무시함 | 입력할 키워드를 나열하는 설정은 표시된 영어 단어만 이해함 | 설정의 한 줄 도움말에 표시된 영어 단어를 입력하세요. |

## TikTok에 연결

| 보이는 증상 | 원인 | 해결 방법 |
|---|---|---|
| 사이드바에 **Offline - TikTok unreachable**이라고 나옴 | VPN이 꺼져 있거나 내 네트워크에서 TikTok이 차단됨 | VPN을 연결하거나 Settings → Network에서 프록시를 설정하세요. 확인은 저절로 재개됩니다. |
| 계정에 **Issue**가 표시됨 | 사용자 이름이 틀렸거나, 계정이 삭제 또는 정지되었거나, 일시적인 차단 | 계정을 열어 마지막 문제를 읽은 뒤 **Check now**를 누르세요. 사용자 이름이 바뀌었다면 새 이름으로 계정을 다시 추가하세요. |
| 모든 계정의 프로필이나 게시물 확인이 실패함 | TikTok이 웹사이트를 바꿨음 | About → **Update download tools**, 그다음 재시작하세요. 계속되면 [신고해 주세요](#report-a-problem). |
| 사이드바나 계정에 **TikTok is limiting checks**라고 나옴 | TikTok이 당분간 데이터 없이 응답하는 중이며, 보통 내 연결에서 요청이 많았기 때문 | 할 일이 없습니다. 그 확인들은 15분 쉬고, 그다음 더 길게 쉬다가 저절로 재개됩니다. 쉬는 시간은 앱을 재시작해도 기억되므로 재시작해도 짧아지지 않습니다. 라이브, 채팅, 녹화는 보통 계속 작동합니다. 계속 일어나면 Settings → Monitoring에서 간격을 늘리세요. |
| 요청이 너무 많다거나 봇 확인 페이지가 나옴 | 계정 수에 비해 간격이 너무 짧음 | Settings → Monitoring에서 간격을 늘리세요. |
| **Add account**에서 "Not a username"이라고 나옴 | @username과 tiktok.com/@name 링크만 허용됨 | 사용자 이름(영문자, 숫자, _ 와 ., 2자에서 24자)이나 프로필 링크를 붙여 넣으세요. 동영상 하나의 링크나 공유 링크는 안 됩니다. |
| 계정이 **is private now**라고 나옴 | 소유자가 비공개로 바꿨음 | 비공개인 동안에는 아무것도 읽을 수 없습니다. 앱은 조용히 계속 확인하다가 다시 공개되면 이어서 진행합니다. |

## PC의 알림

| 보이는 증상 | 원인 | 해결 방법 |
|---|---|---|
| 팝업이 전혀 안 뜸 | Windows의 방해 금지나 집중 지원이 켜져 있거나, 이 앱의 팝업이 꺼져 있음 | Windows Settings → System → Notifications → **TT HostKit**: On. 앱에서는 Settings → Notifications를 확인하고, 사이드바 맨 아래의 **Quiet**가 켜져 있지 않은지 보세요. |
| 한 계정의 팝업만 안 뜸 | 그 계정의 알림이 꺼져 있음 | 계정을 열고 → 그 계정의 설정 → **Alerts on**. |
| 팝업은 오는데 소리가 안 남 | **Toast sound**가 꺼져 있거나 소리가 없음으로 설정됨 | Settings → Notifications → **Toast sound**와 **Which sound**. |
| 내 소리 파일이 재생되지 않음 | 파일이 옮겨졌거나 .wav가 아님 | Settings → Notifications → **My own sound file**에서 다시 고르세요. 없는 파일은 Windows 소리로 대체됩니다. |
| 밤에 아무것도 오지 않음 | Quiet hours | Settings → Notifications → **Quiet**. |
| 음성 알림이 말을 하지 않음 | Co-pilot이 닫혀 있거나, 음성 알림이 꺼졌거나 음소거되었거나, PC에 설치된 음성이 없음 | 음성 알림은 그 라이브를 위해 Co-pilot이 열려 있는 동안에만 작동합니다. Co-pilot의 스피커 버튼을 클릭하세요. 설치된 음성이 없다면 소리를 고르거나 Windows의 음성 설정에서 음성을 추가하세요. |
| Discord나 Telegram에 아무것도 오지 않음 | 채널이 꺼져 있거나, 링크나 토큰이 틀렸거나, 그 알림이 체크되지 않았음 | Settings → Notifications → **Alerts for a team** → **Send a test message**. 그다음 Advanced 아래 Events 표의 Discord나 Telegram 열에서 그 알림을 체크하세요. Do not disturb, quiet hours, 계정의 "Alerts on"도 이를 보류시킵니다. |

## 휴대폰의 알림

설정을 포함한 전체 안내는 [휴대폰에서 TT HostKit 사용하기](phone.md#part-1-phone-alerts)에 있습니다.

| 보이는 증상 | 원인 | 해결 방법 |
|---|---|---|
| 테스트가 도착하지 않음 | 휴대폰이 이 채널을 구독하지 않았음 | Settings → Notifications: ntfy 앱에서 코드를 다시 스캔하고, **ntfy push to phone**을 켠 뒤 **Send test to phone**을 누르세요. |
| 테스트는 도착하지만 실제 알림은 오지 않음 | 그 이벤트의 휴대폰 스위치가 꺼져 있음 | Settings → Notifications: 원하는 이벤트의 휴대폰 열을 켜세요. |
| Android에서 알림이 늦게 옴 | 휴대폰이 배터리를 아끼려고 ntfy를 잠재움 | Android Settings → Apps → ntfy → Battery → **Unrestricted**. |
| **New topic** 이후 알림이 멈춤 | 휴대폰이 아직 예전 채널을 듣고 있음 | 새 코드를 스캔하세요. |

## 휴대폰 앱

연결을 포함한 전체 안내는 [휴대폰에서 TT HostKit 사용하기](phone.md#part-2-the-phone-app)에 있습니다.

| 보이는 증상 | 원인 | 해결 방법 |
|---|---|---|
| 휴대폰에서 페이지가 로드되지 않음 | 다른 네트워크, 방화벽, 또는 VPN | PC와 같은 Wi-Fi(모바일 데이터도, 게스트 네트워크도 안 됨). Windows 방화벽에서 **Python**을 **Private** 네트워크에서 허용하세요. PC가 VPN을 쓴다면 "allow local network access"를 켜세요. |
| **Pair this phone**이 나타남 | 이 휴대폰에 키가 없거나 키가 바뀌었음 | Settings → Phone app의 코드를 스캔하세요. |
| 어제는 됐는데 오늘은 안 됨 | PC가 절전 상태이거나, 앱이 닫혔거나, PC의 주소가 바뀌었음 | PC를 깨우고, 앱을 열고, 코드를 다시 스캔하세요. |
| Settings에 **could not start on this port**라고 나옴 | 다른 프로그램이 그 포트를 쓰고 있음 | Settings → Phone app → **Port**: 8788을 시도하세요. |
| 도우미에게 **View only**가 보이고 버튼이 없음 | View only 권한으로 추가되었음 | Settings → Phone app → People who can connect → 이름 옆의 **Full access**. |
| 시청자 메모가 휴대폰에 안 보임 | 공유하기 전까지 PC에 머뭄 | Settings → Phone app → Advanced → **Show notes about viewers in the phone app**. 그러면 연결된 모든 사람이 읽을 수 있습니다. |
| **Send to phone**이 "Not ready to send"라고 나옴 | 휴대폰 앱이 꺼져 있거나 실행 중이 아님 | Settings → Phone app: 켜고 휴대폰을 한 번 연결하세요. |
| 녹화가 휴대폰에서 재생되지 않음 | MP4가 아니거나 휴대폰이 디코딩할 수 없음 | 앞으로의 녹화를 위해 Settings → Live → **Recording format** → MP4. 이 녹화는 PC에서 재생하세요. |

## 녹화

| 보이는 증상 | 원인 | 해결 방법 |
|---|---|---|
| 녹화가 시작되지 않음 | ffmpeg이 없음 | PowerShell에서 `winget install Gyan.FFmpeg`를 실행하거나 Settings → Live에서 경로를 지정하세요. Mac에서는: `brew install ffmpeg`. |
| Microsoft Store 버전에서 녹화가 시작되지 않음 | Store 버전은 ffmpeg을 스스로 설치하지 않음 | PowerShell에서 `winget install Gyan.FFmpeg`를 한 번 실행한 뒤 앱을 다시 시작하세요. |
| 라이브가 저절로 녹화되지 않음 | Auto-record가 꺼져 있음 | Settings → Live → **Auto-record lives**, 또는 한 계정의 설정에서 그 계정만 켜세요. Recordings → **Status and missed lives**는 어떤 계정이 녹화되고 다른 계정은 왜 안 되는지 알려 줍니다. |
| 라이브가 녹화되었는지 모르겠음 | 앱이 목록을 보관함 | Recordings → **Status and missed lives**에 녹화되지 않았거나 일부만 녹화된 모든 라이브가 이유와 함께, 그리고 앱이 확인하지 못한 시간대와 함께 나열됩니다. |
| "May have been missed"가 나열되어 있는데 아무도 라이브를 하지 않았음 | 앱은 20분 이상 확인하지 못했다는 것만 알고 있음 | 할 일이 없습니다. 이것은 앱이 지켜보지 못한 시간을 알려 주는 것이지 라이브가 있었다는 뜻이 아닙니다. |
| 몇 시간 뒤 녹화가 멈춤 | 최대 녹화 길이에 도달했음 | Settings → Live → **Maximum recording length**. 계정마다 정할 수 있습니다. |
| 오래된 녹화가 사라짐 | **Recordings to keep per account**가 설정되어 있거나 정리 규칙이 지움 | Settings → Live: 0이면 모두 보관합니다. About → Manage data에서 정리 규칙을 볼 수 있습니다. Recordings 페이지에서 녹화에 **Keep for ever**를 표시하면 아무것도 그것을 지우지 못합니다. |
| **Clip with captions…**가 없거나 ffmpeg이 할 수 없다고 나옴 | 그 라이브에 녹화가 없거나, 이 ffmpeg에 자막 필터가 없음 | 클립에는 그 구간의 녹화가 필요합니다. 전체 기능의 ffmpeg을 설치하세요: `winget install Gyan.FFmpeg`. |
| 녹화가 아주 큼 | TikTok이 보낸 그대로 보관됨 | Settings → Live → **Make recordings smaller**. 앱이 라이브 뒤에 각각을 줄여 줍니다. |
| 라이브가 녹화되지 않았고 Logs에 예전 버전의 오류가 나옴 | 설치된 버전이 오래되었음 | About → 업데이트하거나 최신 설치 프로그램을 실행하세요. |

## 시청과 다시보기

| 보이는 증상 | 원인 | 해결 방법 |
|---|---|---|
| 뷰어에 **Can't play this stream**이 나옴 | 스트림 주소가 만료되었거나 라이브가 끝났음 | 뷰어를 닫았다가 다시 여세요. |
| 다시보기에 채팅은 있는데 영상이 없음 | 그 라이브나 그 일부가 녹화되지 않았음 | 앞으로 영상을 보관하려면 auto-record를 켜세요. 채팅, 선물, 숫자는 앱이 들어간 모든 라이브에 저장됩니다(Settings → Live → **Auto-connect to live chat**). |
| 게스트가 **Guest #123456**으로 표시됨 | TikTok이 게스트를 숫자로만 줌 | 그 사람이 채팅하거나 좋아요를 누르거나 순위에 오르면 이름이 채워지고, 그 뒤 모든 라이브에서 유지됩니다. |
| 배틀 바에 이름 대신 **Host 1234**가 나옴 | 앱이 배틀 도중에 들어갔고, TikTok은 배틀이 시작될 때 호스트의 이름을 알려 줌 | 다음 배틀이 시작될 때 이름이 나타나며 그 라이브에서 기억됩니다. |
| 오래된 라이브의 다시보기에 배틀이나 게임 점수가 없음 | 점수가 1.4.0(배틀)과 1.5.0(여러 게스트 점수) 이전 버전에서는 저장되지 않았음 | 그 이후에 저장된 라이브에는 있습니다. |
| Browse를 처음 열 때 창이 깜빡임 | 오래된 버전 | 업데이트하세요. 2.0.3에서 고쳐졌습니다. |

## 사람, 목록, 숫자

| 보이는 증상 | 원인 | 해결 방법 |
|---|---|---|
| 팔로워 목록이 프로필의 숫자보다 짧음 | TikTok은 큰 목록의 일부, 약 10,000명만 내줌 | 정상입니다. 앱은 받은 모든 사람을 보관하며, 목록의 거의 전부가 돌아오지 않는 한 아무도 사라진 것으로 표시하지 않습니다. |
| 목록이 100줄에서 멈춤 | 긴 목록은 100개씩 로드됨 | 목록 아래의 **Show more**를 누르세요. |
| 금액이 이상해 보임 | 다이아몬드의 가치는 내가 정할 수 있는 추정치임 | Settings → Insights & clips → **Value of one diamond**와 **Currency symbol**. 계정마다 따로 정할 수 있습니다. |
| 분석 화면에 보여 줄 것이 없다고 나옴 | 선택한 기간에 라이브가 없음 | Analytics 맨 위에서 더 긴 기간을 고르세요. |
| Analytics 버튼이나 탭이 없음 | 창이 좁음 | 각 줄의 끝에 있는 **More**, **More views**, **More lenses** 아래에 있습니다. |
| TikTok Studio 파일이 엉뚱한 숫자를 가져옴 | 앱이 열을 잘못 짐작했음. TikTok의 열 이름은 다양함 | **Remove imported numbers…**, 다시 가져오고, 미리보기에서 각 열을 직접 지정하세요. |
| 패널이 가늘게 눌려 있음 | 예전에 저장된 구분선 | 패널 사이의 틈을 끌어 조정하세요. 2.2.0부터 눌린 패널은 더 이상 기억되지 않습니다. |

## 저장 공간

| 보이는 증상 | 원인 | 해결 방법 |
|---|---|---|
| 디스크가 차 가고 있음 | 녹화가 쌓임 | About → **Manage data**: 몇 일보다 오래된 녹화를 지우거나 총 크기에 한도를 두세요. **Make recordings smaller**와 **Recordings to keep per account**도 보세요. |
| 계정을 제거했는데 파일이 남아 있음 | 제거할 때 **Also remove its library** 상자를 체크하지 않았음 | 파일은 데이터 폴더의 Recordings, Downloads, ChatLogs 아래 계정 이름의 폴더에 있습니다. 그 폴더를 삭제하거나, 계정을 다시 추가한 뒤 상자를 체크하고 제거하세요. |
| **database was restored from a backup**이라는 메시지가 나옴 | 목록(계정, 라이브, 활동)을 담은 파일이 정전이나 디스크 가득 참 등으로 손상되었음 | 할 일이 없습니다. 최신 일일 사본이 그 자리에 놓였고 손상된 파일은 옆에 보관되었습니다. 녹화와 채팅 파일은 별개이며 영향을 받지 않습니다. 그날의 사본 이후에 목록에 올라온 것은 빠져 있습니다. |
| 예전 데이터베이스 사본이 필요함 | 앱이 일주일 동안 하루에 하나씩 보관함 | 앱을 닫으세요. 데이터 폴더의 `Backups`에 날짜가 이름에 들어간 하루당 파일 하나가 있습니다(`tthostkit-<date>.sqlite3`. 2.2 이전에 만든 사본은 예전 이름으로 시작하며 똑같이 작동합니다). 원하는 것을 데이터 폴더의 `tthostkit.sqlite3` 위에 복사한 뒤 앱을 시작하세요. |
| `Backups`에 내가 만들지 않은 `-wal`과 `-shm`으로 끝나는 파일 한 쌍이 있음 | 빈 데이터 폴더를 보고 시작한 앱의 다른 사본이 데이터베이스 옆에 부속 파일을 남겼음 | 할 일이 없습니다. 2.2.1 버전부터 앱이 그런 부속 파일을 `Backups`로 옮기고 그것 없이 데이터베이스를 엽니다. 둘을 함께 열면 데이터베이스가 비워질 수 있기 때문입니다. 아무것도 삭제되지 않으며 내 데이터베이스의 부속 파일은 그대로 둡니다. |
| 데이터베이스 이름이 예전 이름이 아니라 `tthostkit.sqlite3`이고 로그가 `tthostkit.log`임 | 2.2에서 이름이 바뀌었음 | 앱은 업데이트 후 첫 시작 때 예전 파일의 이름을 바꿉니다. 그때 파일이 사용 중이면 다음 시작 때 다시 시도하며, 그 사이에 잃는 것은 없습니다. |
| 모든 것을 다른 드라이브에 두고 싶음 | 데이터 폴더를 옮길 수 있음 | 앱을 닫고, 폴더를 옮긴 뒤 Settings → Storage → **Data folder**를 새 위치로 지정하세요. |
| 모든 것을 다른 PC에 두고 싶음 | 그것을 위한 도구가 있음 | Settings → Storage → **Move to another PC**. 한 번 복사하며 다른 PC의 목록을 바꿔 놓습니다. 합치지는 않습니다. |
| 다른 PC의 파일을 가져온 뒤 예전 목록이 사라짐 | 가져오기는 계정, 라이브, 게시물, 활동, 사람을 교체함 | 이전의 데이터베이스는 데이터 폴더의 `Backups`에 이름에 "replaced"가 들어간 채로 있습니다. 앱을 닫고 그것을 `tthostkit.sqlite3` 위에 복사하면 되돌아갑니다. 녹화와 채팅 파일은 건드리지 않았습니다. |

## 업데이트

| 보이는 증상 | 원인 | 해결 방법 |
|---|---|---|
| 업데이트 버튼이 실패함 | 다운로드가 중단되었거나 체크섬이 맞지 않았거나, 패키지를 설치하지 못했음 | 잃는 것은 없습니다. 실패한 업데이트는 예전 버전을 되돌려 놓습니다. 다시 시도하거나 최신 설치 프로그램을 실행하세요. |
| "This release is not signed with the project's key; nothing was installed" | 앱은 각 업데이트의 서명을 확인하는데 이 업데이트에는 서명이 없거나 잘못되었음 | 아무것도 설치되지 않았고 잃는 것도 없습니다. 나중에 다시 시도하세요. 계속되면 그 릴리스를 직접 설치하지 말고 [신고해 주세요](#report-a-problem). |
| 업데이트한 뒤 앱이 예전 버전으로 돌아감 | 새 버전이 이 PC에서 시작되지 못해 앱이 업데이트를 되돌렸음 | 앱은 일주일 동안 그 버전을 저절로 다시 설치하지 않습니다. Logs에서 이유를 보고 [신고해 주세요](#report-a-problem). About 페이지의 **Install and restart**는 내가 고를 때 다시 시도합니다. |
| 앱이 여전히 예전 버전을 표시함 | 재시작하지 않았음 | 트레이 아이콘을 마우스 오른쪽 버튼으로 클릭 → **Quit**, 그다음 앱을 다시 여세요. |

## Mac에서

Mac 버전은 아직 실제 Mac에서 시험해 보지 않은 베타입니다. [Can I use it on a Mac?](faq.md#can-i-use-it-on-a-mac)을 보세요.

| 보이는 증상 | 원인 | 해결 방법 |
|---|---|---|
| "No Mac download for this chip yet" | 그 릴리스에는 Mac 파일이 없음 | 최신 릴리스를 쓰세요. Mac 파일은 2.0.6부터 포함됩니다. |
| Apple 실리콘 Mac에서 앱이 열리지 않음 | 빌드가 Intel용이어서 Rosetta가 필요함 | Terminal에서: `softwareupdate --install-rosetta` |
| 녹화가 시작되지 않음 | ffmpeg이 설치되지 않았음 | Terminal에서: `brew install ffmpeg` (Homebrew는 brew.sh에 있음). |
| 앱 녹화가 실패하거나 화면이 검게 나옴 | Mac에 화면 녹화가 허용되지 않았음 | System Settings → Privacy & Security → Screen Recording → TT HostKit을 허용한 뒤 다시 시작하세요. |
| 내려받은 .dmg가 차단됨 | 서명되지 않았음 | 대신 Terminal 줄로 설치하세요. |
| 발표 모드를 나올 때 앱이 저절로 닫힘 | 2.2.3에서 고쳐짐 | 최신 버전으로 업데이트하세요. 자동화된 Mac 점검에서만 나타났습니다. |

## 설정 초기화

앱을 닫고 `%APPDATA%\TTHostKit\settings.json`(Mac에서는 `~/Library/Application Support/TTHostKit/settings.json`)의 이름을 바꾼 뒤 앱을 다시 시작하세요. 계정, 녹화, 기록은 그 파일에 들어 있지 않으며 건드리지 않습니다.

## 문제 신고

[이슈를 열고](https://github.com/tthostkit/tthostkit/issues/new/choose) 다음을 포함해 주세요.

1. **About**에 표시된 앱 버전
2. Windows인지 Mac인지, 그리고 그 버전
3. 무엇을 했고, 무엇을 기대했고, 대신 무슨 일이 일어났는지
4. `Logs\tthostkit.log`의 마지막 50줄. 공개하고 싶지 않은 사용자 이름은 지우세요.
