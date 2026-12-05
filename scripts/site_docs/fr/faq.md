# FAQ : comment faire… ?

Des réponses courtes, regroupées selon ce que vous voulez faire. Chacune dit où cliquer.

Trois choses fonctionnent presque partout et valent la peine d'être apprises en premier :

1. **La flèche et les trois points** à la fin d'une ligne : la flèche l'ouvre, les points ouvrent son menu. Un clic droit ouvre le même menu.
2. **Ctrl+K** permet d'aller vers n'importe quel compte, spectateur, abonné, page ou action en tapant quelques lettres.
3. **Survolez** n'importe quel bouton ou réglage pour obtenir une info-bulle d'une ligne.

## Sommaire

1. [Installation et prise en main](#1-getting-set-up)
2. [Comptes](#2-accounts)
3. [Alertes](#3-alerts)
4. [Regarder un live](#4-watching-a-live)
5. [Enregistrement](#5-recording)
6. [Battles et jeux](#6-battles-and-games)
7. [Revoir un live passé](#7-replaying-a-past-live)
8. [Les personnes : donateurs, spectateurs et abonnés](#8-people-gifters-viewers-and-followers)
9. [Chiffres pour les animateurs](#9-numbers-for-hosts)
10. [Recherche](#10-searching)
11. [Publications et stories](#11-posts-and-stories)
12. [Clips, reels et exports](#12-clips-reels-and-exports)
13. [S'y retrouver](#13-getting-around)
14. [Stockage, nettoyage et confidentialité](#14-storage-clean-up-and-privacy)
15. [Mises à jour](#15-updates)
16. [Quand quelque chose ne va pas](#16-when-something-is-wrong)
17. [À propos de l'application](#17-about-the-app)
18. [Capturer et partager](#18-capturing-and-sharing)
19. [Statistiques et rapports](#19-analytics-and-reports)
20. [Aides pour le live et outils d'animateur](#20-live-helpers-and-host-tools)
21. [Travailler en équipe](#21-working-with-a-team)

---

## 1. Installation et prise en main

### Comment l'installer ?
Le plus simple : téléchargez [TTHostKit-Setup.exe](https://github.com/tthostkit/tthostkit/releases/latest/download/TTHostKit-Setup.exe), ouvrez-le et appuyez sur **Install**. Windows affiche un avertissement bleu parce que le fichier n'est pas signé avec un certificat payant : cliquez sur **More info**, puis sur **Run anyway**.

Ou collez ceci dans PowerShell et appuyez sur Entrée :

```powershell
irm https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.ps1 | iex
```

Cela installe l'application, place une icône sur le bureau et dans le menu Démarrer, et la lance. Voir [Premiers pas](getting-started.md).

### Puis-je l'utiliser sur un Mac ?
Oui, en **version bêta qui n'a pas encore été essayée sur un vrai Mac**. Elle est compilée et testée uniquement sur les machines Mac de GitHub, alors signalez ce que vous constatez. Ouvrez **Terminal**, collez cette ligne et appuyez sur Retour :

```sh
curl -fsSL https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.sh | sh
```

Elle place TT HostKit dans le dossier Applications de votre propre utilisateur, où Launchpad et Spotlight la trouvent. Elle ne demande aucun mot de passe et n'installe rien d'autre. Relancez la même ligne pour mettre à jour. Pour la supprimer, ajoutez ` -s -- --uninstall` à la fin de la ligne ; vos enregistrements, vos données et vos réglages sont conservés.

Ce qui change sur un Mac :

- Elle se trouve dans la **barre des menus** en haut de l'écran, et non dans une zone de notification.
- Les alertes ont un titre, un texte et un son, mais pas de boutons ni d'image, et le Mac les classe sous « Script Editor ». La première alerte peut vous demander d'autoriser les notifications.
- L'enregistrement demande **ffmpeg**, qui n'est pas installé pour vous. Avec Homebrew : `brew install ffmpeg`.
- Les enregistrements de l'application elle-même ne contiennent que le son des lecteurs de live, de replay et de publication.
- La première fois que vous enregistrez l'application, le Mac demande d'autoriser TT HostKit à enregistrer l'écran : autorisez-le dans Réglages Système → Confidentialité et sécurité → Enregistrement de l'écran, puis relancez l'enregistrement.
- Cette version est pour les Mac Intel. Un Mac Apple silicon l'exécute via Rosetta, qu'Apple propose d'installer.
- **Start with Windows** s'appelle **Start at login**.

### J'ai deux icônes « TT HostKit » sur mon bureau, ou l'icône ne fait rien. Pourquoi ?
Votre bureau est partagé entre vos PC par OneDrive. Une icône créée sur un PC pointe vers les fichiers de ce PC, donc elle ne fait rien sur l'autre. Depuis la version 2.0.6, l'installateur laisse l'icône de l'autre PC tranquille et donne à chaque PC la sienne, nommée **TT HostKit (nom du PC)**. Utilisez celle qui porte le nom de ce PC, ou l'entrée du menu Démarrer, qui n'est jamais partagée.

### Ai-je besoin d'un compte TikTok ?
Non. Tout fonctionne sur les pages publiques sans connexion. Se connecter est facultatif ; voir [Comment me connecter à TikTok ?](#how-do-i-sign-in-to-tiktok)

### Comment la lancer au démarrage de Windows ?
Settings → General → **Start with Windows**. **Start minimised to tray** décide si la fenêtre s'ouvre ou si l'application démarre discrètement dans la zone de notification. Cela fonctionne aussi dans la copie du Microsoft Store.

### Comment la garder active quand je ferme la fenêtre ?
Settings → General → **Close button hides to tray**. Si cette option est désactivée, fermer la fenêtre quitte l'application. Pour quitter depuis la zone de notification, faites un clic droit sur l'icône et choisissez **Quit**.

### Comment passer du mode sombre au mode clair ?
Cliquez sur **Light** ou **Dark** en bas de la barre latérale, ou choisissez Settings → General → **Theme**.

### Puis-je utiliser l'application dans ma langue ?
Oui, si c'est l'une des 26 : anglais, gujarati, népalais, arabe, bengali, chinois (simplifié), chinois (traditionnel), néerlandais, filipino, français, allemand, hindi, indonésien, italien, japonais, coréen, malais, polonais, portugais, russe, espagnol, thaï, turc, ukrainien, ourdou et vietnamien. Choisissez-la à l'un de ces trois endroits :

1. le premier écran de la configuration, au premier lancement de l'application ;
2. Settings → General → **Language** ;
3. clic droit sur l'icône de la zone de notification → **Language**.

L'application change aussitôt, sans redémarrage, et l'appli mobile suit. L'arabe et l'ourdou s'affichent de droite à gauche. Les dates, les nombres et les pluriels suivent la langue. Une fenêtre déjà ouverte seule, comme un replay ou le co-pilot, affiche la nouvelle langue quand vous la rouvrez. Voir [Langue](user-guide.md#language) dans le guide d'utilisation.

### Comment revenir à l'anglais ?
Appuyez sur le bouton marqué **English** à côté de la liste Language (Settings → General, ou le premier écran de la configuration). Il est toujours écrit en anglais, avec un globe dessus. Ou faites un clic droit sur l'icône de la zone de notification → **Language** → **English**, la première entrée.

### Une traduction est fausse. Comment la corriger ?
Les traductions ont été faites par machine et n'ont pas encore été relues par un locuteur natif de chaque langue ; les corrections sont donc les bienvenues. Deux façons :

1. [Ouvrez un ticket](https://github.com/tthostkit/tthostkit/issues) avec la langue, le texte tel que l'application l'affiche, où il se trouve et ce qu'il devrait dire.
2. Corrigez-la vous-même : chaque langue est un fichier, `tthostkit/locale/<code>.json`, où chaque texte anglais a sa traduction à côté. Corrigez le texte et ouvrez une pull request. [L'application dans d'autres langues](translating.md#8-translating-a-language) donne les étapes et les règles, comme garder chaque `{placeholder}` tel quel.

### Pourquoi certains textes restent-ils en anglais ?
Quelques éléments restent en anglais ou tels quels, volontairement :

1. **Le chat, les noms, les noms de cadeaux et les titres de live** sont affichés tels que TikTok les envoie. L'application ne traduit pas ce que les gens ont écrit, et vos propres notes restent comme vous les avez tapées.
2. **Quelques boutons du système lui-même**, comme Yes, No et Cancel, restent en anglais.
3. **Les mots-clés que vous tapez.** Quand un réglage vous demande de taper un mot-clé d'une liste qu'il affiche, le mot-clé est le mot anglais affiché : l'application ne comprend que ceux-là.
4. **Les noms** TT HostKit, TikTok, Discord, Telegram, ntfy et ffmpeg, ainsi que les noms de fichiers et de dossiers.
5. **Le site web, cette aide et l'installateur** sont en anglais uniquement.
6. **Les anciennes entrées.** Une alerte déjà dans Activity reste dans la langue où elle a été écrite.

Si une phrase entière de l'application elle-même est en anglais alors que le reste est traduit, c'est que cette traduction manque ou a été refusée parce qu'elle était défectueuse : [signalez-le](https://github.com/tthostkit/tthostkit/issues), s'il vous plaît.

### Comment masquer ou épingler la barre latérale ?
Cliquez sur l'épingle en haut de la barre latérale. Non épinglée, elle se réduit à des icônes et s'ouvre quand vous la survolez.

### Il y a trop de réglages. Lesquels comptent ?
Ouvrez Settings → **Essentials** : la vingtaine dont la plupart des gens ont besoin, sur une seule page. Tout le reste se trouve dans sa propre section sous **Advanced**. La zone de recherche examine chaque réglage et vous dit combien elle en a trouvé.

### Comment masquer les parties de l'application que je n'utilise jamais ?
Settings → Essentials → **Show these areas**. Désactivez Browse, Analytics, Search, Activity, Recordings ou le co-pilot du live et il quitte le menu. Rien n'est supprimé ; réactivez-le à tout moment.

### Comment revoir la configuration du premier lancement ?
Settings → Essentials → **Run setup again**, en bas de la page. Elle modifie les mêmes réglages que la page Settings.

### TikTok ne fonctionne pour moi qu'avec un VPN. Quelque chose à régler ?
Connectez le VPN et l'application l'utilise. Si vous utilisez un proxy à la place, saisissez-le dans Settings → Network → **Proxy**. Quand TikTok est injoignable, la barre latérale affiche **Offline** et les vérifications attendent au lieu d'échouer.

### Comment me connecter à TikTok ?
1. Allez dans Settings → **TikTok account** et appuyez sur **Sign in to TikTok**.
2. Connectez-vous sur la page propre à TikTok, qui s'ouvre dans l'application. L'application ne voit ni ne stocke jamais votre mot de passe.
3. Facultatif : activez **Use my sign-in for checks** pour que les téléchargements et les vérifications utilisent votre session.

Déconnectez-vous au même endroit.

---

## 2. Comptes

### Comment ne voir qu'un seul compte partout ?
Choisissez-le dans le sélecteur de compte en haut de n'importe quelle page, à côté de Back. Chaque page n'affiche alors que ce compte, jusqu'à ce que vous appuyiez sur le **✕** à côté du sélecteur ou que vous choisissiez **All accounts**. Les alertes arrivent toujours pour chaque compte. Voir [Un compte, ou tous](user-guide.md#one-account-or-all-of-them).

### Comment ajouter un compte à surveiller ?
1. Ouvrez **Accounts** et appuyez sur **Add account**.
2. Collez un @username ou un lien de profil. Vous pouvez en coller plusieurs à la fois.

Seuls les noms d'utilisateur et les liens de profil TikTok sont acceptés. Pendant que vous collez, la zone indique quels comptes elle va ajouter et quels morceaux ne sont pas un nom d'utilisateur. La première vérification est silencieuse : les publications existantes sont notées, pas annoncées.

### Comment garder un compte en haut de chaque liste ?
Ouvrez-le et appuyez sur **Pin**, ou faites un clic droit dessus → **Pin to the top of every list**. Les comptes épinglés passent en premier dans chaque liste de comptes. **Unpin** aux mêmes endroits.

### Comment ajouter quelqu'un que je vois dans une liste ?
Faites un clic droit sur la personne n'importe où (un donateur, un abonné, un invité, un nom du chat) et choisissez **Start watching this account**.

### Comment arrêter de surveiller un compte ?
1. Pour le mettre en pause, ouvrez le compte et désactivez **Monitoring**, ou faites un clic droit dessus et choisissez **Pause monitoring**.
*Modifié dans la 2.3.1 (5 décembre 2026) : la corbeille se trouve désormais sous **More** → **Stop watching and remove…** sur le compte.*

2. Pour le supprimer, ouvrez le compte et appuyez sur l'icône de corbeille. La boîte compte ses fichiers sauvegardés ; cochez **Also remove its library** et ils vont dans la Corbeille. Un dossier contenant des enregistrements marqués Keep for ever reste où il est.

### Comment vérifier un compte tout de suite ?
Ouvrez-le et appuyez sur **Check now**, ou faites un clic droit dessus et choisissez **Check now**. **F5** vérifie tous les comptes.

### Comment donner à un compte ses propres réglages ?
*Modifié dans la 2.3.1 (5 décembre 2026) : **Overrides** se trouve désormais sous **More** sur le compte, ici et dans les réponses ci-dessous.*

Ouvrez le compte et appuyez sur **Overrides**. Vous pouvez définir ses propres horaires de vérification, son enregistrement, ses téléchargements et ses alertes. Les réglages marqués **per account** sur la page Settings sont ceux que vous pouvez remplacer.

### Comment voir l'historique des abonnés d'un compte ?
Ouvrez le compte. L'onglet **Overview** contient le graphique des abonnés ; choisissez 24 heures, 7 jours, 30 jours ou tout.

### Pourquoi un compte affiche-t-il « Issue » ?
Ouvrez-le et lisez la ligne sous les boutons. Les causes habituelles sont un nom d'utilisateur erroné, un compte devenu privé ou supprimé, ou TikTok qui limite les vérifications pendant un moment. Voir [Quand quelque chose ne va pas](#16-when-something-is-wrong).

---

## 3. Alertes

### Comment désactiver les alertes pour un seul compte ?
Accounts → choisissez le compte → **Overrides** → **Notifications** → passez **Alerts on** sur Custom et désactivez-le. Ce compte apparaît toujours dans Activity ; il n'y a simplement plus de fenêtres contextuelles ni d'alertes sur téléphone.

### Comment donner à un compte son propre son d'alerte ?
Accounts → choisissez le compte → **Overrides** → **Notifications**. Passez **Which sound** sur Custom et choisissez un son Windows, **My own sound file** (un .wav que vous choisissez en dessous) ou **No sound**. **Hear its alert** en haut le joue. Le son pour tous les autres se trouve dans Settings → Notifications.

### Comment recevoir les alertes sur mon téléphone ?
1. Installez l'application gratuite **ntfy** depuis le Play Store ou l'App Store.
2. Dans Settings → **Notifications**, scannez le code QR avec votre téléphone et touchez Subscribe.
3. Activez **ntfy push to phone** et appuyez sur **Send test to phone**.

Si le test n'arrive pas, voir [Alertes sur téléphone : quand quelque chose ne va pas](phone.md#phone-alerts-when-something-is-wrong).

### Puis-je utiliser TT HostKit sur mon téléphone ?
Oui, sur votre Wi-Fi à la maison. Settings → **Phone app** → activez **Phone app**, puis pointez l'appareil photo de votre téléphone sur le code et ouvrez le lien. Le navigateur de votre téléphone montre qui est en live, chaque live sauvegardé avec son enregistrement et son chat, les donateurs et les statistiques, et peut lancer un enregistrement. Rien n'est installé et rien ne part sur Internet. Le guide pas à pas est [TT HostKit sur votre téléphone](phone.md#part-2-the-phone-app).

### L'appli mobile est-elle une application à part ? Puis-je l'ouvrir sur une tablette ou un autre ordinateur ?
C'est un complément de l'application sur votre PC, pas une application à part : le PC surveille et enregistre, et le complément l'affiche. C'est une page web que votre PC sert, donc n'importe quel navigateur récent de votre réseau domestique peut l'ouvrir. Une tablette scanne le code comme un téléphone. Sur un autre ordinateur, appuyez sur **Copy link** dans Settings → Phone app, envoyez-vous le lien et ouvrez-le là. Voir [L'ouvrir sur une tablette ou un autre ordinateur](phone.md#open-it-on-a-tablet-or-another-computer).

### Comment jumeler un téléphone ?
1. Settings → **Phone app** → activez **Phone app**. Si le Pare-feu Windows le demande, autorisez-le sur les réseaux **Private**.
2. Mettez le téléphone sur le même Wi-Fi que le PC.
3. Pointez l'appareil photo du téléphone sur le code de cette page et touchez le lien.

Pour le mettre sur l'écran d'accueil : dans Chrome, touchez **⋮** → **Add to Home screen** ; dans Safari, touchez **Share** → **Add to Home Screen**.

### Mon téléphone n'arrive pas à ouvrir l'appli mobile. Pourquoi ?
Presque toujours l'une de ces trois causes : le téléphone est en données mobiles ou sur un Wi-Fi invité au lieu du Wi-Fi du PC ; le Pare-feu Windows la bloque (autorisez **Python** sur les réseaux **Private**) ; ou un VPN sur le PC la cache à votre réseau domestique (activez « allow local network access » du VPN). Chaque cas, avec sa solution, est dans [L'appli mobile : quand quelque chose ne va pas](phone.md#the-phone-app-when-something-is-wrong).

### Quelqu'un d'autre peut-il ouvrir mon appli mobile ?
Seulement avec une clé de jumelage, et seulement depuis votre propre réseau. Votre propre clé est dans le code que vous scannez : ne partagez pas de photo de celui-ci. Si elle a pu fuiter, appuyez sur **New key** dans Settings → Phone app : cela ne change que votre propre code, donc les téléphones jumelés avec lui scannent le nouveau, et les personnes que vous avez ajoutées gardent leurs propres liens. Pour laisser entrer un aide, ne donnez pas votre code : [donnez-lui un lien à lui](#how-do-i-let-a-helper-use-the-phone-app). L'appli mobile ne peut jamais rien supprimer, et avec **Let the phone make changes** désactivé, elle ne peut que regarder.

### Comment revoir un live sur mon téléphone ?
Dans l'appli mobile, ouvrez **Replays**, touchez un live marqué **Recorded**, et appuyez sur lecture. Le chat, les cadeaux et les battles défilent en phase avec la vidéo ; touchez n'importe quelle ligne, temps fort ou invité pour y aller. Les enregistrements sauvegardés en MP4 se lisent sur un téléphone.

### Comment choisir de quoi je suis alerté ?
Settings → Notifications a une ligne pour chaque type d'événement, avec un interrupteur pour les fenêtres Windows et un pour votre téléphone. Les événements sont : passé en live, live terminé, nouvelle publication, nouvelle story, invité arrivé, un compte surveillé est invité ailleurs, une personne surveillée repérée dans un public, un mot-clé dit dans le chat, pseudo, bio ou avatar modifié, palier d'abonnés, enregistrement terminé, un live qui n'a pas été enregistré, une publication qui décolle, un live prévu sur le point de commencer, publication téléchargée, erreurs répétées, mise à jour de l'application, résumé hebdomadaire. Certaines lignes sont sous **Advanced** sur cette page.

### Comment couper les alertes un moment ?
Cliquez sur **Quiet** en bas de la barre latérale, ou faites un clic droit sur l'icône de la zone de notification et choisissez **Do not disturb**. Les vérifications continuent ; seules les alertes s'arrêtent.

### Comment recevoir une alerte quand un mot est dit dans le chat d'un live ?
Settings → Live → **Chat keywords to alert on**. Saisissez des mots séparés par des virgules, par exemple votre nom ou « collab ». La virgule d'un clavier japonais, chinois, arabe ou ourdou fonctionne comme la virgule ordinaire.

### Comment recevoir une alerte quand une personne précise apparaît dans le live de quelqu'un ?
Settings → **Guests & audience** → **Extra people to spot**. Saisissez leurs @usernames. Les personnes que vous surveillez déjà sont repérées automatiquement. L'application voit les personnes qui écrivent dans le chat, offrent des cadeaux, aiment, suivent, partagent ou sont classées ; elle ne peut pas voir les spectateurs silencieux par leur nom, sauf si TikTok signale leur arrivée.

### Comment recevoir une alerte quand quelqu'un rejoint un live comme invité ?
Les invités des animateurs surveillés sont détectés automatiquement. Pour être prévenu de chaque invité, activez Settings → Guests & audience → **Alert on every guest**.

### Comment changer la vitesse à laquelle elle remarque les choses ?
*Corrigé le 5 décembre 2026 : depuis la version 2.2.1, les lives sont vérifiés toutes les minutes par défaut, et non toutes les 2 minutes comme le dit la ligne suivante.*

Settings → **Monitoring**. Par défaut, les lives sont vérifiés toutes les 2 minutes, les profils toutes les 15, les publications toutes les 20 et les stories toutes les 30. Des délais plus courts sur beaucoup de comptes risquent de faire limiter vos requêtes par TikTok.

Autour de l'heure où un compte passe habituellement en live (de une demi-heure avant à une heure après, d'après ses lives des quatre dernières semaines), ses vérifications de live s'exécutent deux fois plus souvent, jamais plus souvent que toutes les 30 secondes. Désactivez cela avec Settings → Monitoring → **Check more often near usual live times**. Une seule recherche de live ratée est retentée après 15 secondes ; après des échecs répétés, l'attente maximale est de 10 minutes. Tant que TikTok est totalement injoignable, l'application teste la connexion toutes les 20 secondes.

**Après la mise à jour vers 2.2.1, mes intervalles ont changé.** Là où vos réglages avaient encore les anciennes valeurs par défaut (120 secondes pour les lives, 3600 secondes pour l'attente maximale, 60 secondes pour le test de connexion), ils sont passés une fois aux nouvelles. Une valeur que vous aviez choisie vous-même a été laissée telle quelle, et vous pouvez remettre les anciennes valeurs dans Settings → Monitoring.

### Je n'ai aucune fenêtre contextuelle sur Windows. Pourquoi ?
Vérifiez Windows Settings → System → Notifications → TT HostKit, et désactivez Ne pas déranger ou Focus. Puis appuyez sur **Test Windows toast** dans Settings → Notifications.

---

## 4. Regarder un live

### Comment regarder un live ?
1. Ouvrez **Live**. Les personnes en live sont en haut de la liste.
2. Cliquez sur l'une d'elles. La vidéo se lit à gauche avec des onglets à droite.

Un bouton **Watch** apparaît aussi sur le Dashboard, dans l'alerte et dans chaque menu clic droit tant que quelqu'un est en live.

### Que sont les onglets à côté de la vidéo ?
| Onglet | Ce qu'il montre |
|---|---|
| Chat | Commentaires, cadeaux, abonnements et arrivées au fur et à mesure |
| Gifts | Chaque cadeau, le plus récent d'abord |
| Top gifters | Tous ceux qui ont offert des cadeaux depuis la connexion de l'application, avec diamants, cadeaux et part |
| Ranking | Le classement propre à TikTok pour la salle |
| People | Tous ceux vus dans la salle et ce que chacun a fait |
| Guests | Qui est à l'écran avec l'animateur |
| Stats | Spectateurs en ce moment, pic, total des spectateurs, durée, commentaires, cadeaux, diamants, donateurs, abonnements, likes |

### Comment voir les top donateurs et les chiffres complets d'un live enregistré en entier ?
Ouvrez le replay et choisissez l'onglet **Whole live**. Il contient les chiffres finaux, le classement complet des donateurs, la répartition des cadeaux, les plus gros cadeaux, les types de cadeaux, les battles, les jeux et les participants les plus actifs du chat. Sur l'onglet **Top gifters**, passez de **Up to this moment** à **Whole live** pour le classement final.

### Pourquoi Top gifters est-il différent de Ranking ?
Ils mesurent des choses différentes. **Top gifters** est le décompte propre à l'application des diamants des cadeaux qu'elle a vus après sa connexion. **Ranking** est le classement de TikTok en points TikTok, qui peut inclure des dons faits avant que l'application ne rejoigne. TikTok n'envoie que son top actuel de quelques personnes ; l'application garde tous ceux qu'elle a vus classés.

### Puis-je voir tous ceux qui regardent ?
Aucun outil ne peut lister chaque spectateur silencieux. L'onglet **People** liste toutes les personnes que TikTok signale : celles qui écrivent, offrent des cadeaux, aiment, suivent, partagent, arrivent ou sont classées. Filtrez par Gifters, Chatters, Followed or shared, Likers, ou Only watched.

### Comment chercher quelqu'un depuis le chat ?
Cliquez ou faites un clic droit sur son nom dans le chat. Le menu propose son profil, son Gifter profile, ses commentaires et cadeaux, et Start watching.

### Comment marquer un moment pour y revenir ?
Appuyez sur **Mark** dans le lecteur, ou sur **Ctrl+M**. Les marques apparaissent comme des temps forts pour ce live.

### Comment ouvrir sa page TikTok ?
Appuyez sur **Profile**, ou sur le bouton boussole dans le lecteur. Elle s'ouvre dans le navigateur propre à l'application (la page **Browse**).

### Comment ouvrir le lecteur automatiquement quand quelqu'un passe en live ?
Settings → Live → **Auto-open live viewer**. Utilisez Overrides pour le faire pour un seul compte.

---

## 5. Enregistrement

### Comment faire des enregistrements qui prennent moins de place ?
Settings → Live → **Make recordings smaller**. Après la fin d'un live, l'application réencode l'enregistrement au niveau que vous choisissez : Light, Balanced, Strong, Smallest, ou Custom avec vos propres valeurs. Elle utilise le processeur un moment et ne touche jamais un enregistrement tant que le plus petit n'est pas terminé. Pour le faire pour un seul compte, réglez-le dans les Overrides de ce compte → Live & recording.

### Comment ne garder que les derniers enregistrements d'un compte ?
Settings → Live → **Recordings to keep per account**. 0 les garde tous. Avec 5, le sixième plus récent et les plus anciens vont dans la Corbeille après chaque nouvel enregistrement. Chaque compte peut avoir son propre nombre dans ses Overrides.

### Comment enregistrer un live ?
Appuyez sur **Record** dans le lecteur. Le bouton montre clairement que l'enregistrement est actif. Appuyez de nouveau pour arrêter.

### Comment enregistrer automatiquement chaque live ?
Settings → Live → **Auto-record lives**. Pour n'enregistrer que certains comptes, laissez cette option désactivée et activez-la dans les **Overrides** de chaque compte.

### Où vont les enregistrements ?
`Recordings\<username>` dans votre dossier de données. Dans l'application : la page **Recordings** liste chaque enregistrement de chaque compte, et l'onglet **Recordings** d'un compte liste les siens. About → Locations affiche le dossier.

### De quoi ai-je besoin pour enregistrer ?
ffmpeg. Si l'enregistrement ne démarre pas, exécutez `winget install Gyan.FFmpeg`, ou indiquez le chemin dans Settings → Live → **ffmpeg**.

La copie du Microsoft Store n'installe jamais ffmpeg elle-même (les applications du Store n'ont pas le droit de télécharger des programmes), donc sur cette copie, installez-le une fois avec la ligne ci-dessus.

### Comment éviter que les enregistrements remplissent mon disque ?
1. Settings → Live → **Maximum recording length** et **Stop recording below free space**.
2. [La gestion des données](#how-do-i-free-up-space) peut supprimer les enregistrements plus anciens qu'un certain nombre de jours, ou garder les enregistrements sous une certaine taille.

### Puis-je redémarrer l'application pendant qu'elle enregistre ?
Oui. Quitter depuis la zone de notification, ou redémarrer après une mise à jour, termine d'abord le fichier d'enregistrement. Un nouveau fichier commence quand l'application se reconnecte, et Replay joint les deux sur une seule chronologie.

### Où voir tous les enregistrements ?
Ouvrez **Recordings** dans le menu (Ctrl+5) : tous les enregistrements de tous les comptes, le plus récent d'abord. Cherchez par nom ou par date, ou choisissez un seul compte. **Play** l'ouvre avec son chat et ses cadeaux.

### Comment savoir que l'enregistrement fonctionne ?
Recordings → **Status and missed lives**. La carte indique **Recording**, **Armed** ou **Not armed** en une phrase, liste quels comptes sont enregistrés automatiquement et pourquoi les autres ne le sont pas, et affiche l'espace libre du disque des enregistrements.

### Comment m'assurer qu'un enregistrement n'est jamais supprimé ?
Sur la page **Recordings**, sélectionnez-le et appuyez sur **Keep for ever** (c'est aussi dans le menu des trois points, et sur l'onglet Recordings d'un compte). Aucun nettoyage ne le supprime, ni le chat et les cadeaux de son live, quelles que soient les règles, et « Recordings to keep per account » l'ignore. Le supprimer à la main vous interroge d'abord à son sujet, par son nom.

### Comment savoir qu'un live n'a pas été enregistré ?
Vous recevez une alerte qui dit pourquoi, par exemple le disque était plein ou ffmpeg était introuvable, et le live est listé sous **Recordings → Status and missed lives** et sur le Dashboard. Un live enregistré seulement en partie est listé aussi, avec ce qui manque.

### L'application était fermée hier soir. Ai-je raté un live ?
L'application ne peut pas le savoir, alors elle le dit : les comptes que vous enregistrez reçoivent une note « may have been missed » avec les heures de fermeture, sous Recordings → Status and missed lives. Elle n'est notée que si l'application était absente pendant vingt minutes ou plus, et il n'y a pas d'alerte pour cela.

### Comment mettre un enregistrement sur mon téléphone ?
Sur la page Recordings, appuyez sur les trois points de l'enregistrement → **Send to phone…** et scannez le code avec un téléphone jumelé avec l'appli mobile, sur le même Wi-Fi. Il se lit là et le navigateur du téléphone peut le sauvegarder. Il n'y a pas de clé dans ce code, donc un téléphone non jumelé doit d'abord se jumeler. L'appli mobile doit être activée.

---

## 6. Battles et jeux

### Comment voir le score d'une battle ?
Ouvrez le live. Quand l'animateur est en battle, une barre de score apparaît au-dessus de la vidéo avec les deux scores, le temps restant et les meilleurs soutiens de chaque côté. Elle montre le résultat à la fin de la battle.

### Et les battles d'équipe ?
La barre traite chaque équipe comme un seul côté, nommé d'après ses animateurs, avec les totaux d'équipe et les points de chaque animateur en dessous. Avec trois animateurs ou équipes ou plus, elle devient une liste classée. TikTok nomme les animateurs au début d'une battle, donc si vous arrivez en cours de battle, un animateur sans nom s'affiche comme « Host » avec la fin de son identifiant jusqu'au début de la battle suivante.

### Qu'est-ce que le tableau dans un live multi-invités ?
Quand plusieurs personnes sont à l'écran, TikTok donne des points à chacune. L'application les montre sous forme de tableau classé au-dessus de la vidéo : tous ceux à l'écran, le meilleur d'abord, avec l'animateur marqué.

### Les scores sont-ils sauvegardés ?
Oui, avec le chat, depuis la version 1.4.0 (battles) et 1.5.0 (points multi-invités). Replay les montre au moment lu, et l'onglet **Stats** d'un live passé liste ses battles et ses jeux. Les lives sauvegardés par des versions plus anciennes n'ont pas de scores sauvegardés.

---

## 7. Revoir un live passé

### Comment revoir un live passé ?
1. Ouvrez **Live** et choisissez le compte (les comptes hors ligne sont listés sous ceux qui sont en live).
2. Choisissez **Past lives** et ouvrez le live : appuyez sur la flèche à la fin de sa ligne, ou double-cliquez dessus.
3. L'onglet **Replay** lit l'enregistrement avec le chat et les cadeaux qui défilent en phase.

Vous pouvez aussi ouvrir un enregistrement depuis la page **Recordings**, ou faire un clic droit sur n'importe quel live passé et choisir **Replay with chat and gifts**.

### Que puis-je faire dans Replay ?
1. Cliquez sur n'importe quelle ligne pour y amener la vidéo.
2. Utilisez la chronologie : le violet est enregistré, les marques jaunes sont les plus gros cadeaux, les bleues sont des invités qui arrivent, le rouge marque le début ou la fin d'une battle. Pointez près d'une marque pour lire ce que c'est ; cliquez pour sauter juste avant. La légende sous la barre nomme les couleurs.
3. Utilisez les mêmes onglets que pour un live. Chacun montre le live tel qu'il était au moment lu, donc Top gifters et Ranking se remplissent pendant la lecture de l'enregistrement.
4. Filtrez le chat par type, ou cherchez dedans.
5. Changez la vitesse jusqu'à 4×. **Space** lit et met en pause ; **Left** et **Right** avancent de 10 secondes.

### Et si le live n'a pas été enregistré ?
Replay fonctionne quand même. Il parcourt le chat et les cadeaux sur leur propre horloge, sans vidéo.

### Où est la liste des top donateurs pour un live entier ?
Ouvrez le live passé et cliquez sur l'onglet **Gifts** à côté de Replay. **Top gifters** est le premier tableau. Dans Replay lui-même, l'onglet **Top gifters** montre le classement jusqu'au moment lu.

### Comment aller directement à un cadeau, un invité ou un temps fort ?
Double-cliquez dessus dans l'onglet **Gifts**, **People** ou **Stats** du live passé. Replay s'ouvre à ce moment.

### Comment voir les chiffres d'un live passé ?
L'onglet **Stats** du live passé : durée du live, pic de spectateurs, commentaires, diamants, gains estimés, nouveaux abonnés, un graphique minute par minute, battles, jeux et temps forts.

---

## 8. Les personnes : donateurs, spectateurs et abonnés

### Comment tout savoir sur un donateur ?
Faites un clic droit sur lui dans n'importe quelle liste et choisissez **Gifter profile**. Il montre :

1. son segment (baleine, habitué, nouveau, inactif, unique, occasionnel) et si ses dons augmentent ou déclinent ;
2. diamants, valeur estimée, rang et part, lives où il a donné, moyenne par live et plus gros cadeau ;
3. à quel moment d'un live il donne d'habitude, et combien pendant les battles ou avec un invité à l'écran ;
4. un tableau live par live et ses cadeaux préférés.

Choisissez **All time**, 90, 30 ou 7 jours, ou **One live** en haut ; chaque chiffre suit.

### Comment voir qui sont mes plus gros soutiens ?
Analytics → Gifters → **Gifters** liste chaque donateur avec son segment et sa tendance ; filtrez par segment ou cherchez par nom. Gifters → **Supporters** liste tous ceux qui ont offert des cadeaux ou écrit dans le chat.

### Comment voir qui donne davantage, et qui s'éloigne ?
Analytics → Gifters → Gifters a les listes **Rising**, **Slipping away** et **New gifters**, et **Who comes back** : parmi les nouveaux donateurs de chaque live, combien ont donné de nouveau.

### Comment trouver les soutiens qui ne viennent plus ?
Analytics → Gifters → Supporters → **Gone quiet** liste les meilleurs soutiens qui ont manqué vos derniers lives. Réglez combien dans Settings → Insights & clips → **Gone quiet after**.

### Comment garder une note privée sur un spectateur ?
Analytics → Gifters → Supporters → ouvrez le spectateur et tapez dans la zone de note. Les notes restent sur votre PC, sauf si vous activez **Show notes about viewers in the phone app** (Settings → Phone app) ; alors tous ceux qui sont jumelés avec l'appli mobile peuvent les lire. La zone indique lequel c'est : « Private note (only on this PC) » ou une note que les personnes jumelées peuvent lire.

### Comment voir les abonnés et les abonnements d'un compte ?
Ouvrez le compte et choisissez **Followers** ou **Following**. La liste en montre 100 à la fois avec **Show more**, et **Search** couvre toute la liste. **No longer listed** montre les personnes parties.

### Comment exporter les abonnés vers un tableur ?
Ouvrez le compte → Followers (ou Following) → **Export CSV**.

### Pourquoi la liste d'abonnés contient-elle moins de personnes que ne dit le profil ?
TikTok ne donne qu'une partie d'une grande liste, et une partie différente à chaque fois. L'application garde tous ceux qu'elle a reçus. Pour cette raison, personne n'est marqué « no longer listed » à moins que presque toute la liste ne soit revenue.

### Comment ouvrir le profil TikTok de quelqu'un ?
Faites un clic droit sur la personne et choisissez **View profile** (dans l'application) ou **Open profile in web browser**. Double-cliquer sur un abonné ou un spectateur classé fait la même chose.

### Comment voir tout ce qu'une personne a dit ou envoyé ?
Faites un clic droit sur la personne et choisissez **Find their comments and gifts**. Search s'ouvre sur cette personne dans tous les lives sauvegardés.

---

## 9. Chiffres pour les animateurs

Tout ici est calculé à partir des lives auxquels l'application était connectée. Surveillez votre propre compte pour obtenir vos propres chiffres.

### Comment voir comment se passent mes lives dans l'ensemble ?
Analytics → Host → **Scorecard**. Il donne les enseignements en phrases simples, huit chiffres clés avec l'évolution récente par rapport au passé, un graphique live par live où vous pouvez passer entre neuf mesures, chaque live dans un tableau, la fidélité du public et votre bilan de battles.

### Comment voir le rapport d'un live ?
Analytics → Host → **Broadcasts** → cliquez sur le live ; son rapport s'affiche en dessous. Ou ouvrez-le depuis Live → Past lives.

### Comment voir quels cadeaux je reçois ?
Analytics → Gifters → **Gifts** : totaux et valeur, top donateurs, types de cadeaux, plus gros cadeaux, tailles de cadeaux, quand les cadeaux arrivent, séries et segments de donateurs.

### Comment voir quel live ou quelle publication a apporté des abonnés ?
Analytics → Audience → **Followers**. Chaque gain ou perte est attribué au dernier live ou à la dernière publication qui précède. La liste d'abonnés est relue environ une fois par jour, donc un changement n'est connu qu'à cette précision près.

### Comment voir comment va une publication ?
Analytics → **Posts**. Scoreboard compare chaque publication à votre norme, et **Post by post** montre la courbe d'une publication. Les vues et les likes sont échantillonnés au fil du temps, donc les courbes se construisent à partir du jour où vous commencez.

### Comment voir quels invités aident ?
Analytics → Audience → **Guests** compare le temps d'écran de chaque invité au reste du même live, et montre le public partagé entre les animateurs que vous surveillez.

### Comment trouver le meilleur moment pour passer en live ?
Analytics → Host → **Best times** : une carte thermique semaine par heure. Une heure doit compter au moins 10 minutes de live pour être prise en compte.

### Comment utiliser le co-pilot pendant mon propre live ?
Appuyez sur **Co-pilot** dans Analytics, ou sur le bouton œil dans le lecteur. Une petite fenêtre reste au premier plan et montre les questions sans réponse, les soutiens qui reviennent, les nouveaux participants du chat et votre objectif. Cliquez sur une question une fois que vous y avez répondu. Réglez votre objectif dans Settings → **Live co-pilot**.

### Comment recevoir le résumé hebdomadaire ?
Appuyez sur **Weekly digest** dans Analytics pour le créer maintenant. Il est aussi créé au jour et à l'heure de Settings → **Weekly digest**, et le titre peut aller sur votre téléphone.

---

## 10. Recherche

### Comment trouver un commentaire, un cadeau ou une personne dans n'importe quel live sauvegardé ?
Ouvrez **Search**. Tapez des mots, puis affinez :

1. par type : chat, cadeaux, abonnements, invités ou battles ;
2. par compte et par période ;
3. par personne (**From**) ;
4. par taille de cadeau (**Gifts from N diamonds**).

Double-cliquez sur un résultat pour rejouer ce moment précis. **Export CSV** enregistre les résultats.

### Comment trouver les plus gros cadeaux dans tous mes lives ?
Search → **Gifts** → réglez **Gifts from 500 diamonds** (ou toute autre taille).

### Comment chercher ce que l'application a remarqué, et non ce qui a été dit ?
Ouvrez **Activity** et utilisez ses filtres et sa zone de recherche. Faites un clic droit sur une entrée pour **Replay this moment of the live**.

### Comment aller rapidement à un compte ou à une page ?
Appuyez sur **Ctrl+K** et tapez. Il trouve les comptes, les spectateurs, les abonnés, les pages et les actions.

---

## 11. Publications et stories

### Comment sauvegarder automatiquement les nouvelles publications ?
C'est activé par défaut : Settings → Posts → **Auto-download new posts** et **Auto-download stories**. Les stories disparaissent après 24 heures, donc chaque story trouvée est sauvegardée.

### Comment sauvegarder les publications qui existaient avant l'ajout du compte ?
Settings → Posts → **Download existing posts at first check**, avant d'ajouter le compte. Pour un compte déjà ajouté, faites un clic droit sur n'importe quelle publication et choisissez **Download all not yet saved**.

### Comment sauvegarder ou ouvrir une publication ?
Faites un clic droit dessus pour **Open**, **Save a copy to…**, **Show in folder**, **Download now**, **Open in browser tab** et **Copy link**.

### Comment regarder une publication dans l'application ?
Ouvrez **Browse**, choisissez le compte et cliquez sur une vidéo. Elle se lit dans le panneau de droite.

### Où sont les publications sauvegardées ?
`Downloads\<username>` dans votre dossier de données, ou l'onglet **Posts & stories** du compte.

### Comment s'est comportée une publication par rapport à ma norme ?
Analytics → Posts → **Scoreboard** liste chaque publication avec ses vues, ses likes et son taux de likes, et ses vues après 1 heure, 24 heures et 7 jours, chacune marquée au-dessus, en dessous ou dans la norme. Votre norme est la valeur médiane des 20 autres publications les plus récentes du compte au même âge. Voir [Publications : tableau de bord, croissance et meilleur moment](user-guide.md#posts-scoreboard-growth-and-best-time).

### Pourquoi une publication affiche-t-elle – au lieu de ses vues après 1 heure ou 24 heures ?
L'application note les vues de chaque publication récente environ toutes les heures et calcule le chiffre entre les deux relevés autour de ce moment. Si elle ne tournait pas à ce moment-là, ou si la publication était déjà ancienne quand vous avez ajouté le compte, il n'y a aucun relevé assez proche, donc elle affiche – et ne devine pas.

### Pourquoi rien n'est-il marqué au-dessus ou en dessous ?
Une publication est comparée à au moins 5 autres publications qui ont un relevé au même âge. Tant que le compte n'en a pas autant, le scoreboard montre les chiffres sans verdict. Changez le 5 dans Settings → Goals & reports → Analytics.

### Une publication est-elle encore en croissance, ou terminée ?
Analytics → Posts → **Growth**. Une publication est terminée quand ses relevés des dernières 24 heures ont ajouté moins de 2 % à ses vues. La vue montre aussi combien de temps les publications terminées ont mis pour atteindre 95 % de leurs vues, et une courbe pour chacune des plus récentes.

### Qu'est-ce que l'alerte « post is taking off » ?
Une publication de 1 heure à 3 jours a au moins 3 fois les vues que vos publications ont d'habitude au même âge. Vous êtes prévenu une fois par publication, sur le PC et sur votre téléphone. Désactivez-la, ou désactivez-la pour un seul compte, dans Settings → Notifications → **A post is taking off**. Changez le 3 dans Settings → Goals & reports → Analytics → **Posts: taking off means**.

### Quel est le meilleur moment pour publier ?
Analytics → Posts → **Best time to post** compare le jour de la semaine et l'heure de publication avec les vues à 24 heures. Un meilleur jour ou une meilleure heure n'est nommé que si au moins deux ont 3 publications chacun ; avant cela, il dit « not enough posts yet ». Il montre ce qui a bien marché jusqu'ici, pas ce qui en est la cause.

---

## 12. Clips, reels et exports

### Comment découper un clip d'un live ?
Analytics → Host → Broadcasts → choisissez le live → appuyez sur **Clip** à côté d'un temps fort. Le live doit avoir été enregistré. Réglez l'amorce et la fin dans Settings → Insights & clips.

### Les clips avec légendes utilisent-ils ce que j'ai dit ?
Non. Dans un replay, **Clip with captions…** incruste le chat sauvegardé de cette portion, jusqu'à dix minutes. L'application n'a pas de reconnaissance vocale. Il faut un enregistrement et ffmpeg.

### Comment faire un montage des temps forts ?
Analytics → Host → Broadcasts → choisissez le live → **Highlight reel**. Il découpe les meilleurs moments en une seule vidéo verticale. Réglez sa durée et ses légendes dans Settings → Insights & clips.

### Que puis-je exporter d'un live ?
Analytics → Host → Broadcasts → **Export** : le rapport du live (HTML), une liste de chapitres, des repères de temps forts (CSV), des repères DaVinci Resolve (EDL), le chat en sous-titres (SRT) et le chat et les cadeaux (CSV).

### Comment exporter une liste ?
Faites un clic droit sur n'importe quelle liste ou tableau de l'application et choisissez **Export this list (CSV)**. La liste entière est enregistrée, y compris les lignes derrière « Show more ». **Copy this list** la met dans le presse-papiers, prête à coller dans un tableur. Les tableaux Top gifters, Ranking, People et Whole live ont aussi un bouton **Export**.

### Comment exporter le chat et les cadeaux d'un replay ?
Dans Replay, faites un clic droit sur la liste Chat ou la liste Gifts → **Export this list (CSV)**. Chaque ligne a l'instant dans le live, la date et l'heure, qui, quoi et les diamants. La liste Chat exporte ce que son filtre et sa recherche affichent.

### Où vont les exports ?
Le dossier `Exports` dans votre dossier de données. L'application ouvre le dossier quand un export est terminé.

---

## 13. S'y retrouver

### Que fait le clic droit ?
| Clic droit sur | Vous obtenez |
|---|---|
| Un compte | Watch, record, past lives, details, posts, followers, insights, gift analysis, profile, copy username, check now, pause |
| Une personne | View profile, open in web browser, copy username, Gifter profile, supporter history, ses commentaires et cadeaux, start watching |
| Un live passé | Replay, numbers, gifts, people, own window, exports, show the recording |
| Un enregistrement | Play with chat and gifts, votre lecteur vidéo, show in folder, send to phone, keep for ever, delete |
| Une entrée d'activité | Replay that moment, les cadeaux et les personnes du live, open the post or file, plus la personne et le compte |
| Une publication ou un enregistrement | Open, save, download, show in folder |

### Que sont la flèche et les trois points à la fin d'une ligne ?
La flèche ouvre la ligne : elle lit l'enregistrement, ouvre le live ou saute à ce moment. Le double-clic et Entrée font la même chose. Les trois points ouvrent le menu de la ligne, le même qu'ouvre un clic droit. Un seul clic ne fait que sélectionner la ligne. Dans les listes de chat et de cadeaux de Replay, un seul clic saute à ce moment.

### Quels sont les raccourcis clavier ?
| Touches | Fait |
|---|---|
| Ctrl+K | Aller à n'importe quoi |
| Ctrl+1 à Ctrl+9 | Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search, Settings (le menu en partant du haut) |
| Ctrl+0 | About |
| Ctrl+Shift+G | Logs (aussi un bouton sur la page About) |
| F5 | Vérifier tous les comptes maintenant |
| Ctrl+M | Marquer ce moment dans un live |
| Space, Left, Right | Dans Replay : lecture ou pause, 10 secondes en arrière ou en avant |
| Ctrl+W | Masquer la fenêtre |
| Esc | Fermer une fenêtre Replay ou profil |

### Que contient le menu de la zone de notification ?
Faites un clic droit sur l'icône pour : ouvrir l'application, qui est en live, publications récentes, tout vérifier maintenant, mettre la surveillance en pause, ne pas déranger, ouvrir les téléchargements, réglages, langue et quitter.

### Une liste s'arrête à 100 personnes. Comment voir la suite ?
Appuyez sur **Show more** sous la liste pour les 100 suivantes.

### Comment trier une liste ?
Cliquez sur un titre de colonne. Cliquez de nouveau pour inverser, et une troisième fois pour l'ordre d'origine. Toute la liste est triée, y compris les lignes derrière « Show more ».

### Comment élargir une colonne ou un panneau ?
Faites glisser le bord d'un titre de colonne ; double-cliquez dessus pour l'ajuster. Faites glisser l'espace entre deux panneaux (la liste et ce qu'elle ouvre) pour les redimensionner ; l'application retient où vous l'avez laissé.

### Comment voir ce qu'il y a derrière un chiffre ?
Clic droit sur la ligne → **Details**. Pour une personne : chaque cadeau, commentaire et abonnement d'elle dans le ou les lives affichés. Pour un type de cadeau : qui l'a envoyé. Pour une tranche de taille de cadeau, un temps fort ou une battle : tout ce qu'elle contient. Double-cliquez sur une ligne dans Details pour lire ce moment.

---

## 14. Stockage, nettoyage et confidentialité

### Où sont mes fichiers ?
About → Locations liste chaque dossier. Le dossier de données par défaut est `%LOCALAPPDATA%\TTHostKit\Data` ; changez-le dans Settings → Storage. Les réglages sont dans `%APPDATA%\TTHostKit\settings.json`.

### Comment libérer de l'espace ?
1. Ouvrez About → **Manage data** (ou Ctrl+K et tapez « manage »).
2. Cochez un type de données et indiquez quel âge il peut atteindre. Vous pouvez aussi plafonner l'espace pris par les enregistrements.
3. Lisez **Would be removed**, puis appuyez sur **Clean up now**.

Les fichiers vont dans la Corbeille. Les fichiers temporaires, les journaux et les entrées de base de données sont supprimés définitivement. Les fichiers en cours d'écriture ne sont jamais touchés.

### Comment nettoyer automatiquement ?
Dans **Manage data**, définissez les règles, appuyez sur **Save these rules** et activez **Automatic clean-up**. Elle est désactivée tant que vous ne l'activez pas, et elle ne supprime que ce que disent vos règles enregistrées.

### Comment nettoyer un seul compte ?
Dans Manage data, choisissez le compte sous **Apply to**.

### Comment supprimer les chats sauvegardés ?
Ouvrez le compte → **Chat logs**, sélectionnez-en un ou plusieurs et appuyez sur Delete, ou utilisez le menu pour supprimer les anciens ou tous. Ils vont dans la Corbeille. Supprimer le chat d'un live le retire de Replay, de Search et d'Analytics.

### Un spectateur m'a demandé de supprimer ses données. Comment faire ?
1. Faites un clic droit sur la personne dans n'importe quelle liste (chat, donateurs, soutiens, abonnés, invités, résultats de recherche), ou appuyez sur les trois points de sa ligne, et choisissez **Erase this person's data…**.
2. Lisez ce que l'application détient sur elle : ses lignes de chat et ses cadeaux, sa place dans les listes d'invités et les classements, son entrée dans la liste d'abonnés, votre note sur elle avec ses versions antérieures, sa photo sauvegardée.
3. Appuyez sur **Erase**.

C'est supprimé définitivement, pas déplacé dans la Corbeille. Les lignes de tous les autres restent exactement comme elles étaient. Si la boîte dit qu'un live est encore en cours, effacez de nouveau après la fin de ce live : le chat d'un live en cours n'est pas touché.

**Do not store this person again** est coché pour vous. Avec cette option, l'application l'exclut de chaque live, liste et alerte ultérieurs. Pour la reconnaître, elle garde une empreinte brouillée de son identifiant TikTok, pas son nom. Elle apparaît toujours dans le lecteur de live pendant qu'un live se déroule ; rien n'en est sauvegardé.

### Que reste-t-il quand j'efface une personne ?
1. Les enregistrements, clips, captures d'écran et cartes. On ne peut pas retirer une seule personne d'une vidéo ou d'une image ; supprimez le fichier s'il la montre.
2. Les fichiers que vous avez exportés. La boîte vous dit combien de fichiers dans `Exports` la nomment.
3. Ce que d'autres personnes ont écrit sur elle dans le chat.
4. Les totaux d'un live, comme ses diamants et ses commentaires. Ce sont de simples nombres.
5. Tout ce qui a déjà été envoyé : un rapport, une alerte Discord ou Telegram, un fichier fait pour un autre PC.

Les copies de la base de données dans `Backups` sont nettoyées aussi : les quotidiennes, et celles gardées quand vous avez importé un fichier d'un autre PC (avec « before-import » ou « replaced » dans leur nom).

Une personne est retrouvée par son identifiant TikTok, donc quelqu'un d'autre avec le même nom affiché n'est jamais touché. Un compte que vous surveillez n'est pas effacé de cette façon : [supprimez le compte](#how-do-i-stop-watching-an-account) à la place.

### Comment stocker de nouveau une personne effacée ?
Faites un clic droit sur elle (dans le lecteur d'un live où elle se trouve) et choisissez **Store this person's data again…**. Ce qui a été effacé ne revient pas.

### Qu'est-ce qui est sauvegardé pour chaque live ?
Chaque commentaire, cadeau, abonnement et partage ; les likes par personne ; les changements d'invités ; les scores de battles et de jeux ; le classement de TikTok ; le nombre de spectateurs au fil du temps ; et tous ceux vus dans la salle. Les personnes qui arrivent une par une ne sont pas sauvegardées, sauf si vous activez Settings → Live → **Log viewer joins**.

### Quelque chose quitte-t-il mon PC ?
Seulement ceci :

1. les requêtes vers TikTok ;
2. le nom d'utilisateur d'un live rejoint, vers le service de signature (Euler Stream) que la bibliothèque de chat de live utilise pour ouvrir le chat ;
3. les requêtes vers GitHub pour les vérifications de mise à jour, et vers l'index des paquets Python quand l'application ou ses outils de téléchargement se mettent à jour ;
4. les alertes que vous choisissez d'envoyer à ntfy ;
5. les alertes que vous choisissez d'envoyer à votre propre canal Discord ou à votre propre discussion Telegram. Les deux sont désactivés tant que vous ne les configurez pas.

Il n'y a pas de télémétrie. L'appli mobile est servie par votre propre PC à votre propre réseau et n'envoie rien sur Internet. Un rapport, une liste de remerciements ou un fichier pour un autre PC ne part que si vous l'envoyez vous-même. La [page de confidentialité](https://tthostkit.github.io/privacy.html) donne la déclaration complète.

### Comment tout déplacer vers un nouveau PC ?
Settings → Storage → Move to another PC. Créez un fichier sur l'ancien PC, copiez-le, importez-le sur le nouveau et redémarrez. Cela copie une seule fois ; ce n'est pas une synchronisation.

### L'importation fusionne-t-elle avec ce qui est sur le PC ?
Non. Elle remplace les comptes, lives, publications, activité et personnes qui s'y trouvent, après avoir gardé une copie de l'ancienne base de données dans Backups. Les enregistrements, fichiers de chat et publications déjà présents ne sont jamais supprimés ni écrasés.

### Que contient le fichier que je déplace, et est-il privé ?
La base de données, vos réglages, les images des comptes surveillés et ce que vous avez coché : chat, publications, enregistrements. C'est un fichier zip ordinaire sans mot de passe, et il contient les noms, commentaires et cadeaux d'autres personnes et vos notes sur les spectateurs. Gardez-le privé et supprimez-le après le déplacement. Votre clé de jumelage du téléphone, les réglages de l'appli mobile et la liste des personnes qui peuvent se connecter n'y sont jamais ; les clés d'alerte seulement si vous les cochez. Importer un fichier laisse les jumelages de téléphones de ce PC tels qu'ils étaient.

---

## 15. Mises à jour

### Comment mettre à jour l'application ?
About → **Check for updates**, puis **Install update**. Vos données et vos réglages sont conservés. L'application peut aussi vérifier toute seule : Settings → Updates.

### Comment savoir qu'une mise à jour est la bonne ?
L'application la vérifie pour vous. La liste des sommes de contrôle de chaque version est signée avec la clé du projet ; l'application refuse une mise à jour dont la liste n'est pas signée avec elle, puis vérifie le téléchargement par rapport à la liste. Si l'une des deux vérifications échoue, rien n'est installé. Cela commence avec la version 2.2.0 : les versions plus anciennes ne vérifient que la somme de contrôle. Le fichier d'installation que vous téléchargez vous-même n'est vérifié par rien ; vous pouvez le comparer à `SHA256SUMS.txt` à la main. Voir [Mise à jour](updating.md).

### Comment mettre à jour les outils de téléchargement ?
About → **Update download tools**. Cela corrige la plupart des problèmes qui apparaissent après que TikTok a changé son site.

### Je l'ai installée depuis le Microsoft Store. Comment est-elle mise à jour ?
Par le Store, comme n'importe quelle application du Store. Dans la copie du Store, la vérification de mise à jour de l'application et ses mises à jour des outils de téléchargement (yt-dlp, gallery-dl) sont désactivées, et About indique **Updates come from the Microsoft Store** : les règles du Store n'autorisent pas une application à télécharger du nouveau code, et les fichiers d'une application du Store ne peuvent pas être modifiés. Les nouveaux outils de téléchargement arrivent avec chaque mise à jour du Store.

### Puis-je passer de la copie du Store à la copie de ce site web ?
Oui. Les deux gardent réglages, enregistrements et statistiques dans les mêmes dossiers, donc chacune retrouve ce que l'autre a sauvegardé. Supprimer la copie du Store ne les supprime pas. La copie du Store est signée par Microsoft, donc Windows n'affiche pas d'avertissement bleu à l'installation.

### Comment voir ce qui a changé ?
Lisez le [journal des modifications](../CHANGELOG.md) ou la [page des versions](https://github.com/tthostkit/tthostkit/releases).

---

## 16. Quand quelque chose ne va pas

### Comment vérifier que tout fonctionne ?
About → **Test with TikTok**. Il vérifie chaque compte, se connecte à un live s'il y en a un, et enregistre un court moment. Il faut que TikTok soit joignable.

### La barre latérale affiche Offline. Que faire ?
TikTok est injoignable. Connectez votre VPN ou vérifiez votre proxy. L'application réessaie toute seule et reprend quand TikTok répond.

### Elle dit que TikTok limite les vérifications. Que cela signifie-t-il ?
TikTok répond sans données pour le moment, d'habitude parce que trop de requêtes sont venues de votre connexion. L'application met ces vérifications au repos, plus longtemps à chaque fois, et réessaie toute seule. Les lives, le chat et l'enregistrement continuent généralement de fonctionner. Allonger les délais de vérification dans Settings → Monitoring aide.

### Un invité s'affiche comme un nombre. Pourquoi ?
TikTok envoie les invités sous forme d'identifiants. Le nom se remplit dès qu'ils écrivent dans le chat, aiment ou sont classés, et il est retenu pour les lives suivants.

### Où voir ce que fait l'application ?
About → **Open logs**, ou **Ctrl+Shift+G** de n'importe où. Les fichiers sont dans `Logs` dans votre dossier de données ; **Open log folder** sur About l'ouvre.

### Comment réinitialiser mes réglages ?
Fermez l'application, renommez `%APPDATA%\TTHostKit\settings.json` et relancez l'application. Vos données ne sont pas touchées.

### Où signaler un problème ?
[Ouvrez un ticket](https://github.com/tthostkit/tthostkit/issues/new/choose) avec la version indiquée dans About, ce que vous avez fait, ce qui s'est passé et les dernières lignes du journal. Retirez tout nom d'utilisateur que vous ne voulez pas rendre public. D'autres solutions sont dans [Dépannage](troubleshooting.md).

---

## 17. À propos de l'application

### Peut-elle surveiller des comptes privés ?
Non. Un compte privé est signalé comme privé, et rien à son sujet ne peut être lu.

### Le chiffre d'argent est-il exact ?
Non. Il multiplie les diamants par la valeur que vous fixez, comme estimation. Le versement de TikTok à un créateur est différent.

### Les chiffres couvrent-ils un live entier ?
Ils couvrent ce que l'application a vu pendant qu'elle était connectée. Tout ce qui précède son arrivée, ou qui s'est passé pendant qu'elle était déconnectée, manque.

### Est-elle affiliée à TikTok ?
Non. C'est un outil indépendant. Utilisez-le de façon responsable, et respectez les droits et la vie privée des créateurs.

---

## 18. Capturer et partager

### Comment faire une capture d'écran de l'application ?
Appuyez sur **Ctrl+Shift+S** dans n'importe quelle fenêtre de l'application, ou cliquez sur **Capture** en bas de la barre latérale → **Screenshot**. La fenêtre au premier plan est enregistrée en PNG dans `Screenshots/<account>` et copiée dans le presse-papiers.

### Comment enregistrer l'application avec le son ?
Appuyez sur **Ctrl+Shift+R**, ou Capture → **Record**. Un petit badge rouge avec un minuteur et un bouton d'arrêt apparaît sur la barre de titre ; il n'est pas dans l'enregistrement. Appuyez de nouveau sur le raccourci ou sur le bouton d'arrêt pour terminer. Le MP4 est enregistré à côté des captures d'écran. Le son est ce que joue le PC ; désactivez-le avec Capture → **Record sound**.

### Comment enregistrer au format TikTok ?
Capture → **Recording shape** → 9:16. Pour une image qui remplit le cadre, activez d'abord **Presentation mode**.

### Qu'est-ce que le mode présentation ?
Capture → **Presentation mode**, ou **Ctrl+Shift+P**. La barre latérale disparaît, le texte grossit et la fenêtre devient 9:16, donc un enregistrement est déjà au format TikTok et lisible sur un téléphone. **Esc** le quitte.

### Comment capturer un seul panneau ?
Faites un clic droit sur n'importe quel tableau (Top gifters, un graphique, le scorecard) → **Save as image** ou **Record this**. Rien d'autre à l'écran n'est dans le résultat.

### Comment faire une carte de remerciement pour mes top donateurs ?
Analytics → Host → Broadcasts → choisissez le live → **Export** → **Share card** → **Top gifters card**. L'image est enregistrée, montrée dans un aperçu et copiée dans le presse-papiers avec une légende rédigée. Les donateurs apparaissent avec leurs photos de profil.

### Quelles autres cartes y a-t-il ?
**Battle result**, **Live recap** et **Milestone** (un palier d'abonnés, ou un nouveau record de pic de spectateurs). **Animated card** fait de courtes vidéos : une course de classement, un décompte de diamants et un replay du score d'une battle.

### Comment obtenir tout pour une publication d'un coup ?
Export → **End-of-live pack**. Un dossier avec la carte récap, la carte des top donateurs, les légendes et, si le live a été enregistré, le montage des temps forts.

### Comment changer la taille des cartes ?
Settings → Capture → **Card size** : 9:16 pour TikTok, Reels et Shorts, 1:1 pour une publication de fil, 16:9 pour YouTube.

### Comment mettre mes couleurs et ma mention sur tout ?
Settings → Capture → **Brand kit** : deux couleurs, la mention de votre monteur et les hashtags pour les légendes. Chaque compte peut avoir le sien (Accounts → le compte → ses propres réglages). Les captures d'écran, images de panneaux et enregistrements de cet animateur reçoivent une fine bande avec la photo de l'animateur, son pseudo et votre mention.

### Qu'est-ce que le guide de zone de sécurité TikTok ?
Il marque où les boutons et la légende propres à TikTok se placent sur une vidéo verticale. Activez-le depuis le menu Capture ou sur l'aperçu d'une carte. C'est seulement un guide et il n'est jamais dans un fichier enregistré. Les zones sont approximatives : TikTok ne publie aucun chiffre exact.

### Comment sauvegarder le moment qui vient d'avoir lieu dans un live ?
Appuyez sur **Ctrl+Shift+L** (Capture → **Save the last 30 seconds**). Il découpe les 30 dernières secondes de l'enregistrement déjà en cours dans `Clips/<account>`. Le live doit être en cours d'enregistrement ; l'application le dit quand ce n'est pas le cas. La durée se règle dans Settings → Capture.

### D'où viennent les photos des donateurs ?
L'application sauvegarde la photo de chaque donateur à l'arrivée de son cadeau. Pour les lives sauvegardés avant la version 1.9.0, elle essaie le lien de TikTok de l'époque ; ces liens expirent après quelques jours, donc les donateurs plus anciens peuvent afficher une initiale à la place.

---

## 19. Statistiques et rapports

### Comment la page Analytics est-elle organisée ?
Six angles en haut : **Overview**, **Host**, **Posts**, **Gifters**, **Audience** et **Reports**, chacun avec ses propres vues en dessous. Chaque vue a la même forme : la question, la réponse en une phrase ou deux, les chiffres clés, un graphique, puis les tableaux.

### Par où commencer dans Analytics ?
Choisissez un angle. Il s'ouvre sur un **Summary** : les réponses clés de cet angle, un graphique, et chaque vue listée avec ce qu'elle dit. Appuyez sur **See more** ou **Open** pour lire une vue en entier.

### Certains boutons d'Analytics manquent dans une petite fenêtre. Où sont-ils passés ?
Dans **More** à la fin de la barre (comparer, la valeur d'un diamant, Goal), les onglets dans **More views** à la fin de la rangée d'onglets, et les angles dans **More lenses**. Rien n'est supprimé : élargissez la fenêtre et ils reviennent dans la rangée.

### Comment regarder une période, ou en comparer deux ?
Choisissez la période à côté des angles (tout le temps, les 7, 30 ou 90 derniers jours, ce mois-ci, le mois dernier, cette année, ou **Custom dates…** pour deux dates quelconques). **Compared with the period before** ajoute l'évolution de chaque chiffre par rapport à la période juste avant. Chaque vue de la page suit les deux.

### Comment voir les cadeaux sur une période, pour un compte ou pour tous ?
Analytics → Gifters → **Over time**. Choisissez la période sur la barre. Vous obtenez diamants, valeur, cadeaux et donateurs par jour, semaine ou mois (**Steps** change le découpage), le meilleur donateur de chaque étape, et qui a donné sur la période. **All accounts together** additionne tous les comptes, et les deux tableaux du bas mettent côte à côte chaque compte que vous avez ajouté. Il compte les cadeaux que l'application a vus pendant sa connexion à chaque live.

### Comment régler ce que vaut un diamant ?
Cliquez sur le bouton de valeur du diamant dans la barre Analytics (dans une fenêtre étroite, il est sous **More**). Réglez la valeur et le symbole de la devise, pour tous les comptes ou seulement celui affiché. Les deux mêmes sont dans Settings → Insights & clips. Chaque chiffre d'argent de l'application les utilise. C'est une estimation : le vrai versement de TikTok varie.

### Comment fixer un objectif mensuel ?
Analytics → **Goal**. Fixez les diamants et les nouveaux abonnés pour le mois. Overview → **Goals** montre ensuite où vous en êtes, où le mois finira à ce rythme et combien de lives de plus il faut.

### Qui devrais-je essayer de reconquérir ?
Analytics → Gifters → **Win back** : les donateurs habituels qui ont manqué les trois derniers lives ou plus, classés selon ce qu'ils donnaient avant. **Lifecycle** montre combien de temps les donateurs restent et quand ils tendent à s'arrêter.

### Quand viennent les cadeaux, et que valent les battles ?
Gifters → **Gift timing** montre le meilleur moment d'un live et combien est venu pendant les battles ou avec un invité à l'écran. Host → **Battles** compare les diamants par minute pendant et hors battles, par adversaire, et liste les donateurs qui ne donnent que pendant les battles.

### Mon public se construit-il ou s'effrite-t-il ?
Audience → **Loyalty** : parmi les personnes vues pour la première fois une semaine, combien sont revenues les semaines suivantes. **Funnel** montre combien de spectateurs écrivent, suivent et donnent. **New followers** montre combien de personnes qui se sont abonnées sont revenues.

### Que dois-je refaire, et combien de temps dois-je rester en live ?
Host → **What to repeat** classe vos lives par jour, moment de la journée, durée, et selon qu'il y avait une battle ou un invité. **Length** montre où les diamants par minute baissent.

### De quoi parlent les gens dans le chat ?
Host → **Chat topics** : les mots les plus utilisés (par au moins deux personnes) et les questions posées, avec ce qui monte par rapport à la période d'avant.

### Comment comparer plusieurs animateurs ?
Reports → **Hosts side by side** : une ligne par animateur surveillé sur les mêmes mesures, chacun avec sa propre valeur de diamant.

### Comment obtenir un rapport à envoyer ?
Pour une période : Reports → **Make the report** ouvre un rapport d'une page pour le compte et la période de la barre ; **Save as PDF** l'enregistre en PDF. Un rapport mensuel est aussi créé automatiquement au début de chaque mois (Settings → Goals & reports). Pour un seul live, voir [Comment envoyer à l'animateur un rapport d'un live ?](#how-do-i-send-the-host-a-report-of-one-live)

### Que sont les alertes sur les lives inhabituels ?
Après un live, l'application vous dit s'il a été un record, très en dessous de votre norme, ou s'il a fait revenir un top donateur après une pause. Choisissez celles que vous recevez dans Settings → Notifications.

### Jusqu'où remontent-elles, et que manquent-elles ?
Elles couvrent chaque live sauvegardé de la période. Les chiffres ne couvrent que ce que l'application a vu pendant sa connexion. Loyalty et New followers ont besoin de lives sur au moins deux semaines différentes avant de dire quoi que ce soit.

### Comment remercier les personnes qui ont donné pendant mon dernier live ?
Analytics → Gifters → **Thank-you list**. Elle liste les plus gros donateurs, les nouveaux donateurs, les personnes revenues et les nouveaux abonnés du live le plus récent, avec trois boutons **Copy** : un texte court pour une légende, un plus long pour un commentaire épinglé, et les @handles seuls. **Supporters to thank** du Dashboard a aussi une copie rapide. L'application ne publie rien ; vous le collez.

### Combien ai-je gagné chaque mois ?
Analytics → Reports → **Income by month** : lives, heures, diamants et leur valeur estimée pour chaque mois, avec la part de la plateforme et les frais de l'agence si le net perçu est activé. Enregistrez-le comme tableur ou comme page à imprimer. C'est une estimation à partir des cadeaux que l'application a vus, pas le versement de TikTok ; la dernière colonne compte les lives que l'application n'a vus qu'en partie.

### Puis-je importer mes chiffres de TikTok Studio ?
Oui, depuis un fichier. Téléchargez un CSV ou XLSX depuis les pages d'analyse de TikTok Studio, puis Analytics → Audience → From TikTok Studio → **Import from TikTok Studio…**. Vérifiez l'aperçu : l'application a été écrite sans exemple de fichiers TikTok, donc elle affiche chaque colonne et demande ce que chacune est avant de rien stocker. Les chiffres importés sont marqués comme importés, et **Remove imported numbers…** les retire. Voir le [guide](user-guide.md#numbers-from-tiktok-studio).

---

## 20. Aides pour le live et outils d'animateur

### Pourquoi les abonnés d'un compte ne se synchronisent-ils pas, et comment voir ce qu'il fait ?
Ouvrez le compte → Followers. La ligne sous le compteur dit ce qui se passe : lecture en cours (avec un indicateur, un compte courant et une barre de progression), quand la prochaine lecture est prévue, ou pourquoi elle attend (TikTok est injoignable, TikTok limite les lectures de listes, la surveillance est en pause, la liste est désactivée ou privée). Les listes sont relues une fois par jour par défaut ; **Sync** lit maintenant. La barre latérale et l'en-tête du compte montrent la même chose pendant qu'une vérification est en cours.

### Comment être prévenu quand la salle se vide ?
Le panneau **Alerts** du co-pilot prévient quand les spectateurs ou le rythme du chat baissent d'une part donnée en un temps donné. Settings → Live helpers → Drop alerts règle la part, le temps, la période de calme après un avertissement, et s'il faut surveiller les spectateurs, le chat ou les deux.

### Comment savoir quand un top soutien arrive ?
Le co-pilot le dit une fois quand quelqu'un des segments que vous avez choisis arrive ou parle pour la première fois, avec un son facultatif. Settings → Live helpers → Supporter arrives. TikTok n'envoie pas chaque arrivée dans une grande salle, donc une arrivée peut s'afficher à son premier commentaire ou cadeau à la place.

### Quelle est la ligne sous la barre de battle ?
L'écart, la vitesse à laquelle chaque côté marque, et ce qu'il vous faut par minute pour égaliser. Les dernières secondes sont mises en évidence. Settings → Live helpers → Battles règle la durée de cette fenêtre.

### Que reçois-je après chaque live ?
Un résumé : les meilleurs moments, les plus fortes baisses de spectateurs, tout nouveau parmi vos top donateurs et jusqu'à cinq suggestions. Il est enregistré dans Exports et apparaît sur Activity. Settings → Live helpers → After a live.

### Comment mettre une barre d'objectif, un classement ou les cadeaux récents dans OBS ?
Settings → Live helpers → **Overlays for OBS**, puis redémarrez l'application. Ouvrez `http://127.0.0.1:8765/` pour les adresses (barre d'objectif, classement, cadeaux récents, sondage et gagnant) et ajoutez-en une comme source Navigateur. Elles ne fonctionnent que sur ce PC et utilisent vos couleurs de marque.

### Comment voir ce qu'il me reste après la plateforme et mon agence ?
Settings → Goals & reports → Take-home : fixez la part de la plateforme et les frais de l'agence. Analytics → Overview montre alors le net perçu à côté de la valeur estimée.

### L'objectif du live peut-il monter tout seul ?
Oui. Settings → Goals & reports → « Raise the live goal when it is reached », avec le pas et une limite facultative.

### Comment écrire à un soutien devenu silencieux ?
Clic droit sur lui → **Copy a message for them**. Votre propre modèle est rempli et copié ; collez-le là où vous voulez l'envoyer. L'application n'envoie rien.

### Les publications font-elles monter le live suivant, et quel écart marche le mieux ?
Analytics → Posts → **Posts and lives** compare le live qui suit chaque publication à votre norme, et montre quel écart entre la publication et le passage en live a le mieux marché, avec le nombre de publications sur lequel cela repose.

### Comment me comparer à un autre animateur ?
Analytics → Reports → **Rival**. Choisissez le rival dans Settings → Goals & reports, ou laissez vide pour l'animateur surveillé avec qui vous partagez le plus de spectateurs. Il liste aussi ses donateurs qu'on n'a jamais vus dans vos lives.

### Qu'est-ce que la prévision ?
Analytics → Overview → **Forecast** estime les diamants pour les heures où vous prévoyez de passer en live, à partir de vos lives récents, avec une fourchette probable. C'est une estimation, pas une promesse.

### Comment masquer le spam et signaler des mots dans le co-pilot ?
Settings → Live helpers → Spam and warn words. Un message répété trop souvent est écarté des listes. « My warn words » est votre propre liste ; elle ne dit rien des règles de TikTok.

### Qu'est-ce que la vue modérateur ?
Le co-pilot sans chiffres d'argent, pour quelqu'un qui aide dans la salle. Vous pouvez aussi choisir quels panneaux il affiche.

### L'application peut-elle lire les cadeaux à voix haute pendant mon live ?
Oui, tant que le co-pilot est ouvert pour ce live. Cliquez sur le bouton haut-parleur dans le co-pilot. Choisissez ce qui est dit et le plus petit cadeau qui mérite une ligne. Cela s'entend sur votre PC seulement ; rien n'est envoyé au live. Fermez le co-pilot et cela s'arrête. Un PC sans voix installée joue de courts sons à la place.

### Comment organiser un tirage au sort équitable ?
Co-pilot → Giveaway. Fixez la règle, lisez-la à voix haute et appuyez sur Draw. Le gagnant est choisi par la source aléatoire sécurisée de l'ordinateur. « Copy proof » donne l'heure, la règle, le nombre de participants et le gagnant. Un nouveau tirage est enregistré comme un nouveau tirage.

### L'application peut-elle publier un sondage ou un gagnant dans le chat ?
Non. L'application ne fait que lire un live. L'onglet Poll montre une phrase à dire à voix haute, puis compte un vote par personne depuis le chat, tant que le co-pilot est ouvert avec le sondage en cours.

### Comment être rappelé avant un live que j'ai prévu ?
Menu du co-pilot → **Before you go live…**, ou le bouton **Before you go live** sur la page Live du compte → Weekly plan. Ajoutez vos créneaux. L'alerte arrive 15 minutes avant ; changez cela à côté de « Remind me ». Elle n'arrive que pendant que l'application tourne.

### D'autres outils peuvent-ils réagir aux gros cadeaux ?
Settings → Live helpers → Gift-tier triggers. Une ligne est écrite dans `Triggers/events.jsonl` dans le dossier de données quand un cadeau atteint un palier, et envoyée à `/api/events` quand les overlays sont activés. Ce PC seulement.

---

## 21. Travailler en équipe

### Comment laisser un aide utiliser l'appli mobile ?
Settings → Phone app → **People who can connect**. Tapez son nom, choisissez **Full access** ou **View only**, et appuyez sur **Add a person**. Un lien et un code sont affichés une seule fois : la personne scanne le code, ou vous lui envoyez le lien. Elle doit être sur le même réseau que le PC. Ne donnez à personne votre propre code. Voir [Le partager avec des aides](phone.md#share-it-with-helpers-a-link-for-each-person).

### Que peut voir un aide en lecture seule ?
Tout ce que voit une personne en accès complet : lives, chat, cadeaux, soutiens, enregistrements, statistiques et notes de passation. View only limite ce qu'une personne peut modifier, pas ce qu'elle peut voir. Elle ne peut pas mettre en pause, enregistrer, ajouter un compte ni, sauf si vous l'autorisez, écrire des notes.

### Qui peut lire mes notes sur les spectateurs ?
Vous seul, sur le PC, tant que vous n'activez pas Settings → Phone app → **Show notes about viewers in the phone app**. C'est désactivé par défaut. Une fois activé, tous ceux qui sont jumelés avec l'appli mobile peuvent les lire, et ceux qui ont l'accès complet peuvent les écrire. Les notes de passation d'un compte sont différentes : tous ceux qui sont jumelés peuvent toujours les lire.

### Comment arrêter un seul aide ?
Settings → Phone app → People who can connect → la corbeille à côté de son nom. Son lien cesse de fonctionner et un téléphone qu'il a ouvert est coupé en quelques secondes. Personne d'autre n'est affecté. **New link** lui donne un nouveau lien et met fin à l'ancien.

### Comment envoyer à l'animateur un rapport d'un live ?
Ouvrez le live passé et appuyez sur **Report** (ou Analytics → Host → Broadcasts → Export → **Report to send to the host…**). Save HTML donne un seul fichier qui s'ouvre dans n'importe quel navigateur et s'imprime en PDF ; Copy text donne la même chose pour une application de messagerie. Il nomme des spectateurs et leurs cadeaux, donc envoyez-le seulement aux personnes qui doivent le voir.

### Les alertes peuvent-elles aller au Discord ou au Telegram de mon équipe ?
Oui, avec votre propre webhook Discord ou bot Telegram : Settings → Notifications → Alerts for a team. Collez un lien de webhook Discord, ou un jeton de bot Telegram et un identifiant de discussion, activez-le et envoyez un test. Choisissez quelles alertes vont là dans le tableau Events.

### Qu'envoie une alerte Discord ou Telegram, et qui la voit ?
Seulement le texte des alertes que vous avez cochées : le compte, ce qui s'est passé et parfois le nom ou les mots d'un spectateur. Elle va à Discord ou à Telegram, et tous ceux de ce canal ou de cette discussion peuvent la lire. Rien n'est envoyé tant que le canal est désactivé.

### Mon lien de webhook Discord ou mon jeton de bot Telegram est-il en sécurité dans l'application ?
Il est gardé dans le fichier de réglages de ce PC, saisi masqué et jamais écrit dans le journal. L'application ne l'envoie qu'aux adresses propres à Discord et à Telegram. Traitez-le comme un mot de passe ; s'il fuit, supprimez le webhook ou révoquez le jeton.

### Sur quoi une équipe devrait-elle s'accorder ?
Qui peut voir les noms et les cadeaux des spectateurs, où sont envoyés les rapports et les alertes, et qui supprime les fichiers après usage. Une courte liste est dans [Confidentialité quand une équipe l'utilise](phone.md#part-3-privacy-when-a-team-uses-it).
