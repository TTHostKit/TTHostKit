# Référence des réglages

Chaque réglage se trouve sur la page **Settings** et s'enregistre dès que vous le modifiez. Cette page est générée à partir de `tthostkit/settings_schema.py`.

Les réglages **par compte** peuvent être remplacés pour un seul compte sous **Accounts → Overrides**. **Redémarrage** signifie que le changement s'applique après le redémarrage de l'application.

## General

| Réglage | Par défaut | Notes |
|---|---|---|
| Language | auto | La langue de l'application. Le bouton English à côté ramène toujours à l'anglais. |
| Theme | Dark | Couleurs sombres ou claires. 'Follow Windows' reprend votre réglage Windows. |
| Sidebar | Pinned open | Pinned garde le menu ouvert. Auto-hide le réduit à des icônes et l'ouvre quand vous le pointez. |
| Sidebar side | Follow the language | Place le menu à gauche ou à droite. 'Follow the language' le met à droite pour l'arabe et l'ourdou, à gauche sinon. |
| Back and Forward bar | On | Montre d'où vous venez, avec Back et Forward en haut à droite. Alt+Gauche, Alt+Droite et les boutons latéraux de la souris fonctionnent aussi. |
| Start with Windows | On | Ouvre TT HostKit automatiquement quand vous vous connectez à Windows, pour ne jamais manquer un live. |
| Start minimised to tray | On | Quand elle démarre avec Windows, elle attend discrètement dans la zone de notification au lieu d'ouvrir une fenêtre. |
| Close button hides to tray | Off | On : la croix masque la fenêtre dans la zone de notification et continue la surveillance. Off : la croix ferme complètement l'application. |
| Ask before quitting | Off | Demande « Êtes-vous sûr ? » avant de quitter, pour ne pas arrêter la surveillance par accident. |
| Log level | Info | Le niveau de détail de la page Logs. Laissez Info sauf si vous signalez un problème. |
| Browse | On | Affiche Browse dans le menu. Désactivez si vous ne regardez jamais TikTok dans l'application ; rien n'est supprimé. |
| Analytics | On | Affiche Analytics dans le menu. Désactivez si vous ne faites qu'enregistrer des lives ; rien n'est supprimé. |
| Search | On | Affiche Search dans le menu. Désactivez si vous ne cherchez jamais dans les chats et les personnes ; rien n'est supprimé. |
| Activity | On | Affiche Activity dans le menu. Désactivez si vous ne lisez pas la liste des événements ; ils restent conservés. |
| Recordings | On | Affiche Recordings dans le menu. Désactivez si vous n'enregistrez pas de lives ; les fichiers déjà sauvegardés restent. |
| Live co-pilot | On | Affiche les boutons Co-pilot dans Analytics et dans le lecteur de live. Désactivez si vous ne faites jamais de live vous-même ; rien n'est supprimé. |

## Monitoring

| Réglage | Par défaut | Notes |
|---|---|---|
| Profile check interval | 900 s | Fréquence de vérification du profil de chaque personne : nouveaux abonnés, changements de nom, de bio et de photo. _(par compte)_ |
| Posts check interval | 1200 s | Fréquence de recherche des nouvelles vidéos et publications photo. _(par compte)_ |
| Stories check interval | 1800 s | Fréquence de recherche des nouvelles stories. Les stories disparaissent après 24 heures, donc toutes les 30 minutes suffisent. _(par compte)_ |
| Follower / following list interval | 86400 s | Fréquence de relecture des listes d'abonnés et d'abonnements. Elles sont volumineuses, donc une fois par jour est raisonnable. _(par compte)_ |
| Live check interval | 60 s | Fréquence de vérification pour savoir si quelqu'un est en live. Plus court donne des alertes plus rapides mais plus de trafic. _(par compte)_ |
| Check more often near usual live times | On | Autour de l'heure où un compte passe habituellement en live, les vérifications sont deux fois plus fréquentes (jamais sous 30 secondes). _(par compte)_ |
| Jitter | 20 % | Ajoute un peu de hasard à chaque heure de vérification pour que l'application se comporte moins comme un robot. |
| Stagger between accounts | 8 s | Étale les premières vérifications au démarrage de l'application, au lieu de vérifier tout le monde en même temps. |
| Concurrent requests | 3 | Nombre de vérifications pouvant s'exécuter en même temps. Plus bas ménage davantage votre connexion. |
| Request timeout | 30 s | Combien de temps attendre la réponse de TikTok avant d'abandonner cette vérification. |
| Backoff base | 60 s | Après une vérification échouée, attendre ce délai avant de réessayer. L'attente double à chaque échec. |
| Backoff ceiling | 600 s | L'attente maximale entre deux nouvelles tentatives quand quelque chose échoue sans cesse. |
| Alert after consecutive failures | 5 | Vous prévient quand un compte a échoué à ce nombre de vérifications d'affilée. |
| Follower milestone step | 1000 | Alerte quand les abonnés passent un chiffre rond, par exemple tous les 1 000. Mettez 0 pour désactiver. _(par compte)_ |
| Minimum gap between history points | 600 s | Fréquence d'enregistrement d'un point sur le graphique des abonnés quand rien n'a changé. Les changements sont toujours enregistrés. |

