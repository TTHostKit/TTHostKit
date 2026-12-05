# Patakaran sa code signing

**Status: hindi pa nilalagdaan para sa Windows ang installer.** Naghahanda ang TT HostKit na mag-apply
sa SignPath Foundation para sa libreng code signing ng mga open-source na proyekto. Hanggang hindi ito tinatanggap,
hindi nilalagdaan ang `TTHostKit-Setup.exe`, ipinapakita ng Windows ang babalang "Windows protected your PC", at
bawat release ay naglalathala ng SHA-256 checksum para masuri ang isang download.

**Nilalagdaan ang kopya mula sa Microsoft Store.** Mula sa bersyon 2.2.4, bawat release ay gumagawa rin ng Microsoft Store package (MSIX) mula sa parehong source. Nilalagdaan ng Store ang package na iyon, kaya ang kopyang na-install mula sa Store ay bumubukas nang walang babala. Hindi nagbago ang installer sa GitHub at hindi pa rin ito nilalagdaan.

Hiwalay dito, mula sa bersyon 2.2.0, sinusuri ng app ang sarili nitong mga update: nilalagdaan ang listahan ng checksum ng release
gamit ang susing pag-aari ng proyektong ito, at tinatanggihan ng app ang update na ang listahan ay hindi
nilagdaan nito. Hindi iyon Windows code-signing certificate at hindi nito inaalis ang babala.
Tingnan ang [Ang sariling update key ng proyekto](#the-projects-own-update-key).

Kapag tinanggap na ang proyekto, magkakaroon ang mga release ng pahayag na ito:

> Free code signing provided by SignPath.io, certificate by SignPath Foundation

Ang certificate ay pag-aari ng SignPath Foundation, kaya ipapakita ng Windows ang **SignPath Foundation**
bilang publisher ng installer.

## Ano ang nilalagdaan

Ang `TTHostKit-Setup.exe` lang, ang installer, na ginawa mula sa source sa
[tthostkit/tthostkit](https://github.com/tthostkit/tthostkit). Naglalaman ito ng sariling
mga file ng proyektong ito at walang galing sa iba; ang buong listahan ay nasa
[third-party notices](https://github.com/tthostkit/tthostkit/blob/main/THIRD-PARTY-NOTICES.md).

## Ang sariling update key ng proyekto

Ang `SHA256SUMS.txt`, ang listahan ng checksum para sa mga Windows file ng isang release, ay nilalagdaan sa build
gamit ang Ed25519 key. Inilalathala ang lagda sa tabi nito bilang `SHA256SUMS.txt.sig`. Ang pribadong
kalahati ay lihim ng GitHub repository, ginagamit lang ng build; ang pampublikong kalahati ay nasa app
(`tthostkit/update_key.py`). Bago mag-install ng update, sinusuri ng app ang lagda sa
listahan, tapos ang download laban sa listahan, at walang ini-install kung pumalya ang alinman.

Mula sa bersyon 2.2.0, ang listahan ng checksum ng mga Mac file (`SHA256SUMS-mac-*.txt`) ay nilalagdaan
sa parehong paraan, kasama ang lagda nito sa tabi. Walang sumusuri ng lagdang iyon para sa iyo: naroon ito para
sa sinumang gustong suriin ang Mac download nang mano-mano.

Ang hindi nito sakop: ang installer na dinownload ng tao nang mano-mano, ang mga install line ng Windows at Mac
(checksum lang ang sinusuri nila), at ang git clone. Hindi rin ito makakaprotekta laban sa sinumang
nakakuha na ng mismong repository.

## Paano ginagawa ang isang release

1. Nagpu-push ng version tag (halimbawa `v2.0.4`) sa repository.
2. Pinapatakbo ng GitHub Actions ang [`build-installer.yml`](https://github.com/tthostkit/tthostkit/blob/main/.github/workflows/build-installer.yml)
   sa Windows runner na hino-host ng GitHub. Walang binubuo sa personal na computer.
3. Ini-zip ng build ang mga file na sinusubaybayan ng git at kino-compile ang installer. Pagkatapos ay ini-install nito ang resulta
   sa scratch folder, pinapatakbo roon ang mga test ng app at ina-uninstall ito.
4. Pagkatapos ng pagtanggap, ipapadala ng parehong run ang installer sa SignPath. Mano-manong
   inaaprubahan ang bawat signing request para sa bawat release, at sinusuri ng SignPath na galing ang file sa build na ito ng
   repository na ito.
5. Ikinakabit ng parehong run ang installer, ang zip, ang mga SHA-256 checksum nila, ang lagda ng
   listahang iyon at ang mga install script sa draft na GitHub release para sa tag. Ang tanging hakbang na ginagawa ng tao ay ang pagbasa sa draft na iyon at ang paglalathala nito;
   walang file na dinadownload at ina-upload muli nang mano-mano.

## Mga papel sa team

| Papel | Sino |
|---|---|
| Mga committer at reviewer | [Mga may-ari ng TTHostKit organisation](https://github.com/orgs/TTHostKit/people?query=role%3Aowner) |
| Mga approver | [Mga may-ari ng TTHostKit organisation](https://github.com/orgs/TTHostKit/people?query=role%3Aowner) |

May isang maintainer ang proyekto, si KIT ([@kit.surii](https://www.tiktok.com/@kit.surii)), na nagsusulat
ng code, nagsusuri sa bawat kontribusyon ng iba bago ito i-merge, at nag-aaprubang
bawat signing request. Ang lahat ng may access ay gumagamit ng multi-factor sign-in sa GitHub at sa SignPath.

## Patakaran sa privacy

Walang account at walang sariling server ang TT HostKit, at wala itong ipinapadalang telemetry, analytics o crash
report sa kahit sino. Ang sine-save nito ay nananatili sa PC ng user.

Para magawa ang trabaho nito, kumokonekta ito sa mga sumusunod, at wala nang iba:

- **TikTok**, para i-check ang mga account na idinagdag ng user, magpatugtog at mag-record ng mga live, at magbasa ng live chat.
- **Isang signing service (Euler Stream)** na ginagamit ng open-source na TikTokLive library para buksan ang
  koneksyon ng live chat. Tumatanggap ito ng username ng live na kinokonektahan.
- **GitHub**, isang beses sa isang araw bilang default, para tingnan kung may mas bagong bersyon; puwede itong i-off
  sa Settings → Updates. Pati ang Python package index (PyPI): kapag ina-update ng app ang sarili nito, at
  isang beses sa isang araw bilang default para panatilihing napapanahon ang mga download tool, na puwedeng i-off sa parehong lugar.
- **ntfy.sh**, kung bubuksan lang ng user ang mga phone notification. Naka-off ito bilang default.
- **Discord o Telegram**, kung magse-set up lang ang user ng mga alerto para sa team gamit ang sariling webhook o
  bot. Naka-off ito bilang default, at text lang ng mga piniling alerto ang ipinapadala.

Ang phone app, na naka-off din bilang default, ay inihahain ng sariling PC ng user sa mga device sa sariling
network ng user at walang ipinapadala sa internet.

Ang buong pahayag ay nasa [privacy page](https://tthostkit.github.io/privacy.html), at
ang installer ay nagli-link dito bago may ma-install.

## Pag-install at pag-alis

Sinasabi ng installer kung ano ang idaragdag nito (mga shortcut, at pagsisimula kasama ng Windows, bawat isa ay may sariling
tick box) bago ito gumawa ng anuman, hindi nangangailangan ng administrator rights, at nagrerehistro ng uninstaller
sa Windows Settings → Apps. Pinananatili ng pag-uninstall ang mga recording, data at setting ng user.

## Pag-uulat ng problema

Kung naniniwala kang may nilagdaang file para sa proyektong ito na lumalabag sa mga patakaran ng SignPath, sumulat sa
support@signpath.io. Para sa anumang iba pa, [magbukas ng issue](https://github.com/tthostkit/tthostkit/issues).
