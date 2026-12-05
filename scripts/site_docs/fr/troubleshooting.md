# Dépannage

## Commencez ici : trois vérifications qui règlent la plupart des problèmes

1. **Regardez Logs.** About → **Open logs** (ou Ctrl+Shift+G) dit ce qui a échoué et pourquoi, en mots simples. Les fichiers sont dans `<data folder>\Logs`.
2. **Regardez le bas de la barre latérale.** Elle dit si l'application surveille, est en pause, hors ligne, ou limitée par TikTok.
3. **Vérifiez la version.** **About** l'affiche et a le bouton de mise à jour. Beaucoup de pannes sont déjà corrigées dans la dernière version.

Trouvez votre problème ci-dessous selon l'endroit où il se produit. Chaque ligne dit ce que vous voyez, pourquoi, et que faire.

- [Installation et démarrage](#installing-and-starting)
- [Langue](#language)
- [Connexion à TikTok](#connecting-to-tiktok)
- [Alertes sur le PC](#alerts-on-the-pc)
- [Alertes sur votre téléphone](#alerts-on-your-phone)
- [L'application téléphone](#the-phone-app)
- [Enregistrement](#recording)
- [Visionnage et replay](#watching-and-replay)
- [Personnes, listes et chiffres](#people-lists-and-numbers)
- [Stockage](#storage)
- [Mises à jour](#updating)
- [Sur un Mac](#on-a-mac)
- [Réinitialiser les réglages](#reset-the-settings)
- [Signaler un problème](#report-a-problem)

## Installation et démarrage

| Ce que vous voyez | Pourquoi | Que faire |
|---|---|---|
| Une boîte bleue : **Windows protected your PC** | L'installateur n'est pas signé avec un certificat payant, Windows vous prévient donc comme pour tout nouveau programme d'un petit développeur | Cliquez sur **More info**, puis **Run anyway**. Vous pouvez vérifier le fichier d'abord : voir « Check your download » sur la [page de téléchargement](https://tthostkit.github.io/download.html). |
| La ligne PowerShell a tout téléchargé, puis rien n'a été installé | Une ancienne copie de la ligne d'installation ne pouvait pas lancer sa configuration sur un PC avec la stratégie de scripts par défaut de Windows | Relancez la même ligne : elle démarre maintenant la configuration d'une façon que cette stratégie autorise, et dit clairement si une étape échoue. |
| L'installation semble bloquée depuis des minutes | La première installation télécharge les composants dont l'application a besoin | Laissez faire. Elle a besoin d'Internet et prend en général quelques minutes. |
| L'application ne démarre pas | Ses fichiers ou ses paquets sont abîmés | Relancez l'installateur ; il répare l'application et garde vos données et réglages. Puis regardez `Logs\tthostkit.log`. |
| L'icône du Bureau ne fait rien, ou il y en a deux | Votre Bureau est partagé entre des PC par OneDrive, et l'icône a été créée sur un autre PC | Utilisez l'icône nommée **TT HostKit (this PC's name)**, ou l'entrée du menu Démarrer. Depuis la version 2.0.6, l'installateur donne à chaque PC sa propre icône. |
| L'application s'ouvre mais ne montre aucun compte ni donnée | Elle lit un autre dossier de données | Settings → Storage → **Data folder** : vide veut dire le dossier par défaut. Pointez-le de nouveau vers le dossier qui contient vos données et redémarrez. |
| Une page que j'utilisais a disparu du menu | Elle a été masquée avec **Show these areas** | Settings → Essentials → **Show these areas** : réactivez-la. Rien n'a été supprimé. |
| Logs n'est pas dans le menu | Il est passé dans About | About → **Open logs**, ou Ctrl+Shift+G. |
| Ctrl+chiffre ouvre une autre page qu'avant | Les chiffres suivent le menu, qui a gagné Recordings | Ctrl+1 à Ctrl+9 sont Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search, Settings ; Ctrl+0 est About. |
| La fenêtre se ferme mais l'application tourne encore | C'est le réglage **Close button hides to tray** | Clic droit sur l'icône de la zone de notification → **Quit**, ou désactivez le réglage dans Settings → General. |

## Langue

| Ce que vous voyez | Pourquoi | Que faire |
|---|---|---|
| L'application est dans une langue que je ne sais pas lire | Une langue a été choisie par erreur, ou l'application a pris la langue du PC | Clic droit sur l'icône de la zone de notification → l'entrée avec le globe qui finit par « · Language » → **English**, la première de la liste. Ou ouvrez Settings → General : le bouton marqué **English** à côté du premier réglage est toujours écrit en anglais. L'application change aussitôt. |
| Les lettres s'affichent en carrés vides | Le PC n'a pas de police pour cette écriture. Windows 11 en a une pour chaque langue de l'application ; un Windows plus ancien peut ne pas en avoir | Revenez à l'anglais comme dans la ligne ci-dessus. Ajouter la langue dans les paramètres Windows → Heure et langue peut installer ses polices ; choisissez-la ensuite de nouveau. Merci de [le signaler](#report-a-problem) avec la langue et votre version de Windows. |
| Une partie du texte est encore en anglais | Le chat, les noms et les noms de cadeaux s'affichent tels que TikTok les envoie ; quelques boutons système (Yes, No, Cancel) et les mots-clés saisis restent en anglais ; l'aide et le site sont en anglais seulement | Normal. Une phrase entière de l'application restée en anglais est une traduction manquante : [signalez-la](#report-a-problem). Voir [Why is some text still in English?](faq.md#why-is-some-text-still-in-english) |
| Une traduction est fausse ou se lit bizarrement | Les traductions ont été faites par machine et n'ont pas encore été relues par des locuteurs natifs | [Signalez-la](#report-a-problem), ou corrigez-la vous-même : voir [A translation is wrong. How do I fix it?](faq.md#a-translation-is-wrong-how-do-i-fix-it) |
| Une fenêtre est restée dans l'ancienne langue après mon changement | Une fenêtre ouverte à part (un replay, le co-pilot, le lecteur de live) garde son texte | Fermez cette fenêtre et rouvrez-la. |
| Une ancienne alerte dans Activity est dans une autre langue | Les alertes sont stockées dans la langue où elles ont été créées | Normal. Les nouvelles alertes utilisent la nouvelle langue. |
| L'application téléphone est dans une autre langue que le PC | Une langue a été choisie sur ce téléphone | Sur le téléphone : More → Language → **Same as the PC**. |
| Un réglage ignore le mot que j'ai saisi | Quand un réglage liste des mots-clés à saisir, il ne comprend que les mots anglais indiqués | Saisissez le mot anglais indiqué dans l'aide d'une ligne du réglage. |

## Connexion à TikTok

| Ce que vous voyez | Pourquoi | Que faire |
|---|---|---|
| La barre latérale dit **Offline - TikTok unreachable** | Le VPN est coupé, ou TikTok est bloqué sur votre réseau | Connectez le VPN, ou configurez un proxy dans Settings → Network. Les vérifications reprennent toutes seules. |
| Un compte affiche **Issue** | Mauvais nom d'utilisateur, compte supprimé ou banni, ou blocage temporaire | Ouvrez le compte pour lire le dernier problème, puis appuyez sur **Check now**. Si le nom d'utilisateur a changé, ajoutez de nouveau le compte sous son nouveau nom. |
| Chaque compte échoue à ses vérifications de profil ou de publications | TikTok a changé son site web | About → **Update download tools**, puis redémarrez. Si cela continue, [signalez-le](#report-a-problem). |
| La barre latérale ou un compte dit **TikTok is limiting checks** | TikTok répond sans données pour le moment, en général après de nombreuses requêtes depuis votre connexion | Rien à faire : ces vérifications se reposent 15 minutes, puis plus longtemps, et reprennent toutes seules. Un repos est mémorisé si vous redémarrez l'application, redémarrer ne le raccourcit donc pas. Les lives, le chat et l'enregistrement continuent en général de fonctionner. Si cela se répète, augmentez les intervalles dans Settings → Monitoring. |
| Trop de requêtes, ou pages de vérification anti-robot | Les intervalles sont trop courts pour le nombre de comptes | Augmentez les intervalles dans Settings → Monitoring. |
| **Add account** dit « Not a username » | Seuls les @usernames et les liens tiktok.com/@name sont acceptés | Collez le nom d'utilisateur (lettres, chiffres, _ et ., 2 à 24 caractères) ou le lien du profil. Un lien vers une vidéo ou un lien de partage ne convient pas. |
| Un compte dit qu'il **is private now** | Son propriétaire l'a rendu privé | Rien ne peut être lu tant qu'il est privé. L'application continue de vérifier discrètement et reprend s'il redevient public. |

## Alertes sur le PC

| Ce que vous voyez | Pourquoi | Que faire |
|---|---|---|
| Aucune fenêtre contextuelle | Ne pas déranger ou Focus de Windows est activé, ou les notifications sont coupées pour cette application | Paramètres Windows → Système → Notifications → **TT HostKit** : On. Dans l'application, vérifiez Settings → Notifications et que **Quiet** en bas de la barre latérale n'est pas activé. |
| Aucune fenêtre contextuelle pour un compte | Les alertes sont coupées pour ce compte | Ouvrez le compte → ses réglages → **Alerts on**. |
| Les fenêtres contextuelles arrivent mais sans son | **Toast sound** est coupé, ou le son est réglé sur aucun | Settings → Notifications → **Toast sound** et **Which sound**. |
| Mon propre fichier son ne se joue pas | Le fichier a été déplacé ou n'est pas un .wav | Choisissez-le de nouveau dans Settings → Notifications → **My own sound file**. Un fichier manquant revient au son Windows. |
| Rien n'arrive la nuit | Heures calmes | Settings → Notifications → **Quiet**. |
| Les alertes vocales ne disent rien | Le co-pilot est fermé, les alertes vocales sont coupées ou en sourdine, ou le PC n'a aucune voix installée | Les alertes vocales ne fonctionnent que tant que le co-pilot est ouvert pour ce live. Cliquez sur le bouton haut-parleur du co-pilot. Sans voix installée, choisissez des sons, ou ajoutez une voix dans les paramètres vocaux de Windows. |
| Rien n'arrive dans Discord ou Telegram | Le canal est coupé, le lien ou le token est faux, ou cette alerte n'est pas cochée | Settings → Notifications → **Alerts for a team** → **Send a test message**. Puis cochez l'alerte dans la colonne Discord ou Telegram du tableau Events, sous Advanced. Do not disturb, les heures calmes et le « Alerts on » d'un compte les retiennent aussi. |

## Alertes sur votre téléphone

Le guide complet, avec la mise en place, est [TT HostKit sur votre téléphone](phone.md#part-1-phone-alerts).

| Ce que vous voyez | Pourquoi | Que faire |
|---|---|---|
| Le test n'arrive jamais | Le téléphone n'est pas abonné à ce canal | Settings → Notifications : scannez de nouveau le code dans l'application ntfy, activez **ntfy push to phone**, appuyez sur **Send test to phone**. |
| Le test arrive, pas les vraies alertes | L'interrupteur téléphone de cet événement est coupé | Settings → Notifications : activez la colonne téléphone pour les événements voulus. |
| Les alertes arrivent en retard sur Android | Le téléphone met ntfy en veille pour économiser la batterie | Réglages Android → Applications → ntfy → Batterie → **Unrestricted**. |
| Les alertes se sont arrêtées après **New topic** | Le téléphone écoute encore l'ancien canal | Scannez le nouveau code. |

## L'application téléphone

Le guide complet, avec le jumelage, est [TT HostKit sur votre téléphone](phone.md#part-2-the-phone-app).

| Ce que vous voyez | Pourquoi | Que faire |
|---|---|---|
| La page ne se charge jamais sur le téléphone | Réseaux différents, le pare-feu, ou un VPN | Même Wi-Fi que le PC (pas les données mobiles, pas un réseau invité). Autorisez **Python** sur les réseaux **Private** dans le pare-feu Windows. Si le PC utilise un VPN, activez son « allow local network access ». |
| **Pair this phone** apparaît | Ce téléphone n'a pas de clé, ou la clé a été changée | Scannez le code dans Settings → Phone app. |
| Cela marchait hier, pas aujourd'hui | Le PC est en veille, l'application est fermée, ou l'adresse du PC a changé | Réveillez le PC, ouvrez l'application, scannez de nouveau le code. |
| Settings dit **could not start on this port** | Un autre programme utilise le port | Settings → Phone app → **Port** : essayez 8788. |
| Une aide voit **View only** et aucun bouton | Elle a été ajoutée avec un accès en lecture seule | Settings → Phone app → People who can connect → **Full access** à côté de son nom. |
| Les notes sur les spectateurs ne s'affichent pas sur le téléphone | Elles restent sur le PC tant que vous ne les partagez pas | Settings → Phone app → Advanced → **Show notes about viewers in the phone app**. Toutes les personnes jumelées pourront alors les lire. |
| **Send to phone** dit « Not ready to send » | L'application téléphone est désactivée ou ne tourne pas | Settings → Phone app : activez-la et jumelez le téléphone une fois. |
| Un enregistrement ne se lit pas sur le téléphone | Ce n'est pas un MP4, ou le téléphone ne sait pas le décoder | Settings → Live → **Recording format** → MP4 pour les futurs enregistrements. Lisez celui-ci sur le PC. |

## Enregistrement

| Ce que vous voyez | Pourquoi | Que faire |
|---|---|---|
| L'enregistrement ne démarre pas | ffmpeg est absent | Lancez `winget install Gyan.FFmpeg` dans PowerShell, ou indiquez son chemin dans Settings → Live. Sur un Mac : `brew install ffmpeg`. |
| L'enregistrement ne démarre pas dans la copie du Microsoft Store | La copie du Store n'installe jamais ffmpeg elle-même | Lancez `winget install Gyan.FFmpeg` une fois dans PowerShell, puis redémarrez l'application. |
| Les lives ne sont pas enregistrés tout seuls | Auto-record est coupé | Settings → Live → **Auto-record lives**, ou activez-le pour un compte dans les réglages de ce compte. Recordings → **Status and missed lives** dit quels comptes sont enregistrés et pourquoi les autres ne le sont pas. |
| Je ne sais pas si un live a été enregistré | L'application tient une liste | Recordings → **Status and missed lives** liste chaque live qui n'a pas été enregistré ou ne l'a été qu'en partie, avec la raison, et les moments où l'application n'a pas pu regarder. |
| « May have been missed » est listé, mais personne n'était en live | L'application sait seulement qu'elle n'a pas pu regarder pendant vingt minutes ou plus | Rien à faire. Cela vous dit quand l'application ne surveillait pas, pas qu'un live a eu lieu. |
| Un enregistrement s'arrête au bout de quelques heures | La durée maximale d'enregistrement a été atteinte | Settings → Live → **Maximum recording length**. Elle peut être réglée par compte. |
| D'anciens enregistrements disparaissent | **Recordings to keep per account** est réglé, ou une règle de nettoyage les supprime | Settings → Live : 0 les garde tous. About → Manage data montre les règles de nettoyage. Marquez un enregistrement **Keep for ever** sur la page Recordings et rien ne le supprimera. |
| **Clip with captions…** est absent, ou dit que ffmpeg ne peut pas le faire | Le live n'a pas d'enregistrement, ou ce ffmpeg n'a pas de filtre de sous-titres | Les clips demandent un enregistrement de ce passage. Installez le ffmpeg complet : `winget install Gyan.FFmpeg`. |
| Les enregistrements sont très gros | Ils sont gardés exactement comme TikTok les a envoyés | Settings → Live → **Make recordings smaller**. L'application réduit chacun après le live. |
| Un live n'a pas été enregistré et Logs montre une erreur d'une ancienne version | La copie installée est périmée | About → mise à jour, ou lancez le dernier installateur. |

## Visionnage et replay

| Ce que vous voyez | Pourquoi | Que faire |
|---|---|---|
| Le lecteur affiche **Can't play this stream** | L'adresse du flux a expiré, ou le live est terminé | Fermez le lecteur et rouvrez-le. |
| Le replay a le chat mais pas de vidéo | Ce live, ou cette partie, n'a pas été enregistré | Activez auto-record pour garder la vidéo à l'avenir. Le chat, les cadeaux et les chiffres sont sauvegardés pour chaque live que l'application rejoint (Settings → Live → **Auto-connect to live chat**). |
| Un invité s'affiche comme **Guest #123456** | TikTok ne donne les invités que sous forme de numéros | Le nom se remplit dès qu'ils écrivent, aiment ou entrent au classement, puis dans tous les lives suivants. |
| La barre de battle affiche **Host 1234**, pas un nom | L'application a rejoint en pleine battle ; TikTok nomme les hôtes au début d'une battle | Les noms apparaissent au début de la battle suivante et sont mémorisés pour ce live. |
| Aucun score de battle ou de jeu dans le replay d'un ancien live | Les scores n'étaient pas sauvegardés avant les versions 1.4.0 (battles) et 1.5.0 (points multi-invités) | Les lives sauvegardés depuis les ont. |
| La fenêtre scintille à la première ouverture de Browse | Une ancienne version | Mettez à jour : cela a été corrigé dans la 2.0.3. |

## Personnes, listes et chiffres

| Ce que vous voyez | Pourquoi | Que faire |
|---|---|---|
| La liste d'abonnés est plus courte que le nombre du profil | TikTok ne remet qu'une partie d'une grande liste, environ 10 000 personnes | Normal. L'application garde toutes les personnes reçues et ne marque personne comme parti sauf si presque toute la liste est revenue. |
| Une liste s'arrête à 100 lignes | Les longues listes se chargent 100 par 100 | Appuyez sur **Show more** sous la liste. |
| Les chiffres d'argent semblent faux | La valeur d'un diamant est une estimation que vous pouvez régler | Settings → Insights & clips → **Value of one diamond** et **Currency symbol**. Chaque compte peut avoir les siens. |
| Une vue d'analytics dit qu'il n'y a rien à montrer | Aucun live dans la période choisie | Choisissez une période plus longue en haut d'Analytics. |
| Des boutons ou onglets d'Analytics manquent | La fenêtre est étroite | Ils sont sous **More**, **More views** ou **More lenses** à la fin de chaque rangée. |
| Un fichier TikTok Studio importe de mauvais chiffres | L'application a mal deviné une colonne ; les noms de colonnes de TikTok varient | **Remove imported numbers…**, importez de nouveau, et réglez vous-même chaque colonne dans l'aperçu. |
| Un panneau est écrasé en une bande fine | Une ancienne séparation enregistrée | Faites glisser l'espace entre les panneaux. Depuis la 2.2.0, un panneau écrasé n'est plus mémorisé. |

## Stockage

| Ce que vous voyez | Pourquoi | Que faire |
|---|---|---|
| Le disque se remplit | Les enregistrements s'accumulent | About → **Manage data** : supprimez les enregistrements plus vieux qu'un nombre de jours, ou plafonnez leur taille totale. Voir aussi **Make recordings smaller** et **Recordings to keep per account**. |
| J'ai supprimé un compte mais ses fichiers restent | La case **Also remove its library** est restée décochée à la suppression | Les fichiers sont dans le dossier de données sous Recordings, Downloads et ChatLogs, dans un dossier portant le nom du compte. Supprimez ces dossiers, ou ajoutez de nouveau le compte et supprimez-le avec la case cochée. |
| Un message dit que la **database was restored from a backup** | Le fichier qui contient les listes (comptes, lives, activité) était abîmé, par exemple par une coupure de courant ou un disque plein | Rien à faire. La copie quotidienne la plus récente a été mise à sa place et le fichier abîmé a été gardé à côté. Les enregistrements et les fichiers de chat sont séparés et ne sont pas touchés ; ce qui a été ajouté aux listes après la copie de ce jour manque. |
| Je veux une copie plus ancienne de la base de données | L'application en garde une par jour pendant une semaine | Fermez l'application. Dans le dossier de données, `Backups` contient un fichier par jour, avec la date dans son nom (`tthostkit-<date>.sqlite3` ; une copie faite avant la version 2.2 commence par un ancien nom et fonctionne pareil). Copiez celui que vous voulez par-dessus `tthostkit.sqlite3` dans le dossier de données, puis démarrez l'application. |
| `Backups` contient une paire de fichiers finissant par `-wal` et `-shm` que je n'ai pas faits | Une autre copie de l'application, démarrée alors qu'elle voyait un dossier de données vide, a laissé ses fichiers annexes à côté de votre base | Rien à faire. Depuis la version 2.2.1, l'application déplace ces fichiers annexes dans `Backups` et ouvre votre base sans eux, car ouvrir les deux ensemble pouvait la vider. Rien n'est supprimé, et les fichiers annexes de votre base sont laissés tranquilles. |
| La base s'appelle `tthostkit.sqlite3` et le journal `tthostkit.log`, pas les anciens noms | La version 2.2 les a renommés | L'application renomme les anciens fichiers à son premier démarrage après la mise à jour. Si un fichier est utilisé à ce moment-là, elle réessaie au démarrage suivant ; rien n'est perdu entre-temps. |
| Je veux tout sur un autre disque | Le dossier de données peut être déplacé | Fermez l'application, déplacez le dossier, puis réglez Settings → Storage → **Data folder** sur son nouvel emplacement. |
| Je veux tout sur un autre PC | Il existe un outil pour cela | Settings → Storage → **Move to another PC**. Il copie une fois et remplace les listes de l'autre PC ; il ne fusionne pas. |
| Après l'import d'un fichier d'un autre PC, les anciennes listes ont disparu | L'import remplace les comptes, lives, publications, activité et personnes | La base d'avant est dans `Backups` du dossier de données, avec « replaced » dans son nom. Fermez l'application et copiez-la par-dessus `tthostkit.sqlite3` pour revenir en arrière. Les enregistrements et les fichiers de chat n'ont pas été touchés. |

## Mises à jour

| Ce que vous voyez | Pourquoi | Que faire |
|---|---|---|
| Le bouton de mise à jour échoue | Le téléchargement a été interrompu ou ne correspondait pas à sa somme de contrôle, ou un paquet n'a pas pu être installé | Rien n'est perdu : une mise à jour échouée remet l'ancienne version. Réessayez, ou lancez le dernier installateur. |
| « This release is not signed with the project's key; nothing was installed » | L'application vérifie la signature de chaque mise à jour et celle-ci n'en a aucune, ou une mauvaise | Rien n'a été installé et rien n'est perdu. Réessayez plus tard. Si cela persiste, n'installez pas cette version à la main : [signalez-le](#report-a-problem). |
| L'application est revenue à l'ancienne version après la mise à jour | La nouvelle version n'a pas pu démarrer sur ce PC, l'application a donc annulé la mise à jour | Elle ne réinstallera pas cette version d'elle-même avant une semaine. Regardez Logs pour la raison et [signalez-le](#report-a-problem) ; **Install and restart** sur la page About réessaie quand vous le choisissez. |
| L'application montre encore l'ancienne version | Elle n'a pas redémarré | Clic droit sur l'icône de la zone de notification → **Quit**, puis rouvrez l'application. |

## Sur un Mac

La version Mac est une bêta qui n'a pas encore été essayée sur un vrai Mac. Voir [Can I use it on a Mac?](faq.md#can-i-use-it-on-a-mac)

| Ce que vous voyez | Pourquoi | Que faire |
|---|---|---|
| « No Mac download for this chip yet » | Cette version n'a pas de fichiers Mac | Utilisez la dernière version ; les fichiers Mac sont inclus depuis la 2.0.6. |
| L'application ne s'ouvre pas sur un Mac Apple silicon | Le build est pour Intel et demande Rosetta | Dans Terminal : `softwareupdate --install-rosetta` |
| L'enregistrement ne démarre pas | ffmpeg n'est pas installé | Dans Terminal : `brew install ffmpeg` (Homebrew est sur brew.sh). |
| L'enregistrement de l'application échoue, ou l'image est noire | Le Mac n'a pas reçu l'autorisation d'enregistrer l'écran | System Settings → Privacy & Security → Screen Recording → autorisez TT HostKit, puis redémarrez. |
| Un .dmg téléchargé est bloqué | Il n'est pas signé | Installez avec la ligne Terminal à la place. |
| L'application s'est fermée toute seule en quittant le mode présentation | Corrigé dans la 2.2.3 | Mettez à jour vers la dernière version. Cela n'a été vu que dans des vérifications Mac automatisées. |

## Réinitialiser les réglages

Fermez l'application, renommez `%APPDATA%\TTHostKit\settings.json` (sur un Mac : `~/Library/Application Support/TTHostKit/settings.json`), et redémarrez l'application. Vos comptes, enregistrements et historique ne sont pas dans ce fichier et ne sont pas touchés.

## Signaler un problème

[Ouvrez un ticket](https://github.com/tthostkit/tthostkit/issues/new/choose) et indiquez :

1. la version de l'application, depuis **About** ;
2. Windows ou Mac, et sa version ;
3. ce que vous avez fait, ce que vous attendiez, et ce qui s'est passé à la place ;
4. les 50 dernières lignes de `Logs\tthostkit.log`. Retirez les noms d'utilisateur que vous ne voulez pas rendre publics.