## Live

| Réglage | Par défaut | Notes |
|---|---|---|
| Auto-connect to live chat | On | Quand quelqu'un passe en live, rejoint discrètement le chat (sans connexion) pour enregistrer commentaires, cadeaux et invités. _(par compte)_ |
| Auto-open live viewer | Off | Ouvre automatiquement la fenêtre du lecteur de live dès que quelqu'un passe en live. _(par compte)_ |
| Auto-record lives | Off | Enregistre automatiquement chaque live dans un fichier vidéo sur votre PC. _(par compte)_ |
| Viewer starts muted | On | Le lecteur de live s'ouvre sans le son. Cliquez sur le haut-parleur pour le remettre. |
| Viewer volume | 60 % | Volume de départ du lecteur de live. |
| Stream quality | Best available | Qualité vidéo pour regarder et enregistrer. Plus bas utilise moins d'Internet et d'espace disque. |
| Save chat logs | On | Garde une copie du chat, des cadeaux et des invités de chaque live pour les relire plus tard. _(par compte)_ |
| Log viewer joins | Off | Enregistre aussi toutes les personnes qui entrent dans le live. Utile pour repérer des gens, mais les journaux deviennent bien plus gros. |
| Chat lines kept in viewer | 2000 | Nombre de messages du chat que le lecteur garde à l'écran. Les plus anciens défilent et disparaissent. |
| Reconnect attempts | 5 | Si la connexion au live tombe alors que la personne est toujours en live, tente de se reconnecter ce nombre de fois. |
| End-of-live grace | 90 s | Après la chute de la connexion, attend ce délai avant de décider que le live est vraiment terminé. |
| Chat keywords to alert on | auto | Mots ou noms à guetter dans les chats de live, séparés par des virgules. Vous recevez une alerte quand l'un est dit. _(par compte)_ |
| Keyword alert cooldown | 120 s | Après une alerte de mot-clé, reste silencieux sur le même mot dans le même live pendant ce délai. |
| ffmpeg | auto | L'outil gratuit qui enregistre les lives. Laissez vide et l'application le trouve pour vous. |
| Recordings to keep per account | 0 recordings | Seuls les enregistrements les plus récents de chaque compte sont gardés ; les plus anciens vont à la Corbeille. 0 garde tout. _(par compte)_ |
| Make recordings smaller | Off: keep as recorded | Une fois le live terminé, encode à nouveau l'enregistrement pour qu'il prenne moins de place. Utilise le processeur du PC pendant un moment. _(par compte)_ |
| Custom: quality number | 29 | Pour Custom. 18 est presque comme enregistré, 40 est très petit et flou. 26 à 32 convient à la plupart des lives. _(par compte)_ |
| Custom: picture size | Keep the size | Pour Custom. Réduit l'image elle-même, ce qui économise le plus d'espace. _(par compte)_ |
| Encode with | H.265: smallest | H.265 donne le plus petit fichier. H.264 est plus gros mais se lit partout, y compris sur les vieux téléphones et les éditeurs. |
| Recording format | MP4 (remux after) | Type de fichier des enregistrements. MP4 se lit partout. TS est le fichier brut et le plus sûr si le PC plante. |
| Maximum recording length | 6.0 h | Arrête un enregistrement après cette durée, pour qu'un live oublié ne remplisse pas votre disque. _(par compte)_ |
| Stop recording below free space | 5.0 GB | Arrête l'enregistrement si votre disque approche de ce niveau de remplissage. |
| Warn when free space is below | 10.0 GB | Le statut d'enregistrement avertit quand le disque des enregistrements a moins d'espace libre que cela, avant que l'enregistrement doive s'arrêter. |

## Guests & audience

