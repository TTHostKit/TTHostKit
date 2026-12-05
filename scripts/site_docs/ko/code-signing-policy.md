# 코드 서명 정책

**상태: 설치 프로그램은 아직 Windows용으로 서명되지 않았습니다.** TT HostKit은 오픈 소스 프로젝트를 위한 무료 코드 서명을 받기 위해
SignPath Foundation에 신청할 준비를 하고 있습니다. 승인될 때까지 `TTHostKit-Setup.exe`는 서명되지 않았고,
Windows는 "Windows protected your PC" 경고를 표시하며, 모든 릴리스는 다운로드한 파일을 확인할 수 있도록
SHA-256 체크섬을 함께 게시합니다.

**Microsoft Store 버전은 서명되어 있습니다.** 버전 2.2.4부터 각 릴리스는 같은 소스로 Microsoft Store 패키지(MSIX)도 빌드합니다. Store가 그 패키지에 서명하므로, Store에서 설치한 버전은 경고 없이 열립니다. GitHub의 설치 프로그램은 달라진 것이 없으며 여전히 서명되지 않았습니다.

별도로, 버전 2.2.0부터 앱은 자체 업데이트를 확인합니다. 릴리스의 체크섬 목록은
이 프로젝트의 키로 서명되며, 앱은 그 키로 서명되지 않은 목록의 업데이트를 거부합니다.
이것은 Windows 코드 서명 인증서가 아니며 경고를 없애 주지 않습니다.
[프로젝트 자체의 업데이트 키](#the-projects-own-update-key)를 참고하세요.

프로젝트가 승인되면 릴리스에 다음 문구가 들어갑니다.

> Free code signing provided by SignPath.io, certificate by SignPath Foundation

인증서는 SignPath Foundation의 것이므로, Windows는 설치 프로그램의 게시자로 **SignPath Foundation**을
표시합니다.

## 서명 대상

[tthostkit/tthostkit](https://github.com/tthostkit/tthostkit)의 소스로 빌드한 설치 프로그램 `TTHostKit-Setup.exe`만 서명합니다.
여기에는 이 프로젝트 자체의 파일만 들어 있고
다른 사람의 것은 없습니다. 전체 목록은
[서드파티 고지](https://github.com/tthostkit/tthostkit/blob/main/THIRD-PARTY-NOTICES.md)에 있습니다.

## 프로젝트 자체의 업데이트 키

릴리스의 Windows 파일 체크섬 목록인 `SHA256SUMS.txt`는 빌드 중에
Ed25519 키로 서명됩니다. 서명은 `SHA256SUMS.txt.sig`로 그 옆에 게시됩니다. 비공개
키는 GitHub 저장소의 비밀 값이며 빌드에서만 사용합니다. 공개 키는 앱 안에
있습니다(`tthostkit/update_key.py`). 업데이트를 설치하기 전에 앱은 목록의 서명을 확인하고,
이어서 다운로드한 파일을 목록과 대조하며, 둘 중 하나라도 실패하면 아무것도 설치하지 않습니다.

버전 2.2.0부터 Mac 파일의 체크섬 목록(`SHA256SUMS-mac-*.txt`)도
같은 방식으로 서명되며, 서명은 그 옆에 있습니다. 이 서명을 대신 확인해 주는 것은 없습니다.
Mac 다운로드를 직접 확인하려는 사람을 위한 것입니다.

이것이 다루지 못하는 것: 사람이 직접 내려받은 설치 프로그램, Windows와 Mac 설치 명령줄(체크섬만 확인합니다), 그리고 git 복제본입니다.
저장소 자체를 장악한
사람에 대해서도 보호하지 못합니다.

## 릴리스 빌드 방식

1. 버전 태그(예: `v2.0.4`)를 저장소에 푸시합니다.
2. GitHub Actions가 GitHub가 제공하는 Windows 러너에서 [`build-installer.yml`](https://github.com/tthostkit/tthostkit/blob/main/.github/workflows/build-installer.yml)을
   실행합니다. 개인 컴퓨터에서는 아무것도 빌드하지 않습니다.
3. 빌드는 git이 추적하는 파일을 압축하고 설치 프로그램을 컴파일합니다. 이어서 결과물을
   임시 폴더에 설치하고, 거기서 앱의 테스트를 실행한 뒤 제거합니다.
4. 승인 후에는 같은 실행이 설치 프로그램을 SignPath로 보냅니다. 서명 요청은
   릴리스마다 수동으로 승인되며, SignPath는 파일이
   이 저장소의 이 빌드에서 나왔는지 확인합니다.
5. 같은 실행이 설치 프로그램, zip, 그 SHA-256 체크섬, 그 목록의 서명, 설치 스크립트를
   해당 태그의 GitHub 릴리스 초안에 첨부합니다. 사람이 하는 단계는 그 초안을 읽고 게시하는 것 하나뿐이며,
   파일을 손으로 다시 내려받아 올리지 않습니다.

## 팀 역할

| 역할 | 담당 |
|---|---|
| 커미터와 검토자 | [TTHostKit 조직의 소유자](https://github.com/orgs/TTHostKit/people?query=role%3Aowner) |
| 승인자 | [TTHostKit 조직의 소유자](https://github.com/orgs/TTHostKit/people?query=role%3Aowner) |

프로젝트의 관리자는 KIT([@kit.surii](https://www.tiktok.com/@kit.surii)) 한 명이며, 코드를 작성하고,
다른 사람의 기여는 병합하기 전에 모두 검토하고, 서명 요청을 각각 승인합니다.
접근 권한이 있는 모든 사람은 GitHub와 SignPath에서 다단계 인증으로 로그인합니다.

## 개인정보 보호 정책

TT HostKit에는 계정도 자체 서버도 없으며, 텔레메트리, 분석, 충돌 보고서를 누구에게도
보내지 않습니다. 저장하는 내용은 사용자의 PC에 남습니다.

앱은 작업을 하기 위해 다음에만 연결하며, 그 밖에는 어디에도 연결하지 않습니다.

- **TikTok**: 사용자가 추가한 계정을 확인하고, 라이브를 재생하고 녹화하고, 라이브 채팅을 읽기 위해서입니다.
- **서명 서비스(Euler Stream)**: 오픈 소스 TikTokLive 라이브러리가
  라이브 채팅 연결을 열 때 사용합니다. 연결하려는 라이브의 사용자 이름을 받습니다.
- **GitHub**: 새 버전이 있는지 보기 위해 기본적으로 하루에 한 번 연결하며, Settings → Updates에서
  끌 수 있습니다. Python 패키지 인덱스(PyPI)도 마찬가지로, 앱이 스스로 업데이트할 때와
  다운로드 도구를 최신으로 유지하기 위해 기본적으로 하루에 한 번 연결하며, 같은 곳에서 끌 수 있습니다.
- **ntfy.sh**: 사용자가 휴대폰 알림을 켠 경우에만 연결합니다. 기본값은 꺼짐입니다.
- **Discord 또는 Telegram**: 사용자가 자신의 webhook이나
  봇으로 팀 알림을 설정한 경우에만 연결합니다. 기본값은 꺼짐이며, 선택한 알림의 텍스트만 전송됩니다.

휴대폰 앱도 기본값은 꺼짐이며, 사용자의 PC가 사용자 자신의 네트워크에 있는 기기에 제공하고
인터넷으로는 아무것도 보내지 않습니다.

전체 내용은 [개인정보 보호 페이지](https://tthostkit.github.io/privacy.html)에 있으며,
설치 프로그램은 무엇이든 설치하기 전에 그 페이지로 연결합니다.

## 설치와 제거

설치 프로그램은 작업을 시작하기 전에 무엇을 추가할지(바로 가기와 Windows 시작 시 실행, 각각 별도의 체크 상자) 알려 주고,
관리자 권한이 필요 없으며, Windows Settings → Apps에
제거 프로그램을 등록합니다. 제거해도 사용자의 녹화, 데이터, 설정은 남습니다.

## 문제 신고

이 프로젝트용으로 서명된 파일이 SignPath의 규칙을 어긴다고 생각되면
support@signpath.io로 알려 주세요. 그 밖의 경우에는 [이슈를 열어 주세요](https://github.com/tthostkit/tthostkit/issues).