| Réglage | Par défaut | Notes |
|---|---|---|
| Detect guests in watched rooms | On | Montre qui rejoint l'hôte à l'écran dans les lives multi-invités. _(par compte)_ |
| Alert on every guest | Off | Alerte pour chaque invité. Off : alerte seulement quand quelqu'un que vous surveillez rejoint en tant qu'invité. |
| Resolve guest names | On | Donne un nom aux invités en les rapprochant des personnes vues dans le chat ou dans des lives précédents. |
| Audience spotting | On | Guette dans les chats de live les personnes qui comptent pour vous et vous prévient quand elles apparaissent. |
| Spot watched accounts in audiences | On | Repère aussi les comptes de votre liste Accounts quand ils apparaissent dans le live de quelqu'un d'autre. |
| Extra people to spot | auto | Autres @usernames à guetter dans les lives, séparés par des virgules. Vous n'avez pas besoin de les surveiller. |
| Spot alert cooldown per person/room | 1800 s | Après avoir repéré quelqu'un, attend ce délai avant de vous alerter de nouveau à son sujet dans le même live. |

## Followers & following

| Réglage | Par défaut | Notes |
|---|---|---|
| Cache follower and following lists | On | Garde une copie de qui suit chaque compte et de qui il suit, pour pouvoir chercher et voir les changements. _(par compte)_ |
| Cache followers | On | Inclut la liste des personnes qui le suivent. _(par compte)_ |
| Cache following | On | Inclut la liste des personnes qu'il suit. _(par compte)_ |
| Most people kept per list | 20000 | Arrête la lecture d'une liste après ce nombre de personnes. Les très grandes listes demandent beaucoup de temps et de requêtes. _(par compte)_ |
| Pause between pages | 1.5 s | Courte pause entre chaque page d'une liste, pour ne pas solliciter TikTok trop vite. |

## Insights & clips

| Réglage | Par défaut | Notes |
|---|---|---|
| Value of one diamond | 0.005 | Environ ce que rapporte un diamant de cadeau, utilisé pour l'estimation des gains. Les paiements réels varient. _(par compte)_ |
| Currency symbol | $ | Le symbole monétaire affiché à côté des estimations de gains. _(par compte)_ |
| Clip lead-in | 15 s | Quantité de vidéo gardée avant un temps fort quand vous créez un clip. |
| Clip lead-out | 20 s | Quantité de vidéo gardée après un temps fort quand vous créez un clip. |
| Clip export | Instant, lossless | Instant est rapide et garde toute la qualité mais peut commencer une seconde trop tôt. Frame-accurate est exact mais plus lent. |
| Chat subtitle display time | 4.0 s | Combien de temps chaque message du chat reste à l'écran dans les sous-titres de chat exportés. |
| Gone quiet after | 3 lives | Un top donateur est signalé comme « gone quiet » après avoir manqué ce nombre de vos lives d'affilée. |
| Follower attribution window | 172800 s | Un abonné gagné ou perdu est attribué au dernier live ou à la dernière publication dans ce délai qui précède. |
| Highlight reel length | 60 s | La durée approximative du montage automatique des temps forts. |
| Captions on reel moments | On | Affiche une courte légende sur chaque moment du montage, par exemple 'Gift burst'. |
| Vertical reel (9:16) | On | Rend le montage vertical (9:16) pour TikTok, Reels et Shorts. Off garde la forme de l'enregistrement. |

## Goals & reports

| Réglage | Par défaut | Notes |
|---|---|---|
| Monthly diamond goal | 0 | Analytics montre votre rythme par rapport à lui. 0 = pas d'objectif. Chaque compte peut avoir le sien. _(par compte)_ |
| Monthly follower goal | 0 | Nouveaux abonnés à gagner en un mois. 0 = pas d'objectif. Chaque compte peut avoir le sien. _(par compte)_ |
| Make a monthly report | On | Au début de chaque mois, un rapport d'une page sur le mois précédent est enregistré pour chaque hôte qui a fait un live. |
| Tell me about unusual lives | On | Après un live : un record, un top donateur de retour après une pause, ou un live très en dessous de votre habitude. |
| Raise the live goal when it is reached | Off | L'objectif du co-pilot augmente du pas ci-dessous à chaque fois que vous l'atteignez. _(par compte)_ |
| Raise it by | 25 % | De combien l'objectif suivant est plus haut. _(par compte)_ |
| Never raise it past | 0 | 0 = pas de limite. _(par compte)_ |
| Show take-home money | Off | Ajoute ce qu'il vous reste après la part de la plateforme et les frais de votre agence, à côté de la valeur estimée. _(par compte)_ |
| Platform's share | 0.0 % | La part de la valeur d'un diamant que garde la plateforme. 0 si la valeur de votre diamant est déjà ce que vous recevez. _(par compte)_ |
| Agency's fee | 0.0 % | Prélevés sur ce qui reste après la part de la plateforme. _(par compte)_ |
| Show the forecast | On | Une estimation des diamants pour les heures que vous prévoyez, dans Analytics → Overview. |
| Hours I plan to go live | 10.0 h | La prévision porte sur ce nombre d'heures. _(par compte)_ |
| Base it on my last | 12 lives | Combien de lives récents l'estimation utilise. |
| Ideal length: lives needed | 2 lives | Un moment d'un live n'est jugé qu'à partir du moment où au moins ce nombre de lives ont duré aussi longtemps. |
| Ideal length: tailing off means | 40 % | Le rythme a faibli quand il reste sous cette part de votre meilleur moment. |
| Hosts side by side: measures | auto | Laissez vide pour tout. Choisissez parmi : lives, hours, diamonds, value, rate, gifters, peak, viewers, comments, follows. |
| Rival to compare with | auto | Le @username d'un autre hôte surveillé par cette application. Vide = l'hôte surveillé avec qui vous partagez le plus de spectateurs. _(par compte)_ |
| Posts: a live counts as following if within | 24 h | Heures entre une publication et le début du live suivant. |
| Posts: compare with my last | 10 lives | Votre habitude est le rythme médian de ce nombre de lives précédents. |
| Posts: a gap needs at least | 2 posts | Un écart entre publier et passer en live n'est dit meilleur qu'avec au moins ce nombre de publications. |
| Posts: your usual needs at least | 5 posts | Une publication n'est dite au-dessus ou en dessous de votre habitude que si au moins ce nombre d'autres publications ont une mesure au même âge. |
| Posts: a best day or hour needs at least | 3 posts | Un jour ou une heure n'est nommé meilleur moment pour publier que s'il compte au moins ce nombre de publications. |
| Posts: taking off means | 3.0 times usual | Une publication récente décolle quand ses vues atteignent ce multiple de l'habitude du compte au même âge. Plus bas alerte plus souvent. _(par compte)_ |
| Best times: diamonds per viewer hour | On | Ajoute cette mesure à la carte de chaleur Best times. |
| Message for a supporter gone quiet | Hi {name}, we have missed you in {host}'s lives. Hope to see you again soon! | Copié dans le presse-papiers pour que vous l'envoyiez vous-même. Vous pouvez utiliser {name}, {username}, {host} et {days}. _(par compte)_ |

## Live helpers

| Réglage | Par défaut | Notes |
|---|---|---|
| Warn when the room is emptying | On | Le co-pilot avertit quand les spectateurs ou le chat chutent vite. |
| Warn at a fall of | 30 % | Quelle baisse des spectateurs ou du chat compte comme une chute. |
| Measured over | 120 s | La durée sur laquelle la baisse est mesurée. |
| Then stay quiet for | 300 s | Pour qu'un creux n'avertisse pas encore et encore. |
| Watch | Viewers and chat | Surveiller le nombre de spectateurs, le rythme du chat, ou les deux. |
| Tell me when a top supporter arrives | On | Affiché dans le co-pilot quand quelqu'un des segments ci-dessous rejoint votre live. |
| Which supporters | Whale, Regular | Segments d'Analytics → Gifters : Whale, Regular, New, Lapsed, One-time, Occasional. |
| Sound | No sound | Un son quand un top donateur arrive, joué sur ce PC. |
| Show the battle gap | On | Sous la barre de battle : l'écart, la vitesse à laquelle chaque côté marque, et ce qu'il vous faut pour égaliser. |
| Highlight the last | 30 s | Les dernières secondes d'une battle sont mises en évidence. |
| Scoring rate measured over | 30 s | Les rythmes de score sous la barre de battle sont calculés en moyenne sur cette durée. |
| Hide repeated messages | On | Un message répété trop souvent est écarté des listes du co-pilot. |
| Repeated at least | 3 times | Combien de fois le même message doit apparaître avant d'être masqué. |
| Within | 60 s | Les répétitions doivent se produire dans ce délai. |
| My warn words | auto | Votre propre liste. Le co-pilot signale un commentaire qui en contient un. Il ne dit rien sur les règles de TikTok. |
| Moderator view | Off | Le co-pilot sans chiffres d'argent, pour quelqu'un qui aide dans le salon. |
| Panels to show | alerts, questions, returning, first, goal | Parmi : alerts, questions, returning, first, goal. |
| Digest after every live | On | Temps forts, plus grosses chutes, nouveaux top donateurs et quelques suggestions, enregistrés à la fin d'un live. |
| Top moments to list | 5 | Combien des meilleurs moments du live le résumé liste. |
| Drop-offs to list | 3 | Combien des plus grosses chutes de spectateurs le résumé liste. |
| A drop-off is a fall of | 20 % | Des spectateurs qui baissent de cette part d'une minute à la suivante. |
| Top gifters to check for new faces | 5 | Le résumé nomme toute personne nouvelle parmi ce nombre de top donateurs. |
| Overlays for OBS | Off | Sert cinq pages source navigateur sur ce PC seulement : barre d'objectif, classement des donateurs, cadeaux récents, résultats de sondage et gagnant de tirage au sort. _(redémarrage)_ |
| Port | 8765 | Les pages sont à http://127.0.0.1:<port>/ sur ce PC. _(redémarrage)_ |
| Leaderboard rows | 5 | Combien de donateurs l'overlay du classement affiche. |
| Recent gifts shown | 6 | Combien des derniers cadeaux l'overlay des cadeaux récents affiche. |
| Gift-tier triggers | Off | Écrit une ligne dans Triggers/events.jsonl et sur le serveur d'overlay quand un cadeau atteint un palier, pour d'autres outils. |
| Tiers (diamonds) | 100, 1000, 5000 | Un cadeau déclenche le palier le plus haut qu'il atteint. |
| Remind me before a planned live | 15 min | Une alerte ce délai avant un créneau de votre planning de la semaine (co-pilot → Before you go live). 0 = pas de rappel. |
| Speak alerts during a live | Off | Tant que le co-pilot est ouvert pour un live, le PC dit à voix haute les événements choisis ci-dessous. Rien n'est envoyé au live lui-même. |
| Mute voice alerts for now | Off | Coupe la voix et les sons sans changer vos choix. Le bouton haut-parleur du co-pilot fait de même. |
| A gift arrives | Say it | Ce qui se passe quand un cadeau de la valeur ci-dessous ou plus arrive : son expéditeur et son nom sont dits, ou un court son est joué. |
| Only gifts worth at least | 100 diamonds | Les cadeaux plus petits restent silencieux, pour qu'un flot de roses ne couvre pas votre voix. |
| A top supporter arrives | Say it | Quand quelqu'un de vos segments choisis (Supporter arrives, ci-dessus) rejoint : « Maya is here », ou un court son. |
| A new follower | Nothing | Quand quelqu'un s'abonne pendant le live. Off par défaut : dans un live animé, cela fait beaucoup de paroles. |
| A question in chat | Nothing | Quand un commentaire se termine par un point d'interrogation, il est lu à voix haute. Off par défaut. |
| Voice volume | 80 % | Le volume de la voix. Les sons utilisent le volume de votre système. |
| Voice speed | 0 | 0 est la vitesse normale de la voix. Plus bas est plus lent, plus haut est plus rapide. |
| Voice | auto | Le nom d'une voix installée. Vide = la voix par défaut de votre système. Choisissez dans une liste dans les Voice alerts du co-pilot. |
| Pause between lines | 1.5 s | Silence laissé après chaque ligne dite, pour que les alertes ne se mélangent jamais. |
| Lines that may wait | 5 | Quand plus de lignes que cela attendent, la plus ancienne est abandonnée, pour qu'une rafale de cadeaux ne parle jamais pendant des minutes. |

## Live co-pilot

| Réglage | Par défaut | Notes |
|---|---|---|
| Goal | Diamonds | Ce que compte la barre de progression de la fenêtre du co-pilot pendant un live. |
| Goal target | 1000 | Le nombre que vous voulez atteindre en un live. 0 masque la barre d'objectif. |
| Question stays open for | 180 s | Combien de temps une question sans réponse reste dans le co-pilot avant de disparaître. |
| Window opacity | 92 % | Le degré de transparence de la fenêtre du co-pilot, pour pouvoir la garder au-dessus d'autres applications. |
| Text size | 13 px | Taille du texte dans la fenêtre du co-pilot. |
| Open when my account goes live | Off | Ouvre automatiquement le co-pilot quand le compte ci-dessous passe en live. |
| My account | auto | Votre propre @username. Le co-pilot traite ce compte comme l'hôte. |

## Weekly digest

| Réglage | Par défaut | Notes |
|---|---|---|
| Make a weekly digest | On | Une fois par semaine, crée un résumé d'une page sur la croissance, le meilleur live, les top donateurs et le meilleur moment. |
| Day | Monday | Le jour où le résumé hebdomadaire est créé. |
| Time | 09:00 | L'heure à laquelle le résumé hebdomadaire est créé. |
| Send headline to phone | On | Envoie aussi les chiffres principaux à votre téléphone, si les alertes téléphone sont activées. |
| Open the digest when it is ready | Off | Ouvre la page du résumé dans votre navigateur dès qu'il est créé. |

## Posts

| Réglage | Par défaut | Notes |
|---|---|---|
| Track posts | On | Guette les nouvelles vidéos et publications photo. _(par compte)_ |
| Auto-download new posts | On | Enregistre chaque nouvelle publication sur votre PC dès qu'elle apparaît. _(par compte)_ |
| Download existing posts at first check | Off | Enregistre aussi les publications qui existaient déjà quand vous avez ajouté le compte. _(par compte)_ |
| Track stories | On | Guette les nouvelles stories. _(par compte)_ |
| Auto-download stories | On | Enregistre les stories sur votre PC avant qu'elles disparaissent au bout de 24 heures. _(par compte)_ |
| Posts examined per check | 30 | Combien des dernières publications regarder à chaque vérification. 30 suffit sauf si quelqu'un publie beaucoup. |
| yt-dlp format | bv*+ba/b | Avancé : la qualité vidéo que choisit le téléchargeur. Laissez tel quel sauf si vous savez que vous devez le changer. |
| gallery-dl fallback for photo posts | On | Utilise un second outil de téléchargement pour les diaporamas photo quand le premier n'y arrive pas. |
| Download timeout | 600 s | Abandonne un téléchargement s'il dure plus longtemps que cela. |
| Download sub-folder | {handle} | Comment les téléchargements sont rangés dans des dossiers, par exemple un dossier par compte. |
| Latest posts shown for an account | 12 posts | Combien de publications l'Overview d'un compte montre au début. Plus en ajoute autant. Chaque compte peut avoir le sien. _(par compte)_ |
| Track post performance | On | Enregistre les vues et les likes de chaque publication récente au fil du temps, pour voir à quelle vitesse elle a grandi. _(par compte)_ |
| Sample views and likes every | 3600 s | Fréquence de relevé des vues et des likes. Ils sont lus pendant la vérification normale des publications. _(par compte)_ |
| Track each post for | 14 days | Les publications plus anciennes ne sont plus relevées. |

## Notifications

| Réglage | Par défaut | Notes |
|---|---|---|
| Alerts on | On | Off : pas de fenêtres contextuelles ni d'alertes téléphone. Chaque compte peut être désactivé séparément ; son activité est quand même enregistrée. _(par compte)_ |
| Windows toasts | On | Affiche des notifications contextuelles sur ce PC. |
| Toast sound | On | Joue un son avec chaque notification contextuelle. |
| Which sound | Windows default | Le son que joue une alerte. Chaque compte peut avoir le sien, pour savoir de qui il s'agit sans regarder. _(par compte)_ |
| My own sound file | auto | Un fichier .wav à jouer quand 'My own sound file' est choisi. Chaque compte peut avoir le sien. _(par compte)_ |
| ntfy push to phone | Off | Envoie les alertes à votre téléphone avec l'application gratuite ntfy. Scannez le code QR ci-dessus pour la configurer. |
| ntfy server | https://ntfy.sh | Le service ntfy à utiliser. Laissez ntfy.sh sauf si vous hébergez le vôtre. |
| ntfy topic | auto | Le nom de votre canal privé pour les alertes téléphone. Toute personne qui le connaît peut les lire, gardez-le secret. |
| ntfy access token | auto | Nécessaire seulement si vous hébergez votre propre serveur ntfy protégé par mot de passe. |
| Attach cover/avatar images | On | Ajoute la photo de profil ou la couverture de la vidéo aux alertes téléphone. |
| Discord alerts for a team | Off | Envoie les alertes cochées sous Events dans un canal Discord. Tout le monde dans ce canal peut les lire. |
| Discord webhook link | auto | Collez le lien du webhook depuis les réglages du canal (Integrations, Webhooks). Gardez-le privé : il permet à n'importe qui d'y publier. |
| Telegram alerts for a team | Off | Envoie les alertes cochées sous Events dans une discussion Telegram via votre propre bot. Tout le monde dans cette discussion peut les lire. |
| Telegram bot token | auto | Le token que BotFather vous a donné pour votre bot. Gardez-le privé : il permet à n'importe qui d'envoyer des messages en tant que le bot. |
| Telegram chat ID | auto | Le numéro de la discussion ou du groupe où le bot publie (celui d'un groupe commence par -), ou un @channelname public. |
| Do not disturb | Off | Coupe toutes les alertes. Tout est quand même enregistré dans Activity. |
| Quiet hours | Off | Active les heures calmes, par exemple la nuit. |
| Quiet from | 23:00 | Quand les heures calmes commencent. |
| Quiet until | 07:30 | Quand les heures calmes se terminent. |
| During quiet hours | Deliver silently | Ce qui se passe pendant les heures calmes : les alertes arrivent en silence, sont retenues, ou seuls les lives passent. |
| Toast 'Mute' button duration | 60 min | Combien de temps le bouton Mute d'une notification contextuelle coupe les alertes. |

### Per-event notifications

| Événement | Windows toast | Téléphone (ntfy) | Priorité ntfy |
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

| Réglage | Par défaut | Notes |
|---|---|---|
| Phone app | Off | Sert un TT HostKit à la taille d'un téléphone aux téléphones que vous jumelez en scannant un code. Seulement sur votre propre Wi-Fi ; désactivé par défaut. |
| Let the phone make changes | On | On : un téléphone jumelé peut mettre en pause, vérifier, enregistrer et ajouter des comptes. Off : il ne peut que regarder. Il ne peut jamais supprimer. |
| Port | 8787 | Le port sur lequel l'application téléphone est servie. Windows peut demander une fois de l'autoriser sur les réseaux privés : répondez oui. |
| Pairing key | auto | Le secret contenu dans le code de jumelage. Toute personne sur votre Wi-Fi qui l'a peut ouvrir l'application téléphone, gardez-le privé. |
| Show notes about viewers in the phone app | Off | On : les notes sur les spectateurs s'affichent dans l'application téléphone pour tous les jumelés. Off : elles ne sont que sur ce PC. |
| View-only people may write notes | Off | On : les personnes en lecture seule peuvent aussi écrire des notes sur les spectateurs et des notes de passation. Elles ne peuvent toujours rien changer d'autre. |

## Capture

| Réglage | Par défaut | Notes |
|---|---|---|
| Screenshot shortcut | Ctrl+Shift+S | Fonctionne dans toutes les fenêtres de l'application. Vide = pas de raccourci. |
| Copy each screenshot to the clipboard | On | Prête à coller dans un chat ou un éditeur. |
| Screenshots folder | auto | Vide = <data>/Screenshots. Un dossier par compte à l'intérieur. |
| Record shortcut | Ctrl+Shift+R | Démarre et arrête un enregistrement de la fenêtre au premier plan. Vide = pas de raccourci. |
| Record sound | On | Ce que le PC joue (le live ou le replay tel que vous l'entendez) est inclus dans l'enregistrement. |
| Recording shape | As the window | Une forme fixe place la fenêtre à l'intérieur de ce cadre. |
| Save the last | 30 s | Quelle durée d'un live le raccourci 'Save the last seconds' découpe dans l'enregistrement en cours. |
| Save the last seconds shortcut | Ctrl+Shift+L | Vide = pas de raccourci. |
| Card size | 9:16 vertical, 1080x1920 (TikTok, Reels, Shorts) | La forme des cartes de partage et des cartes animées. |
| Show the TikTok safe-zone guide | Off | Marque où se trouvent les boutons et la légende de TikTok, en mode présentation et sur les aperçus de cartes. Jamais dans un fichier enregistré. |
| Presentation mode shortcut | Ctrl+Shift+P | Vide = pas de raccourci. Esc quitte toujours le mode présentation. |
| Text size in presentation mode | 125 % | Un texte plus grand se lit mieux sur un téléphone. 100 % est la taille normale. |
| Stamp captures with the brand | On | Ajoute une fine bande avec la photo de l'hôte, son pseudo et votre crédit sous les captures d'écran, les images de panneaux et les enregistrements de cet hôte. _(par compte)_ |
| Brand colour | #7C6CFF | Une couleur au format #RRGGBB. Utilisée sur les cartes et le tampon. _(par compte)_ |
| Second brand colour | #22D3EE | Une couleur au format #RRGGBB. _(par compte)_ |
| Editor's credit | auto | Par exemple : Edit by @yourname. Affiché en petit sur les cartes et le tampon. _(par compte)_ |
| Hashtags for captions | #tiktoklive #live | Ajoutés à chaque légende rédigée. _(par compte)_ |

## TikTok account

| Réglage | Par défaut | Notes |
|---|---|---|
| Use my sign-in for checks | Off | Permet aux vérifications et aux téléchargements de voir ce que votre compte peut voir. Off est le plus sûr : TikTok peut limiter les comptes utilisés par des outils. |

## Network

| Réglage | Par défaut | Notes |
|---|---|---|
| Proxy | auto | Laissez vide si votre VPN couvre tout le PC. Ne le remplissez que si vous utilisez une application de proxy. _(redémarrage)_ |
| Browser impersonation | Chrome | Le navigateur que l'application imite quand elle parle à TikTok. Chrome fonctionne le mieux. |
| Pause checks while offline | On | Si TikTok est injoignable (par exemple le VPN est coupé), met les vérifications en pause au lieu d'accumuler les erreurs. |
| Offline retry | 20 s | Hors ligne, à quelle fréquence tester si TikTok est de nouveau joignable. |

## Storage

| Réglage | Par défaut | Notes |
|---|---|---|
| Data folder | auto | Dossier principal des données de l'application. Laissez vide pour l'emplacement Windows standard. _(redémarrage)_ |
| Downloads folder | auto | Où vont les publications et stories enregistrées. Laissez vide pour les garder dans le dossier de données. _(redémarrage)_ |
| Recordings folder | auto | Où vont les lives enregistrés. Choisissez un grand disque si vous enregistrez beaucoup. _(redémarrage)_ |
| Chat logs folder | auto | Où vont les chats de live enregistrés. _(redémarrage)_ |
| Keep logs for | 14 days | Les anciens fichiers journaux sont supprimés après ce nombre de jours. |
| Keep cache for | 30 days | Les fichiers temporaires (images, aperçus) sont effacés après ce nombre de jours. |
| Keep activity for | 365 days | Les entrées d'Activity plus anciennes que cela sont supprimées. |
| Clean up automatically | Off | Applique les règles ci-dessous tout seul plusieurs fois par jour. Off : rien ci-dessous n'est supprimé tant que vous ne nettoyez pas à la main. |
| Keep recordings for | 0 days | Les enregistrements plus anciens que cela vont à la Corbeille. 0 les garde pour toujours. |
| Most space for recordings | 0 GB | Quand les enregistrements prennent plus de place que cela, les plus anciens partent d'abord. 0 signifie pas de limite. |
| Keep saved posts for | 0 days | Les publications et stories enregistrées plus anciennes que cela vont à la Corbeille. 0 les garde pour toujours. |
| Keep chat and gifts of lives for | 0 days | Les lives plus anciens perdent leur chat et leurs cadeaux, et quittent donc Replay, Search et Insights. 0 les garde pour toujours. |
| Keep clips for | 0 days | Les clips et montages de temps forts plus anciens que cela vont à la Corbeille. 0 les garde pour toujours. |
| Keep exports for | 0 days | Les fichiers exportés plus anciens que cela vont à la Corbeille. 0 les garde pour toujours. |
| Keep screenshots and app recordings for | 0 days | Les captures d'écran, enregistrements de l'application et cartes plus anciens que cela vont à la Corbeille. 0 les garde pour toujours. |
| Keep follower history for | 0 days | Les points du graphique des abonnés plus anciens que cela sont supprimés. 0 garde tout l'historique. |
| Keep post view samples for | 0 days | Les relevés de vues des publications plus anciens que cela sont supprimés. 0 les garde tous. |
| Keep "no longer listed" followers for | 0 days | Les personnes qui ont quitté une liste d'abonnés sont oubliées après ce délai. 0 les garde pour toujours. |
| Keep remembered viewers for | 0 days | Les spectateurs non vus dans un live depuis ce délai sont oubliés. 0 les garde pour toujours. |

## Updates

| Réglage | Par défaut | Notes |
|---|---|---|
| Check GitHub for app updates | On | Vérifie une fois par jour s'il existe une version plus récente de TT HostKit. |
| Install app updates automatically | Off | Installe les nouvelles versions tout seul. Off : on vous demande d'abord. Elle ne se met jamais à jour pendant un enregistrement. |
| Include pre-releases | Off | Propose aussi des versions de test avant qu'elles soient terminées. Laissez Off pour la stabilité. |
| Auto-update tools | On | Garde les outils de téléchargement à jour. TikTok change souvent, cela maintient le fonctionnement. |
| Check every | 24 h | Fréquence de vérification des mises à jour. |
| Update yt-dlp | On | Garde le téléchargeur de vidéos à jour. |
| Update gallery-dl | On | Garde le téléchargeur de photos à jour. |
| Update TikTokLive | Within 7.x only | Garde l'outil de chat de live à jour. 'Within 7.x' évite les gros changements qui pourraient casser des fonctions. |
