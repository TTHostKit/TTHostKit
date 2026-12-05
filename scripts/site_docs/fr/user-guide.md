# Guide d'utilisation

Toutes les pages de TT HostKit, de haut en bas du menu. Pour des réponses tâche par tâche (« comment faire… ? »), voir la [FAQ](faq.md).

## Sommaire

1. [S'orienter](#getting-around)
2. [Dashboard](#dashboard)
3. [Live](#live)
4. [Browse](#browse)
5. [Accounts](#accounts)
6. [Recordings](#recordings)
7. [Activity](#activity)
8. [Analytics](#analytics)
9. [Le co-pilote et les outils pour un live](#the-live-co-pilot-and-tools-for-a-live)
10. [Search](#search)
11. [Capturer et partager](#capture-and-share)
12. [Settings](#settings)
13. [L'application mobile](#the-phone-app)
14. [Travailler en équipe](#working-with-a-team)
15. [About et Logs](#about-and-logs)
16. [Gestion des données](#data-management)
17. [Icône de la barre d'état](#tray-icon)
18. [Raccourcis clavier](#keyboard-shortcuts)
19. [Se connecter à TikTok (facultatif)](#signing-in-to-tiktok-optional)
20. [Ce que les chiffres couvrent et ne couvrent pas](#what-the-numbers-do-and-do-not-cover)
21. [Les données des autres](#other-peoples-data)

## S'orienter

### Le menu

Le menu à gauche a deux groupes. **Monitor** : Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search. **App** : Settings et About. Au-dessus, **Jump to…** trouve tout en tapant.

En bas de la barre latérale, une carte indique ce que fait l'application (Watching, Someone is live, Recording, Paused, Offline ou Do not disturb) et combien de comptes sont en live et enregistrés. Dessous, quatre boutons :

| Bouton | Ce qu'il fait |
|---|---|
| **Pause** / **Resume** | Arrête et relance toutes les vérifications |
| **Capture** | Ouvre le menu Capture : capture d'écran, enregistrement, mode présentation |
| **Quiet** | Ne pas déranger : les vérifications continuent, les alertes s'arrêtent |
| **Light** / **Dark** | Change le thème |

L'épingle en haut de la barre latérale la garde ouverte ou la laisse se réduire à des icônes ; réduite, elle s'ouvre quand vous la pointez.

Vous pouvez retirer du menu les parties que vous n'utilisez jamais : voir [Show these areas](#show-these-areas).

**Menu à gauche ou à droite.** Le bouton à côté de l'épingle, en haut du menu, le déplace de l'autre côté. Le même choix se trouve dans Settings → General → **Sidebar side** : Left, Right ou Follow the language (à droite pour l'arabe et l'ourdou, à gauche pour toutes les autres langues). Il change aussitôt, sans redémarrage.

### Back and Forward

*Modifié dans la 2.3.1 (5 décembre 2026) : la rangée des pages précédentes a disparu ; faites un clic droit sur **Back** pour les pages récentes. Quand un seul compte est choisi, le début de la barre l'indique ("Showing @… only") avec **Show all accounts**. Le réglage de la barre Back et Forward ne masque plus que Back et Forward : le sélecteur de compte reste toujours.*

Une barre en haut de chaque page montre d'où vous venez : les dernières pages, puis la page affichée en gras. Cliquez sur une page précédente pour y retourner directement. **Back** et la flèche vers l'avant sont en haut à droite. Chaque page revient comme vous l'avez laissée : le même compte, le même onglet et le même endroit dans la page. **Alt+Left** et **Alt+Right**, ainsi que les boutons latéraux précédent et suivant d'une souris, font de même (dans Browse, ces boutons reculent et avancent dans la page web). Settings → General → **Back and Forward bar** masque la barre ; les touches et les boutons de la souris fonctionnent toujours.

### Un compte, ou tous

*Modifié le 5 décembre 2026, après la 2.3.0 : Activity, Recordings, Search et Analytics n'ont plus leur propre case de compte ; le sélecteur en haut est le seul. Tant qu'il indique All accounts, Analytics nomme à côté de son titre le compte affiché.*

Le **sélecteur de compte** en haut de chaque page, à côté de Back, indique de qui l'application montre les chiffres : **All accounts**, ou un seul compte. Choisissez-en un et chaque page le suit : les cartes et compteurs du Dashboard, Activity, Recordings, Search, la liste de la page Live et Analytics. Le sélecteur est en surbrillance tant qu'un compte est choisi, et le **✕** à côté revient à tous les comptes. Choisir un compte dans la zone de compte de Activity, Recordings, Search ou Analytics règle aussi le sélecteur. La page Accounts garde toute sa liste et montre le compte choisi. Les alertes arrivent toujours pour tous les comptes. Le choix est retenu à la fermeture de l'application.

### Quatre habitudes valables partout

1. **La flèche et les trois points.** Dans un tableau, chaque ligne a une flèche à son extrémité qui l'ouvre et trois points qui ouvrent son menu. Le double-clic et Entrée l'ouvrent aussi. Un simple clic ne fait que sélectionner la ligne.
2. **Clic droit.** Chaque compte, personne, live passé et entrée d'activité a un menu avec tous les moyens d'y accéder. C'est le même menu que celui des trois points.
3. **Ctrl+K.** « Jump to… » trouve tout compte, spectateur, abonné, page ou action pendant que vous tapez.
4. **Survol.** Chaque bouton et chaque réglage a une info-bulle d'une ligne.

![Jump to anything](images/dark_jump.png)

### Listes et tableaux

Les longues listes montrent 100 lignes à la fois, avec **Show more** en dessous. Les pages se réorganisent pour tenir dans une petite fenêtre : les rangées de boutons passent à la ligne et les panneaux côte à côte s'empilent.

**Les personnes ont leur photo** à côté de leur nom dans chaque tableau, ou leur initiale quand aucune photo n'a été enregistrée. Les mots qui classent une ligne dans une catégorie, comme « regular », « rising », « finished » ou « above », sont dessinés en petites étiquettes colorées. Un tiret (–) signifie que l'application n'a pas de chiffre, pas qu'il vaut zéro.

**Exportez n'importe quelle liste.** Faites un clic droit sur une liste ou un tableau et choisissez **Export this list (CSV)** ou **Copy this list**. La liste entière est enregistrée, pas seulement les lignes affichées, dans le dossier `Exports`. Beaucoup de listes ont aussi un bouton **Export**.

**La couleur dit où se situe un chiffre.** Un chiffre qui porte un jugement est dessiné dans sa couleur, et le mot reste toujours à côté : vert pour au-dessus de votre habitude, une hausse (« +12% ») ou une publication qui décolle, rouge pour en dessous de votre habitude ou une baisse (« −8% »). Les cartes de chiffres du Dashboard et d'Analytics ont aussi un bord et un nombre colorés : sur le Dashboard, rouge quand un compte est en live ou qu'un compte ne peut pas être vérifié, ambre quand autre chose demande votre attention, vert quand tout va bien et que des enregistrements ont été faits ; dans Analytics, vert ou rouge selon l'écart avec la période précédente.

**Des lignes entières seulement.** Une ligne qui ne tient pas entièrement au bord haut ou bas d'un tableau ou d'une liste n'est pas dessinée avant de tenir, et la molette s'arrête au bord d'une ligne. Un tableau plus large que son panneau défile latéralement, et pointer une cellule dont le texte est coupé affiche le texte entier.

**Trier et dimensionner.** Cliquez sur un en-tête de colonne pour trier toute la liste (encore pour inverser, une troisième fois pour annuler). Faites glisser le bord d'un en-tête pour dimensionner une colonne, et l'espace entre deux panneaux pour les redimensionner. L'application retient où vous avez laissé un séparateur.

**Details.** Clic droit sur une ligne → **Details** pour voir ce qu'il y a derrière ses chiffres : les cadeaux et commentaires d'une personne, qui a envoyé un cadeau, ce qui s'est passé dans un temps fort, comment une battle s'est déroulée.

![Details: one person's gifts in a live](images/dark_details.png)

### Comptes épinglés

Ouvrez un compte et appuyez sur **Pin**, ou faites un clic droit dessus n'importe où → **Pin to the top of every list**. Un compte épinglé passe en premier dans chaque liste de comptes de l'application, avec une petite épingle à côté de son nom. Épinglez-en autant que vous voulez ; **Unpin** depuis les mêmes endroits.

## Dashboard
![Dashboard](images/dark_dashboard.png)

Votre écran d'accueil. Il vous salue et a en haut à droite **Customise**, **Add account** et **Check all**.

*Modifié dans la 2.3.1 (5 décembre 2026) : **Needs attention** indique **All good** quand rien ne demande d'attention, et un clic sur **Live right now**, **Recorded** ou **New posts** ouvre Live, Recordings ou Activity. **Check all** est désormais un bouton ordinaire.*

**Quatre compteurs** viennent d'abord : en live en ce moment, enregistrés en 7 jours, nouvelles publications en 7 jours, et le nombre de choses qui demandent votre attention. Pointez **Needs attention** pour lire de quoi il s'agit.

Dessous, la page est un ensemble de sections. Une section n'est là que si elle a quelque chose à montrer.

| Section | Ce qu'elle montre |
|---|---|
| **Live now** | Tous ceux qui sont en live, chacun avec un bouton **Watch**. Clic droit sur une ligne pour le menu du compte. |
| **Recorded and missed** | Les enregistrements les plus récents avec leur durée et leur taille ; cliquez sur l'un pour le lire avec son chat. Dessous, tout live des 7 derniers jours qui n'a pas été enregistré, avec la raison. |
| **Last live against usual** | Pour chaque compte, les diamants, le pic de spectateurs et la durée de son dernier live terminé, marqués above, below ou as usual. Cliquez sur une ligne pour ouvrir ce live. |
| **This week** | Les diamants, et ce que vous touchez si vous l'avez activé, pour les comptes qui ont reçu des cadeaux ces 7 derniers jours. |
| **Supporters to thank** | Les plus gros donateurs des derniers lives. **Copy thank-you list** copie les noms en texte brut. |
| **Space left** | L'espace libre sur le disque qui contient vos données, avec un avertissement avant que l'enregistrement ne s'arrête, et un bouton **Manage data**. |
| **Follower trend** | Un graphique pour un compte sur 24 heures, 7 jours, 30 jours ou depuis toujours. |
| **Recent activity** | Les derniers événements. Clic droit sur l'un pour rejouer le moment ou ouvrir le compte ; **View all** ouvre Activity. |

« Usual » est la valeur médiane des dix lives précédents de ce compte. Un live compte comme above ou below à partir de 40 % au-dessus ou au-dessous, et avec moins de trois lives précédents, la section dit qu'il n'y en a pas encore assez.

**Customise** masque des sections et change leur ordre : décochez-en une pour la masquer, faites glisser ou utilisez **Move up** et **Move down**. **Reset** dans cette fenêtre remet tout. Le Home de l'application mobile montre les mêmes sections dans le même ordre.

## Live
![Live](images/dark_live.png)

Deux fonctions sur une page : voir qui est en live maintenant, et rejouer les lives passés.

### La liste à gauche
Tous les comptes que vous surveillez. **Live now** vient en premier, avec depuis combien de temps ils sont en live, combien de personnes regardent, et une marque REC pendant l'enregistrement. **Offline** suit, avec la date de leur dernier live et le nombre de leurs lives sauvegardés. Les comptes épinglés ouvrent chaque groupe. Recherche en haut à droite ; clic droit sur un compte pour son menu.

### Regarder un live
Choisissez un compte en live. La vidéo se lit à gauche et les onglets sont à droite. Dans une fenêtre étroite, les onglets passent sous la vidéo. Quand les onglets manquent de place, leurs noms raccourcissent, puis seuls leurs symboles s'affichent ; pointez un symbole pour voir son nom.

| Onglet | Ce qu'il montre |
|---|---|
| Chat | Les commentaires, cadeaux, follows et arrivées au fur et à mesure. Cliquez sur un nom pour le menu de cette personne. |
| Gifts | Tous les cadeaux, le plus récent en premier. |
| Top gifters | Tous ceux qui ont offert un cadeau depuis la connexion de l'application : diamants, cadeaux et part. |
| Ranking | Le classement de TikTok lui-même pour la salle. TikTok envoie son top actuel ; l'application garde tous ceux qu'elle a classés. |
| People | Tous ceux vus dans la salle et ce que chacun a fait. Filtrez par rôle ou cherchez par nom. |
| Guests | Qui est à l'écran avec l'hôte. Les noms apparaissent quand TikTok ou le chat les révèle. |
| Stats | Spectateurs en ce moment, pic, total des spectateurs, durée du live, commentaires, cadeaux, diamants, donateurs, follows et likes. |

![Battle bar: a team battle, one against one, four sides, and a finished battle](images/battle_bars.png)

Au-dessus de la vidéo :

1. **Battle bar.** Pendant une battle : les deux scores, la répartition, le temps restant et les meilleurs soutiens de chaque camp, puis le résultat. Dans une battle par équipes, chaque équipe est un camp, nommé d'après ses hôtes, avec les points de chaque hôte en dessous. Trois camps ou plus s'affichent en liste classée.
2. **Game board.** Dans un live avec plusieurs invités : les points de tous ceux qui sont à l'écran, du meilleur au moins bon, avec l'hôte marqué.

Commandes dans l'en-tête du lecteur : son coupé et volume, **Record**, **Mark** (Ctrl+M) pour repérer un moment, le co-pilote, ouvrir dans Browse, et fermer.

**Before you go live** sur la page Live d'un compte ouvre votre checklist et votre planning de la semaine. Voir [Before you go live](#before-you-go-live).

### Past lives
![Past lives of an account](images/dark_live_past.png)

Choisissez un compte et **Past lives** (c'est la seule vue pour un compte hors ligne). Chaque live sauvegardé est une ligne avec sa date, sa durée, son pic de spectateurs, ses diamants, ses donateurs, ses commentaires et l'existence ou non d'un enregistrement. Cliquez sur un en-tête pour trier et utilisez la zone pour trouver un live. Appuyez sur la flèche au bout d'une ligne (ou double-cliquez, ou Entrée) pour ouvrir le live, et sur les trois points pour son menu.

![A past live's Stats tab](images/dark_pastlive_stats.png)

Un live passé a quatre onglets :

1. **Replay.** L'enregistrement avec tout le reste qui avance en phase. Voir plus bas.
2. **Stats.** Six chiffres clés, un graphique minute par minute, les battles et jeux de ce live, et les temps forts.
3. **Gifts.** Les top gifters, les plus gros cadeaux et les types de cadeaux sur tout le live.
4. **People.** Tous ceux qui ont été vus, les plus actifs dans le chat, les invités et les nouveaux abonnés.

Ouvrez un cadeau, un invité, une battle ou un temps fort dans ces onglets (flèche, ou double-clic) pour amener Replay à ce moment. **Report** crée une page sur ce live à envoyer à l'hôte : voir [A report of a live to send](#a-report-of-a-live-to-send).

### Replay
![Replay with the chat moving in step](images/dark_replay.png)

Replay est disposé comme le lecteur de live, avec les mêmes sept onglets dans le même ordre. Chaque onglet montre le live tel qu'il était au moment lu : Top gifters, Ranking, Guests et Stats changent donc pendant la lecture de l'enregistrement, et la battle bar et le game board apparaissent au-dessus de la vidéo quand ils étaient affichés.

1. **Timeline.** Le violet montre les passages enregistrés. Les repères jaunes sont les plus gros cadeaux, les bleus sont des invités qui arrivent, les rouges marquent le début ou la fin d'une battle. Une légende sous la barre nomme chaque couleur avec un nombre. Pointez près d'un repère et une bulle au-dessus de la barre indique l'heure et ce que c'est ; cliquez pour y aller. Un clic sur un repère démarre trois secondes avant, pour que vous voyiez la scène se produire. Cliquez ailleurs pour aller à ce point, ou faites glisser.
2. **Onglet Chat.** Filtrez par tout, chat, cadeaux, ou follows, invités et battles. Cherchez par mot ou par personne. Cliquez sur une ligne pour y aller. **Follow the video** garde la liste sur le moment en cours.
3. **Commandes.** Lecture, 10 secondes en arrière et en avant, vitesse de 0,5× à 4×, volume, et ouvrir le fichier.
4. **Plusieurs enregistrements** d'un même live sont réunis sur une seule timeline. Là où il n'y a pas d'enregistrement, le chat et les cadeaux continuent sans vidéo.
5. **Aucun enregistrement ?** Replay déroule le chat et les cadeaux sur leur propre horloge.

![The Replay timeline: a caption over a mark, and the colour key under the bar](images/dark_replay_timeline.png)

![Top gifters at the moment being played](images/dark_replay_gifters.png)

**Whole live.** Le dernier onglet est celui qui ne suit pas la vidéo. Il couvre le live du début à la fin :

1. Dix chiffres : durée du live, pic et total des spectateurs, diamants et leur valeur estimée, cadeaux, donateurs, commentaires, nouveaux follows et likes.
2. **What stands out** : le plus gros donateur et sa part, le peu de personnes qui ont donné la moitié des diamants, le plus gros cadeau, la minute la plus animée, et ce qui a été donné pendant les battles.
3. **Top gifters, whole live** : tous ceux qui ont offert un cadeau, classés, avec leur part, leurs cadeaux, leur plus gros cadeau et leur premier cadeau.
4. **How gifting was spread** : la part des 1, 5 et 10 premiers donateurs, les cadeaux par taille, et la part donnée pendant les dix premières et dix dernières minutes.
5. **Biggest gifts**, **Gift types**, le graphique minute par minute, **Battles**, **Games on screen**, **Most active in chat** et **Highlights**.

Ouvrez une ligne pour lire ce moment. Dans l'onglet Top gifters, passez de **Up to this moment** à **Whole live**.

![The whole live, start to finish](images/dark_replay_whole.png)

Replay reste rapide sur les lives très chargés : un live de plus de 100 000 moments sauvegardés s'ouvre en moins d'une seconde.

### A clip with captions
Dans un replay, **Clip with captions…** découpe un passage de l'enregistrement, jusqu'à dix minutes, en vidéo verticale (1080×1920) avec le chat de ce passage incrusté, et les cadeaux en lignes mises en valeur. Choisissez la position (haut, milieu ou bas, à l'écart des boutons de TikTok), la taille, un fond sombre derrière chaque ligne et le nombre de lignes affichées en même temps.

Ce que cela ne fait pas : les sous-titres sont le chat, pas ce qui a été dit. L'application ne transforme pas la parole en texte. Le bouton n'est là que si le live a été enregistré, et il demande ffmpeg. L'enregistrement lui-même n'est pas modifié, et un clip ne remplace jamais un clip plus ancien. Les clips sont enregistrés dans `Clips/<account>` sous le dossier de données.

![Make a clip with captions: the stretch, the position and the size](images/dark_clip_captions.png)

### A report of a live to send

Ouvrez un live passé et appuyez sur **Report** ; dans Analytics, c'est Host → Broadcasts → **Export** → **Report to send to the host…**. Vous obtenez une page sur ce live : quand il a eu lieu et sa durée, le pic et la moyenne de spectateurs, les diamants et leur valeur estimée (et ce que vous touchez, si c'est activé), les nouveaux abonnés et les commentaires ; qui remercier (les plus gros donateurs, ceux qui ont donné pour la première fois, les soutiens qui sont revenus) ; les plus gros cadeaux, les invités et les résultats de battle ; ce qu'il faut refaire ; et comment le live se situait par rapport à l'habitude du compte.

**Save HTML** l'enregistre en un seul fichier qui s'ouvre dans n'importe quel navigateur, y compris sur un téléphone. Pour faire un PDF, ouvrez-le dans un navigateur et imprimez-le. **Copy text** met le même rapport dans le presse-papiers en texte brut pour une application de messagerie. **Summary card** crée l'image récapitulative. Tant que **Digest after every live** est activé (Settings → Live helpers, activé par défaut), le rapport est aussi enregistré automatiquement dans le dossier Exports après chaque live suivi par l'application, et l'alerte « After the live » a un bouton **Report** qui l'ouvre.

Le rapport nomme des spectateurs et ce qu'ils ont donné. Envoyez-le seulement aux personnes qui doivent le voir. L'application ne l'envoie à personne : c'est vous qui le faites. Il est établi à partir de ce que l'application a vu pendant qu'elle était connectée ; quand il y a trop peu de données à comparer, il dit « not enough yet ».

![A report of one live, ready to send to the host](images/dark_live_report.png)

## Browse
Un vrai navigateur TikTok dans l'application, construit sur Chromium. Vos comptes surveillés sont à gauche ; cliquez sur l'un pour ouvrir son profil, puis passez entre profil, vidéos et live. Cliquez sur une vidéo pour la lire dans le panneau de droite, où vous pouvez aussi l'enregistrer. La barre d'adresse accepte tout lien TikTok.

## Accounts
![Accounts](images/dark_accounts.png)

La liste à gauche montre chaque compte avec l'évolution de ses abonnés et une pastille Live, Issue, Pending ou Disabled. Les comptes épinglés viennent en premier. Clic droit sur un compte pour son menu.

**Add account** accepte des @usernames et des liens de profil TikTok, un ou plusieurs, et rien d'autre. Pendant que vous collez, la zone dit quels comptes elle va ajouter et quels morceaux ne sont pas un nom d'utilisateur. Seuls les comptes publics peuvent être surveillés, et aucune connexion n'est utilisée.

Pour le compte sélectionné :

1. **En-tête :** nom, @username, bio, abonnés, abonnements, likes et publications, et **Pin**.
*Modifié dans la 2.3.1 (5 décembre 2026) : les boutons sont **Watch live** (pendant un live), **Check now**, **More** et l'interrupteur **Monitoring**. **More** contient **Browse their TikTok**, **Overrides…** et **Stop watching and remove…** ; la corbeille à côté de l'interrupteur a disparu.*

2. **Boutons :** **Check now**, **Watch live** (pendant un live), **Browse**, **Overrides**, l'interrupteur **Monitoring** et la corbeille.
3. **Overview :** la note de passation, l'historique des abonnés et les dernières publications.
4. **Posts & stories :** tout ce qui est sauvegardé. Clic droit pour Open, Save a copy, Show in folder, Download now, Download all not yet saved, Open in browser tab et Copy link.
5. **Recordings :** les lives enregistrés de ce compte. Ouvrez-en un pour le rejouer avec son chat et ses cadeaux. Les enregistrements de tous les comptes sont réunis sur la page [Recordings](#recordings).
6. **Chat logs :** le chat sauvegardé de chaque live connecté. Sélectionnez et appuyez sur Suppr pour supprimer ; ils vont dans la Corbeille. Le chat d'un live dont l'enregistrement est marqué Keep for ever est laissé tel quel, sauf avis contraire de votre part.
7. **Followers** et **Following :** les listes sauvegardées, 100 à la fois, avec recherche, **Current** et **No longer listed**, **Sync** et **Export CSV**. La liste s'adapte à la fenêtre.

**Overrides** donne à un compte ses propres horaires de vérification, enregistrement, téléchargements et alertes.

**La note de passation** est une courte note « pour la personne qui prend le relais » : ce qui est prévu, ce qu'il faut surveiller. Toute personne jumelée avec l'application mobile peut la lire. Voir [Working with a team](#working-with-a-team).

*Modifié dans la 2.3.1 (5 décembre 2026) : retirez un compte avec **More** → **Stop watching and remove…** ; le reste est comme ci-dessous.*

**Supprimer un compte** (la corbeille) demande d'abord confirmation. La boîte s'ouvre aussitôt et compte en arrière-plan les fichiers du compte ; elle propose ensuite **Also remove its library** avec le nombre de fichiers et leur taille. Cochez-la et ses publications, stories, enregistrements, journaux de chat, clips et exports vont dans la Corbeille. Un dossier qui contient des enregistrements marqués Keep for ever reste là où il est, tout comme les dossiers partagés avec un autre compte.

## Recordings

![Recordings: every recording from every account in one list](images/dark_recordings.png)

Tous les enregistrements de tous les comptes dans une seule liste, le plus récent en premier. Cherchez par nom de compte ou par date (un jour de la semaine marche aussi), ou choisissez un compte en haut. Les colonnes sont compte, date, durée, taille, statut et fichier.

| Pour faire ceci | Comment |
|---|---|
| Lire avec son chat et ses cadeaux | **Play**, la flèche, double-clic ou Entrée |
| Ouvrir dans votre propre lecteur vidéo | Les trois points → **Open in your video player** |
| Trouver le fichier | **Show in folder** |
| Le protéger de tout nettoyage | **Keep for ever** |
| Le lire ou l'enregistrer sur un téléphone | Les trois points → **Send to phone…** |
| Le supprimer | **Delete**, ou la touche Suppr. Il va dans la Corbeille après une question |

**Keep for ever.** Aucun nettoyage, manuel ou automatique, ne supprime un enregistrement conservé, le chat et les cadeaux de son live, ni une image qui en est tirée. « Recordings to keep per account » l'ignore aussi. Supprimer à la main un enregistrement conservé demande d'abord confirmation, en le nommant.

**Send to phone…** affiche un code. Scannez-le avec un téléphone jumelé avec l'application mobile et sur le même Wi-Fi : l'enregistrement s'y lit, et le navigateur du téléphone peut l'enregistrer. Le code ne contient aucune clé : un téléphone non jumelé doit donc d'abord se jumeler. Il faut que l'application mobile soit activée (Settings → Phone app).

### Statut et lives manqués

Le deuxième onglet de la page, et la bande à côté des onglets, répondent à « l'enregistrement fonctionne-t-il ? ».

**Recording status** indique **Recording**, **Armed** (les lives seront enregistrés automatiquement) ou **Not armed**, en une phrase, avec l'espace libre du disque des enregistrements. **Accounts** liste chaque compte comme enregistré automatiquement ou non, avec la raison. Un problème, comme ffmpeg manquant ou un disque plein, s'affiche avec un bouton qui le corrige.

**Missed lives** liste trois types :

| Type | Signification | Alerte ? |
|---|---|---|
| **Not recorded** | Un live a eu lieu et aucun enregistrement n'a été fait, par exemple parce que le disque était plein, que ffmpeg était introuvable ou que l'application n'a pas pu rejoindre | Oui |
| **Recorded in part** | L'enregistrement a commencé en retard, s'est interrompu ou a atteint sa durée maximale. L'entrée dit ce qui manque | Oui |
| **May have been missed** | L'application n'a pas pu regarder pendant vingt minutes ou plus : elle était fermée, le PC était en veille, la vérification était en pause, ou TikTok était injoignable ou limitait les vérifications | Non, seulement listé |

Ce qu'elle ne peut pas faire : l'application ne peut pas savoir si quelqu'un a lancé un live pendant qu'elle ne tournait pas. « May have been missed » vous dit quand elle ne regardait pas, pas qu'un live a eu lieu. Un compte dont l'enregistrement est désactivé est listé comme « Recording was off for this account », sans alerte.

![Recording status and the list of missed lives](images/dark_recordings_status.png)

## Activity
La chronologie de tout ce que l'application a remarqué. Filtrez par type (Live, Posts, Profile, Guests & audience, System), par compte, par période ou par texte. Ouvrez une entrée avec sa flèche ou un double-clic. Les trois points, ou un clic droit, donnent **Replay this moment of the live**, les cadeaux et les personnes du live, la publication ou le fichier, et des sous-menus pour la personne et le compte concernés.

## Analytics

Pour les hôtes et les monteurs. Tout ici est calculé à partir de lives auxquels l'application était connectée : surveillez donc votre propre compte pour obtenir vos propres chiffres. Choisissez le compte en haut à droite.

La page a une barre que toutes les vues respectent : la **période**, la comparaison **avec la période précédente**, ce que **vaut un diamant**, et l'objectif mensuel **Goal** du compte. Dessous, six lentilles.

| Lentille | Vues |
|---|---|
| **Overview** | Overview, Goals, Forecast |
| **Host** | Broadcasts, Scorecard, What to repeat, Length, Best times, Battles, Chat topics |
| **Posts** | Scoreboard, Growth, Best time to post, Post by post, Posts and lives |
| **Gifters** | Over time, Gifters, Gifts, Gift timing, Lifecycle, Win back, Supporters, Thank-you list |
| **Audience** | Funnel, Loyalty, Followers, New followers, Guests, Shared audience, From TikTok Studio |
| **Reports** | Reports (one-page report, PDF, year in review), Hosts side by side, Rival, Income by month |
| **Explore** | Découpez les lives sauvegardés comme vous voulez (voir [Explore](#explore-slice-and-dice)) |

Chaque vue répond à une question et a la même forme : la réponse en une ou deux phrases, les chiffres principaux, un graphique, puis les tableaux. Les tableaux se trient, s'exportent et ouvrent Details comme tous les autres.

![Analytics overview](images/dark_analytics_overview.png)

**Summary.** Chaque lentille s'ouvre sur son **Summary**, le premier onglet de sa rangée : les deux ou trois réponses principales de cette lentille avec leur chiffre clé, un graphique, et une liste de toutes les vues de la lentille avec ce qu'elles disent. **See more** sous une réponse, ou **Open** à côté d'une vue, affiche cette vue en entier. Le résumé est calculé en arrière-plan : la page s'ouvre donc aussitôt et l'indique pendant le calcul.

![A lens summary: the headline answers, one chart and every view of the lens](images/dark_analytics_summary.png)

**Dans une fenêtre étroite**, la barre et les onglets restent chacun sur une ligne. Une commande qui ne tient pas passe dans **More** au bout de la barre ; les onglets qui ne tiennent pas attendent sous **More views**, et les lentilles sous **More lenses**. Rien n'est retiré.

**La période** peut être toute la durée, les 7, 30 ou 90 derniers jours, ce mois-ci, le mois dernier, cette année, ou **Custom dates…** pour deux dates au choix.

**Host → Broadcasts** est la liste des lives : une ligne par live sauvegardé avec sa date, sa durée, son pic de spectateurs, ses diamants, ses donateurs, ses commentaires et l'existence ou non d'un enregistrement. Cliquez sur une ligne pour son rapport en dessous ; appuyez sur la flèche au bout de la ligne (ou double-clic, ou Entrée) pour ouvrir le live avec son replay, et sur les trois points pour son menu. La même liste sert partout où l'application liste des lives passés.

**Gifters → Over time** montre les cadeaux sur la période, découpés en jours, semaines ou mois (choisis pour vous, ou choisissez avec **Steps**) : diamants, valeur, cadeaux, donateurs et le plus gros donateur de chaque pas, puis qui a donné sur la période. Passez de **This account** à **All accounts together** pour additionner tous les comptes. Dessous, chaque compte que vous avez ajouté est montré côte à côte, pas à pas et au total, chacun à la valeur de diamant qui lui est propre.

![Gifting over time](images/dark_analytics_giving.png)

<table>
<tr>
<td><img src="images/dark_analytics_winback.png" alt="Win-back list"></td>
<td><img src="images/dark_analytics_cohorts.png" alt="Loyalty by week"></td>
</tr>
<tr>
<td><img src="images/dark_analytics_repeat.png" alt="What to repeat"></td>
<td><img src="images/dark_analytics_timing.png" alt="Gift timing"></td>
</tr>
</table>

Quelques vues, et la question à laquelle chacune répond :

| Vue | À quoi elle répond |
|---|---|
| Host → Broadcasts | Comment s'est passé un live ? Rapport, temps forts, clips, Replay, highlight reel et exports. |
| Host → Scorecard | Comment vont mes lives dans l'ensemble ? Points à retenir, huit chiffres clés avec leur évolution, un graphique live par live, chaque live dans un tableau, la fidélité de l'audience et le bilan des battles. |
| Host → Best times | Quand mes lives marchent-ils le mieux ? Une carte de chaleur semaine par heure. |
| Gifters → Gifters | Qui donne, et comment cela évolue-t-il ? Chaque donateur avec son segment et sa tendance, ceux qui montent, ceux qui s'éloignent, les nouveaux donateurs et ceux qui reviennent. |
| Gifters → Gifts | Que reçois-je ? Totaux et valeur, types de cadeaux, tailles, moments, séries et segments. |
| Gifters → Supporters | Qui est présent ? Tous ceux qui ont offert un cadeau ou écrit dans le chat, avec des notes et **Gone quiet**. |
| Audience → Followers | Quel live ou quelle publication a fait venir des abonnés, et lequel a été suivi de départs ? |
| Audience → Guests | Que s'est-il passé pendant que chaque invité était à l'écran ? Quels hôtes partagent une audience ? |
| Reports → Rival | Comment je me compare à un autre hôte que je surveille ? |

![Scorecard](images/dark_scorecard.png)

![Gifters board](images/dark_gifters.png)

### Posts : scoreboard, growth et best time

La lentille **Posts** est faite de ce que la vérification des publications sauvegarde déjà : le nombre de vues et de likes publics de chaque publication récente, relevé environ toutes les heures pendant ses 14 premiers jours (Settings → Posts → Performance). Rien de plus n'est récupéré, et les stories ne sont pas comptées.

| Vue | Ce qu'elle montre |
|---|---|
| **Scoreboard** | Chaque publication avec ses vues, ses likes et son taux de likes, et ses vues après 1 heure, 24 heures et 7 jours. Chacune des trois est marquée **above**, **below** ou **usual**. |
| **Growth** | Si chaque publication est **still growing** ou **finished**, quand une publication terminée s'est stabilisée, comment une publication récente se comporte par rapport à votre habitude en ce moment, et une courbe des vues depuis la publication pour les plus récentes. |
| **Best time to post** | Jour de la semaine et heure de publication par rapport aux vues à 24 heures. |

**Commentaires, partages et engagement.** Les mêmes relevés notent désormais aussi les commentaires et les partages de chaque publication, à partir de la liste que la vérification des publications récupère déjà. Le Scoreboard les montre dans trois colonnes à la fin du tableau, **Comments**, **Shares** et **Engagement** (likes, commentaires et partages additionnés, divisés par les vues, à partir de 100 vues), avec une carte pour chacun au-dessus. Une publication relevée seulement avant cette version affiche – pour eux, jamais 0.

![Posts scoreboard: each post against the account's usual](images/dark_analytics_scoreboard.png)

Comment les lire :

1. **Votre habitude** est la valeur médiane, au même âge, des 20 autres publications les plus récentes du compte. Une publication n'est dite above ou below que si au moins 5 autres publications ont un relevé à cet âge ; sinon elle montre le chiffre seul. Above, c'est au moins 1,25 fois l'habitude, below au plus 0,8 fois.
2. **Un tiret (–) signifie inconnu.** Les relevés sont espacés d'environ une heure : les « vues après 24 heures » sont donc calculées entre les relevés de part et d'autre. Quand aucun relevé n'est assez proche, comme pour une publication déjà ancienne quand vous avez ajouté le compte ou publiée pendant que l'application était fermée, l'application affiche – et ne devine pas.
3. **Finished** signifie que les 24 dernières heures de relevés ont ajouté moins de 2 % aux vues de la publication. Avec moins de 24 heures de relevés, une publication est **too new to say**.
4. **Le meilleur jour et la meilleure heure** ne sont nommés que si au moins deux jours (ou heures) ont 3 publications chacun ; sinon la vue dit « not enough posts yet ». Le jour et l'heure sont ceux de votre ordinateur. Cela montre quand vos publications ont bien marché, pas pourquoi.
5. **Le taux de likes** est les likes divisés par les vues, affiché à partir de 100 vues.

Les trois nombres (5 publications pour une habitude, 3 publications pour un jour ou une heure, et le multiple ci-dessous) sont dans Settings → Goals & reports → Analytics.

**Une publication décolle.** Quand une publication âgée de 1 heure à 3 jours a au moins 100 vues et au moins 3 fois les vues que vos publications ont habituellement au même âge, l'application vous prévient une fois pour cette publication, sur le PC et sur votre téléphone, et l'ajoute à Activity. Les interrupteurs de la fenêtre contextuelle et du téléphone sont dans Settings → Notifications → **A post is taking off**. Le multiple peut être réglé par compte. L'alerte demande un relevé récent : elle ne vient donc que pendant que l'application tourne.

Les trois mêmes vues sont dans l'application mobile sous **Insights** : Posts, Post growth et Best time to post.

### Explore : découper les données

![Explore: diamonds by weekday and time of day, as a heat map](images/dark_insights_explore.png)

**Explore** répond aux questions qu'aucune vue fixe ne pose. Choisissez ce qu'il faut compter (cadeaux, commentaires, follows, partages ou lives), comment l'additionner (nombre, diamants, valeur, personnes différentes, par live, ou part du total), ce qu'est chaque ligne et, si vous voulez, ce qu'est chaque colonne. Le compte et la période sont ceux de la barre, comme pour toutes les autres vues.

| Les lignes et les colonnes peuvent être | |
|---|---|
| Le temps | Jour de la semaine, moment de la journée (tranches de quatre heures), heure, jour, semaine, mois, le live, minutes depuis le début du live (par pas de dix) |
| Les personnes et les cadeaux | Personne, segment de donateur (whale, regular, new…), cadeau, taille du cadeau |
| Ce qui se passait | Pendant une battle (oui ou non), invité à l'écran (oui ou non) |

1. **Deux dimensions s'affichent en carte de chaleur** : plus la case est foncée, plus le nombre est grand, avec des totaux au bout de chaque ligne et colonne. Une dimension s'affiche en barres. **Show as** passe au tableau simple à tout moment.
2. **Cliquez sur une case, une barre, une ligne ou une colonne** et **Behind the numbers** liste les cadeaux, commentaires ou follows qui la composent. Double-cliquez sur l'un pour lire ce moment dans Replay ; clic droit sur une personne pour son menu.
3. **Filters** : pendant les battles ou en dehors, avec un invité ou sans, cadeaux d'au moins tant de diamants, une personne, un cadeau. **Clear filters** montre de nouveau tout.
4. **Comparé à la période précédente** : quand la barre compare, le résumé dit comment le total a changé, et un découpage par une dimension qui n'est pas une date reçoit les colonnes **Period before** et **Change**.
5. **Views** : six modèles de départ (quand les diamants arrivent, les cadeaux au fil d'un live, qui donne pendant les battles, types de cadeaux par mois, chat selon le moment de la journée, segments et invités) et les vues que vous enregistrez avec **Save view**. Clic droit sur l'une des vôtres pour la renommer, la remplacer ou la supprimer. Le découpage affiché est retenu à la fermeture de l'application.
6. **Export** enregistre le tableau du découpage en fichier CSV.

« Stands out » nomme la plus grande case quand elle vaut au moins une fois et demie la case médiane ; cela dit où regarder, pas pourquoi. Un fait sans valeur pour une dimension (un commentaire n'a pas de cadeau) est listé sous –. Seuls les lives sauvegardés sont comptés.

### Thank-you list

**Gifters → Thank-you list** est établie après chaque live, pour le live le plus récent de la période de la barre. Elle liste les plus gros donateurs et ce qu'ils ont envoyé, ceux qui ont donné pour la première fois, les soutiens revenus après avoir manqué trois lives ou plus, ceux qui ont donné pendant trois lives de suite ou plus, les nouveaux abonnés et les invités. Trois boutons **Copy** mettent un texte prêt dans le presse-papiers : un court pour une légende, un plus long pour un commentaire épinglé, et les @handles seuls.

Les noms sont tels que chaque spectateur les a écrits. « First time » et « back » sont jugés par rapport aux lives que l'application a sauvegardés, pas aux lives qu'elle n'a pas enregistrés. L'application ne publie rien : vous collez le texte où vous voulez.

### Income by month

**Reports → Income by month** additionne chaque mois d'une année : lives, heures de live, diamants, leur valeur estimée à votre valeur du diamant et, quand **Show take-home money** est activé (Settings → Goals & reports → Take-home), la part de la plateforme, les frais de l'agence et ce qui reste. Elle montre l'année dans laquelle se termine la période de la barre. **Save as a spreadsheet (CSV)** et **Save a page to print** écrivent le tableau dans le dossier Exports, avec la valeur du diamant, les parts, la devise, la date et les comptes indiqués en haut.

Ce sont des estimations faites à partir des cadeaux que l'application a vus dans les lives sauvegardés. Ce ne sont pas les chiffres de paiement de TikTok. Un live que l'application n'a pas enregistré manque, et un live qu'elle n'a vu qu'en partie est partiel : la dernière colonne compte les lives d'un mois où l'application a perdu la connexion, n'a rien entendu pendant cinq minutes ou plus, ou s'est arrêtée avant la fin. L'application ne peut pas savoir quand elle a rejoint un live déjà commencé.

![Income by month: an estimate from the gifts the app saw](images/dark_analytics_income.png)

### Les chiffres de TikTok Studio

**Audience → From TikTok Studio** montre des chiffres que le propriétaire du compte a téléchargés depuis TikTok, à côté de ce que l'application a mesuré elle-même. L'application ne se connecte pas à TikTok pour cela ; vous choisissez le fichier téléchargé.

1. Dans TikTok Studio (sur le web, connecté en tant que propriétaire du compte), ouvrez les pages d'analyse. Chacune a un moyen de télécharger ses données pour une période, en fichier CSV ou XLSX. TikTok déplace ces boutons de temps en temps : cherchez **Download data** ou **Export** près de la période.
2. Dans TT HostKit, ouvrez Analytics → Audience → From TikTok Studio et appuyez sur **Import from TikTok Studio…**, puis choisissez le fichier.
3. Vérifiez l'aperçu. Il liste chaque colonne du fichier, avec des exemples, et dit lesquelles l'application connaissait par leur nom. Indiquez ce qu'est une colonne inconnue, gardez-la sous son propre nom, ou laissez-la de côté. Si les dates peuvent se lire de deux façons (03/04 comme 3 avril ou 4 mars), choisissez laquelle.
4. Appuyez sur **Import**. Rien n'est enregistré avant. Importer deux fois le même fichier ne change rien ; un fichier plus récent remplace les chiffres des jours qu'il couvre.

Lisez l'aperçu avec soin. L'application a été écrite sans exemple de fichiers de TikTok lui-même : les noms de colonnes qu'elle connaît sont donc des suppositions, et TikTok peut les nommer autrement dans votre langue ou les changer. C'est pourquoi rien n'est enregistré avant que vous ayez vu chaque colonne.

Les fichiers avec une ligne par jour marchent le mieux. L'application lit le fichier sur votre ordinateur et ne l'envoie nulle part, ne calcule jamais les formules qu'il contient, et refuse les fichiers beaucoup trop gros ou qui ne sont pas un simple tableur. Les chiffres importés sont toujours marqués comme chiffres que vous avez importés de TikTok : l'application ne les a pas mesurés et ne peut pas les vérifier. **Remove imported numbers…** les retire pour ce compte et ne touche à rien d'autre.

La Thank-you list, Income by month et les chiffres de Studio sont aussi dans l'application mobile sous **Insights** (l'import d'un fichier se fait sur le PC).

### Gifter profile
![Gifter profile](images/dark_gifter_profile.png)

Faites un clic droit sur un donateur et choisissez **Gifter profile**. Une fenêtre montre les dons d'un spectateur à un hôte : segment, tendance, diamants, valeur, rang et part, lives où il a donné, plus gros cadeau, moment du live où il donne d'habitude, dons pendant les battles ou avec un invité à l'écran, cadeaux préférés, et un tableau live par live. Passez entre **All time**, 90, 30 ou 7 jours et **One live** ; dans un live, vous avez chaque cadeau avec un saut vers ce moment.

### Sur un live
Choisissez un live sous Host → Broadcasts :

1. **Replay** lit l'enregistrement avec le chat et les cadeaux.
2. **Highlight reel** découpe les meilleurs moments en une seule vidéo verticale. Le live doit avoir été enregistré.
3. **Clip**, à côté de chaque temps fort, découpe ce moment avec ffmpeg.
4. **Export** donne le rapport à envoyer à l'hôte, le rapport du live (HTML), la liste des chapitres, le CSV des repères, l'EDL DaVinci Resolve, les sous-titres du chat (SRT) et le CSV du chat, ainsi que les cartes de partage.

### Boutons en haut d'Analytics
1. **Weekly digest** crée dès maintenant le résumé d'une page de cette semaine. Il est aussi créé au jour et à l'heure de Settings → Weekly digest.
2. **Co-pilot** ouvre le co-pilote, décrit ensuite.

## Le co-pilote et les outils pour un live

Le co-pilote est une petite fenêtre toujours au premier plan pour votre propre live : questions sans réponse, soutiens qui reviennent, nouveaux dans le chat, alertes et votre objectif. Ouvrez-le avec **Co-pilot** dans Analytics ou le bouton en forme d'œil dans le lecteur de live. Il peut s'ouvrir tout seul quand votre propre compte passe en live (Settings → Live co-pilot).

Une chose vaut pour tout ce qui suit : **l'application ne fait que lire un live. Elle ne peut pas écrire dans le chat.** Vous annoncez vous-même les règles et les résultats à voix haute.

Le bouton de menu en haut choisit quels panneaux s'affichent ; un panneau vide dit ce qui y apparaîtra. La fenêtre a trois onglets : **Chat**, **Giveaway** et **Poll**.

![The co-pilot with its Giveaway and Poll tabs and the speaker button](images/copilot_tools.png)

### Before you go live

Ouvrez-le avec **Before you go live** sur la page Live d'un compte, ou depuis le menu du co-pilote.

1. **Checklist.** Votre propre liste à cocher avant de commencer. Les coches s'effacent quand le live est terminé.
2. **Weekly plan.** Vos créneaux de live de la semaine. Vous recevez une alerte avant chaque créneau, 15 minutes avant sauf si vous changez **Remind me**, en fenêtre contextuelle sur le PC et, si les alertes sur téléphone sont activées, sur votre téléphone. Le plan dit si le dernier créneau a eu lieu.
3. **Suggested time.** Une fois trois lives sauvegardés, une heure est suggérée à partir de vos Best times.

Ce qu'il ne fait pas : il ne lance pas de live et ne publie rien, et un rappel ne vient que pendant que l'application tourne. « No live was seen » veut dire que l'application n'en a pas remarqué ; un live qu'elle n'a pas vu n'est pas compté.

### Alertes vocales et sonores

Cliquez sur le bouton **haut-parleur** dans le co-pilote. Tant que le co-pilote est ouvert pour un live, le PC peut dire un cadeau d'une taille que vous choisissez ou plus (« Maya sent a Lion »), l'arrivée d'un gros soutien et, si vous les activez, les nouveaux abonnés et les questions. Chaque événement peut aussi être un court son. Les réglages sont aussi dans Settings → Live helpers → Voice alerts.

1. Les phrases ne se chevauchent jamais. Dans une rafale de cadeaux, les plus anciennes phrases en attente sont abandonnées, et une phrase qui a trop attendu est ignorée.
2. Le bouton haut-parleur coupe le son aussitôt.
3. Les noms sont lus tels que le spectateur les a écrits, sans emoji. Les personnes que vous avez effacées ne sont jamais nommées.

Ce que cela ne fait pas : cela ne marche que pendant que le co-pilote est ouvert pour ce live, et c'est entendu sur votre PC seulement ; rien n'est envoyé au live. Si votre stream capte le son du PC, vos spectateurs l'entendent aussi. Un PC sans voix installée joue les courts sons à la place.

### Giveaway

Dans l'onglet **Giveaway**, choisissez qui participe : ceux qui ont tapé un mot-clé, envoyé un cadeau (de n'importe quelle taille, ou à partir d'un nombre de diamants), ou suivi pendant le live. Choisissez une participation par personne ou une par action, combien de gagnants, et si les gagnants précédents sont exclus. L'onglet montre combien de personnes participent. **Draw** tire au sort avec la source aléatoire sécurisée de l'ordinateur.

Chaque tirage, et chaque nouveau tirage, est gardé dans le **draw log** sur ce PC avec sa règle et le nombre de participants ; un nouveau tirage est signalé comme tel. **Copy proof** donne l'heure, la règle, combien ont participé et le gagnant, à coller là où vos spectateurs peuvent le voir.

Ce que cela ne fait pas : cela n'annonce pas le gagnant et ne le contacte pas, et cela ne compte que ce que l'application a vu dans le chat pendant qu'elle était connectée.

### Poll

Dans l'onglet **Poll**, écrivez de deux à huit options, réglez sa durée, appuyez sur **Start poll** et lisez à voix haute la ligne affichée. Les spectateurs votent en tapant le numéro ou le mot d'une option. Un seul vote par personne est compté, le premier ou le dernier selon votre choix. Une ligne qui nomme deux options est ignorée.

Ce que cela ne fait pas : l'application ne peut pas publier le sondage dans le chat, et elle ne compte que les commentaires qui arrivent pendant que le co-pilote est ouvert avec le sondage en cours.

### Poll and winner on your stream

Avec les overlays activés (Settings → Live helpers → **Overlays for OBS**), `/poll` et `/winner` sont des pages source navigateur pour le sondage en cours et le nom du gagnant, à côté de la barre d'objectif, du classement et des derniers cadeaux. Elles ne s'affichent qu'après avoir appuyé sur **Show on overlay**. Les overlays ne sont servis que sur ce PC.

## Search
![Search](images/dark_search.png)

Trouvez n'importe quel commentaire, cadeau, follow, invité ou battle dans n'importe quel live sauvegardé.

1. Tapez des mots : chaque mot doit apparaître dans le message, le nom du cadeau ou le nom de la personne.
2. Affinez par type, compte, période, personne (**From**) et taille de cadeau.
3. La ligne de résumé compte les résultats, les personnes, les lives et les diamants.
4. Ouvrez un résultat (la flèche, ou double-clic) pour rejouer ce moment exact. Les trois points donnent le menu de la personne ou **Only this person**.
5. **Export CSV** enregistre les résultats.

## Capturer et partager

**Capture** en bas de la barre latérale ouvre le menu Capture. Ses raccourcis marchent dans toutes les fenêtres de l'application.

| Pour faire ceci | Comment | Résultat |
|---|---|---|
| Capture d'écran | **Ctrl+Shift+S** | PNG de la fenêtre au premier plan, copié dans le presse-papiers |
| Enregistrer | **Ctrl+Shift+R** pour démarrer et arrêter | MP4 avec le son du PC |
| Garder les 30 dernières secondes | **Ctrl+Shift+L** | Un clip découpé dans l'enregistrement du live en cours |
| Mode présentation | **Ctrl+Shift+P**, **Esc** pour quitter | Sans barre latérale, texte plus grand, une fenêtre 9:16 |
| Un panneau | Clic droit sur un tableau → **Save as image** ou **Record this** | Seulement ce tableau |

Les captures sont enregistrées dans `Screenshots/<account>` sous le dossier de données ; les clips dans `Clips/<account>`.

![Presentation mode](images/dark_presentation.png)

**Cartes de partage.** Analytics → Host → Broadcasts → **Export** → **Share card** crée une image à partir des chiffres du live : top donateurs avec leurs photos de profil, un résultat de battle, une étape marquante, ou le récap du live. **Animated card** crée une courte vidéo de la course du classement, du compteur de diamants ou du score de la battle. **End-of-live pack** réunit dans un dossier la carte récap, la carte des top donateurs, les légendes et le highlight reel. Chaque carte s'ouvre dans un aperçu et est copiée dans le presse-papiers avec une légende rédigée.

<table>
<tr>
<td width="34%"><img src="images/card_gifters.png" alt="Top gifters card"></td>
<td width="34%"><img src="images/card_safe_zones.png" alt="The same card with the TikTok safe-zone guide"></td>
<td><img src="images/card_recap_square.png" alt="Live recap card, square"><br><img src="images/card_battle_wide.png" alt="Battle result card, wide"></td>
</tr>
</table>

**Brand kit.** Settings → Capture : deux couleurs de marque, votre mention et vos hashtags, pour toute l'application ou par compte. Les formats sont 9:16, 1:1 et 16:9.

**Safe-zone guide.** Montre où se placent les boutons et la légende de TikTok. Il n'est dessiné que sur les aperçus et en mode présentation, jamais dans un fichier enregistré.

## Settings
![Settings](images/dark_settings_notifications.png)

Chaque minuteur et chaque interrupteur, enregistré dès que vous le changez. Chacun a une explication d'une ligne, et la zone de recherche en haut trouve un réglage par son nom. Les sections sont Essentials, General, Monitoring, Live, Guests & audience, Followers & following, Insights & clips, Goals & reports, Live helpers, Live co-pilot, Weekly digest, Posts, Notifications, Phone app, Capture, TikTok account, Network, Storage et Updates. Voir la [référence des réglages](settings.md).

### Essentials et Advanced

La première entrée, **Essentials**, montre sur une page la vingtaine de réglages dont la plupart des gens ont besoin. Dans toutes les autres sections, ceux-ci viennent d'abord et le reste se trouve sous **Advanced: N more settings**, qui s'ouvre d'un clic et reste comme vous l'avez laissé. **Show all advanced** à côté de la zone de recherche les ouvre partout. La recherche regarde toujours tous les réglages, dit combien elle en a trouvé, et ouvre ceux qui correspondent.

![Settings: the Essentials page](images/dark_settings_essentials.png)

### Show these areas

Dans Essentials et dans General. Cela masque les parties de l'application que vous n'utilisez pas : Browse, Analytics, Search, Activity, Recordings et le co-pilote. Une page masquée quitte le menu, et son Ctrl+numéro ne fait rien. Rien n'est supprimé ; réactivez-la à tout moment. Settings et About sont toujours affichés.

### First-run setup

La première fois que l'application démarre sans compte, quatre courtes étapes proposent d'ajouter un compte, de choisir ce qui est enregistré, de régler les alertes et les heures calmes, et d'activer l'application mobile. La première étape a la liste Language en haut. Chaque étape peut être ignorée, et chaque choix est un réglage ordinaire. **Run setup again** en bas d'Essentials l'ouvre à tout moment.

### Language

L'application est en 26 langues : anglais, gujarati et népalais, puis arabe, bengali, chinois (simplifié), chinois (traditionnel), néerlandais, filipino, français, allemand, hindi, indonésien, italien, japonais, coréen, malais, polonais, portugais, russe, espagnol, thaï, turc, ukrainien, ourdou et vietnamien. Tant que vous n'avez pas choisi, elle utilise la langue de votre PC si elle l'a, et l'anglais sinon.

![Settings, General: the Language list with the English button beside it](images/dark_settings_language.png)

![The dashboard in Gujarati](images/dark_dashboard_gujarati.png)

![The dashboard in Arabic, laid out from right to left](images/dark_dashboard_arabic.png)

Dans ces deux images, les lignes d'activité sont encore en anglais : elles ont été enregistrées avant le changement de langue, et les lignes enregistrées gardent la langue dans laquelle elles ont été écrites.

Il y a trois endroits pour choisir :

1. **Settings → General → Language**, le premier réglage de cette page. Il est aussi dans Essentials.
2. Le premier écran de la configuration au premier lancement.
3. Le menu de l'icône de la barre d'état → **Language**. Dans une autre langue, l'entrée montre son propre mot et « Language » ensemble, et l'anglais est en premier dans la liste avec un globe.

Chaque langue est listée dans sa propre écriture avec son nom anglais. L'application change aussitôt, sans redémarrage : le menu, chaque page, la barre d'état et les alertes. Une fenêtre déjà ouverte à part (un replay, le co-pilote, le lecteur de live) garde son texte jusqu'à ce que vous la rouvriez.

**Le bouton English.** À côté de la liste se trouve un bouton marqué **English**. Il est écrit en anglais quelle que soit la langue de l'application : une personne qui ne peut pas lire l'écran peut donc le trouver. Un clic remet l'application en anglais.

Ce que suit la langue :

- **De droite à gauche.** En arabe et en ourdou, toute la fenêtre est disposée de droite à gauche. Les graphiques, la timeline du replay et la vidéo gardent leur sens, car le temps s'écoule dans le même sens dans les deux cas.
- **Dates, nombres et pluriels.** Les noms des mois et des jours, l'ordre d'une date, le groupement des chiffres, et des formes comme « 1 gift » et « 5 gifts ». Les chiffres sont toujours de 0 à 9.
- **L'application mobile.** Elle suit le PC. Sur un téléphone, **More → Language** en choisit une autre pour ce téléphone seulement.
- **Ce que vous envoyez.** Un rapport, une carte de partage, une liste exportée et une alerte vers Discord ou Telegram sont écrits dans la langue de l'application à ce moment-là. Les noms de fichiers et les dates dans un fichier CSV gardent une seule forme dans toutes les langues, pour se trier et s'ouvrir partout.
- **Les listes que vous tapez.** Dans Add accounts, dans les mots-clés du chat et dans les réglages de liste du co-pilote et d'Analytics, la virgule d'un clavier japonais, chinois, arabe ou ourdou sépare les éléments comme la virgule ordinaire.

Ce que cela ne fait pas :

- **Les traductions ont été faites par machine.** Aucun locuteur natif ne les a encore relues, donc certaines formulations seront raides ou fausses. Pour en corriger une, voir [The app in other languages](translating.md#8-translating-a-language) ou [ouvrez un ticket](https://github.com/tthostkit/tthostkit/issues).
- **Le site web et cette aide sont en anglais seulement**, tout comme l'installateur et les lignes d'installation.
- **Le chat, les noms, les noms de cadeaux et les titres de live sont affichés tels que TikTok les envoie.** L'application ne traduit pas ce que les gens ont écrit, et vos propres notes restent comme vous les avez tapées.
- **Quelques boutons du système** (Yes, No, Cancel) restent en anglais.
- **Les mots-clés tapés restent en anglais.** Quand un réglage vous demande de taper un mot-clé d'une liste qu'il montre, tapez le mot anglais affiché.
- **Les anciennes entrées gardent leur langue.** Une alerte dans Activity, le draw log d'un giveaway et la checklist d'un plan restent dans la langue où ils ont été créés.

### Moving to another PC

**Settings → Storage → Move to another PC.** Cela copie vos données une seule fois ; cela ne garde pas deux PC synchronisés ensuite.

1. Sur l'ancien PC, appuyez sur **Make a file to take to another PC**. La base de données, vos réglages et les photos des comptes surveillés y sont toujours. Cochez ce que vous voulez en plus : chat et cadeaux des lives (nécessaires pour Replay, Search et Analytics des lives passés), publications enregistrées, enregistrements. Chacun montre sa taille avant de commencer, et l'espace libre du disque que vous choisissez est vérifié.
2. Copiez le fichier sur le nouveau PC et appuyez-y sur **Import a file from another PC**. Vous voyez ce que contient le fichier à côté de ce qui est sur ce PC avant que quoi que ce soit change.
3. Redémarrez TT HostKit quand il le demande. Les listes importées prennent leur place à ce redémarrage.

L'import **remplace** les comptes, lives, publications, activité et personnes de ce PC par ceux du fichier. Deux ensembles ne peuvent pas être fusionnés. Une copie de la base de données d'avant est gardée dans le dossier Backups du dossier de données. Les enregistrements, fichiers de chat et publications déjà sur ce PC ne sont jamais supprimés ni écrasés.

Ce qui n'est pas dans le fichier : les réglages de l'application mobile, votre clé de jumelage et la liste des personnes qui peuvent se connecter (activez l'application mobile et jumelez de nouveau ; un import garde les jumelages et la liste du PC sur lequel il tourne), les dossiers, le proxy et le chemin de ffmpeg de l'ancien PC, et, sauf si vous cochez **Include my alert keys**, votre sujet et votre jeton ntfy, le lien du webhook Discord, ainsi que le jeton du bot Telegram et l'identifiant du chat.

Gardez le fichier privé. C'est un fichier zip ordinaire sans mot de passe. Il contient le chat, les noms et les cadeaux d'autres personnes issus de vos lives, et vos notes sur les spectateurs. Supprimez-le une fois le déménagement terminé.

## L'application mobile

**Settings → Phone app** active une version de TT HostKit au format téléphone que votre propre PC sert aux téléphones de votre réseau domestique. Scannez le code de cette page avec l'appareil photo d'un téléphone pour le jumeler. Le téléphone montre les mêmes sections d'accueil que le Dashboard, qui est en live, chaque live sauvegardé avec son enregistrement et son chat, les donateurs et les analyses, et (si **Let the phone make changes** est activé) peut mettre en pause, vérifier maintenant, enregistrer, marquer un moment et ajouter un compte. Il ne peut jamais rien supprimer. L'application mobile est dans la langue du PC ; **More → Language** sur un téléphone en choisit une autre pour ce téléphone seulement. **New key** ne change que votre propre code : les téléphones jumelés avec lui scannent le nouveau, et les personnes que vous avez ajoutées gardent leurs propres liens.

Si d'autres personnes vous aident pour vos lives, donnez à chacune un lien à elle sous **People who can connect**, avec accès complet ou lecture seule. Le jumelage, l'accès, les notes, la sécurité et les solutions sont dans [TT HostKit sur votre téléphone](phone.md).

## Travailler en équipe

Quatre éléments permettent à d'autres personnes de suivre vos lives sans s'asseoir à votre PC. Chacun est désactivé tant que vous ne l'activez pas.

| Quoi | Où | Qui voit quoi |
|---|---|---|
| Un lien d'application mobile pour chaque aide | Settings → Phone app → **People who can connect** | Toutes les personnes jumelées voient ce que l'application a sauvegardé : lives, chat, cadeaux, soutiens, enregistrements, analyses. **View only** limite ce qu'une personne peut changer, pas ce qu'elle peut voir. Réseau domestique seulement. |
| Notes partagées | L'Overview d'un compte (note de passation) ; la page d'un soutien (note sur un spectateur) | Notes de passation : toutes les personnes jumelées. Notes sur les spectateurs : personne sur un téléphone tant que vous n'activez pas **Show notes about viewers in the phone app**. |
| Alertes vers Discord ou Telegram | Settings → Notifications → **Alerts for a team** | Toutes les personnes de ce canal ou de ce chat lisent le texte des alertes que vous avez choisies. |
| Un rapport de live | **Report** sur un live passé | Toute personne à qui vous envoyez le fichier ou le texte. |

Le détail complet de qui peut voir quoi, et les bonnes pratiques pour une équipe, sont dans [Privacy when a team uses it](phone.md#part-3-privacy-when-a-team-uses-it).

### Alertes vers le Discord ou le Telegram d'une équipe

**Settings → Notifications → Alerts for a team** envoie les alertes que vous choisissez à un canal Discord ou à un chat Telegram, pour qu'une équipe de support les voie sans s'asseoir à ce PC. Il vous faut votre propre webhook Discord ou votre propre bot Telegram ; l'application n'en fournit aucun.

- **Discord :** dans les réglages du canal, ouvrez Integrations → Webhooks → New Webhook → Copy Webhook URL, et collez le lien.
- **Telegram :** créez un bot avec @BotFather, ajoutez le bot à votre groupe, et collez le jeton du bot et l'identifiant du chat du groupe.

Activez le canal et appuyez sur **Send a test message**. Les alertes qui y vont se choisissent alerte par alerte dans le tableau **Events** (sous Advanced sur la même page), dans les colonnes Discord et Telegram. Au départ, celles-ci sont cochées : went live, live ended, a post is taking off, recording finished, repeated errors et le digest après un live. Do not disturb, les heures calmes et l'interrupteur « Alerts on » d'un compte s'appliquent aussi à elles.

Ce qui est envoyé, et à qui : le texte de chaque alerte cochée (le compte, ce qui s'est passé et, pour certaines alertes, le nom d'un spectateur ou des mots du chat) et un lien si l'alerte en a un. Aucune image et aucun fichier. Cela va à Discord ou Telegram, et toutes les personnes de ce canal ou de ce chat peuvent le lire. Rien n'est envoyé tant que vous n'activez pas un canal.

Le lien du webhook et le jeton du bot fonctionnent comme des mots de passe. Ils sont gardés dans le fichier de réglages de ce PC, saisis masqués, et jamais écrits dans le journal. Si l'un d'eux fuit, supprimez le webhook dans Discord ou révoquez le jeton avec @BotFather et collez-en un nouveau.

## About et Logs
**About** contient la version, **Check for updates**, **Update download tools**, **Open data folder**, **Manage data**, **Settings**, **Website**, **Test with TikTok**, les versions des outils et l'emplacement de chaque fichier.

**Logs** s'ouvre depuis About : **Open logs** montre ce que fait l'application, avec un filtre de niveau, et **Open log folder** ouvre les fichiers. **Ctrl+Shift+G** ouvre Logs de n'importe où.

Les mises à jour sont vérifiées avant d'être installées : la liste des sommes de contrôle de la version doit être signée avec la clé du projet, et le téléchargement doit correspondre à la liste. Voir [Updating](updating.md).

Dans la copie du Microsoft Store, About affiche **Updates come from the Microsoft Store** à la place des boutons de mise à jour : le Store met à jour l'application et les outils de téléchargement. Voir [la FAQ](faq.md#i-installed-it-from-the-microsoft-store-how-is-it-updated).

## Gestion des données
![Manage data](images/dark_manage_data.png)

About → **Manage data**. Cela montre ce qui est stocké pour douze types de données : enregistrements, publications sauvegardées, chat et cadeaux des lives, clips, exports, entrées d'activité, historique des abonnés, relevés de publications, abonnés qui ne figurent plus dans la liste, spectateurs mémorisés, fichiers temporaires et journaux.

1. Cochez un type et dites quel âge il peut atteindre. Une limite de taille existe pour les enregistrements.
2. **Would be removed** prévisualise exactement ce que les règles sélectionnent, pour tous les comptes ou pour un seul.
3. **Clean up now** les exécute. Les fichiers vont dans la Corbeille ; les fichiers temporaires, les journaux et les entrées de la base de données sont supprimés définitivement.
4. **Automatic clean-up** exécute vos règles enregistrées plusieurs fois par jour. C'est désactivé tant que vous ne l'activez pas.

Les fichiers en cours d'écriture ne sont jamais touchés.

**Keep for ever.** Marquez un enregistrement **Keep for ever** sur la page Recordings. Aucun nettoyage ne le supprime, ni le chat et les cadeaux de son live, ni une image qui en est tirée ; l'aperçu dit combien ont été conservés. Les enregistrements conservés ne comptent pas non plus dans la limite de taille : en conserver un n'en chasse donc jamais un autre. Si la liste des enregistrements conservés ne peut pas être lue, ou si un dossier ne peut pas être lu jusqu'au bout, le nettoyage n'y supprime rien cette fois-là.

**Effacer une personne.** Quand un spectateur vous demande de supprimer ce que l'application a enregistré sur lui, faites un clic droit sur lui → **Erase this person's data…**. La boîte compte ce qui est conservé, puis le supprime définitivement de la base de données, de ses copies quotidiennes, des copies qu'un import depuis un autre PC a laissées dans Backups, et des journaux de chat, et laisse les lignes de tous les autres telles quelles. Ce qu'elle ne peut pas effacer, et le fonctionnement de la liste « ne pas stocker », sont dans la [FAQ](faq.md#a-viewer-asked-me-to-remove-their-data-how-do-i-do-that).

## Icône de la barre d'état
L'icône change selon l'état :

| État | Pastille |
|---|---|
| Quelqu'un est en live | point rouge |
| Enregistrement | point rouge avec un centre blanc |
| En pause | ambre |
| Hors ligne (TikTok injoignable) | gris |
| Ne pas déranger | violet |

Clic droit dessus pour **Open TT HostKit**, **Live now**, **Recent posts**, **Check all now**, **Pause monitoring**, **Do not disturb**, **Open downloads**, **Settings**, **Language** et **Quit**. Un clic sur l'icône affiche ou masque la fenêtre.

**Language** ouvre la liste des langues, avec celle utilisée cochée et l'anglais en premier. C'est le moyen le plus rapide de revenir en arrière si l'application est dans une langue que vous ne savez pas lire : voir [Language](#language).

Par défaut, fermer la fenêtre quitte l'application. Pour la laisser tourner dans la barre d'état, activez Settings → General → **Close button hides to tray**.

## Raccourcis clavier
| Touches | Action |
|---|---|
| `Ctrl+K` | Aller à tout compte, spectateur, abonné, page ou action |
| `Ctrl+1` … `Ctrl+9` | Le menu depuis le haut : Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search, Settings |
| `Ctrl+0` | About |
| `Ctrl+Shift+G` | Logs |
| `F5` | Vérifier tous les comptes maintenant |
| `Ctrl+M` | Marquer ce moment dans un live |
| `Enter` | Ouvrir la ligne sélectionnée |
| `Del` | Sur la page Recordings : supprimer l'enregistrement sélectionné |
| `Space`, `Left`, `Right` | Dans Replay : lecture ou pause, 10 secondes en arrière ou en avant |
| `Ctrl+Shift+S`, `R`, `L`, `P` | Capture d'écran, enregistrer, garder les 30 dernières secondes, mode présentation |
| `Ctrl+W` | Masquer la fenêtre |
| `Esc` | Fermer une fenêtre de Replay ou de profil |

Le numéro d'une page que vous avez masquée ne fait rien ; les autres numéros restent comme ils sont.

## Se connecter à TikTok (facultatif)

Tout fonctionne sans connexion. Si vous voulez que Browse montre ce que votre propre compte peut voir, allez dans **Settings → TikTok account** et appuyez sur **Sign in to TikTok**. Vous vous connectez sur la page de TikTok lui-même ; TT HostKit ne voit jamais votre mot de passe. **Sign out** oublie la session. **Use my sign-in for checks** fait utiliser votre session pour les téléchargements et les vérifications ; c'est désactivé par défaut.

## Ce que les chiffres couvrent et ne couvrent pas

1. **Seulement ce que l'application a vu.** Tout vient de lives auxquels l'application était connectée. Tout ce qui précède sa connexion, ou qui a eu lieu pendant qu'elle était déconnectée, manque.
2. **Les revenus sont des estimations :** diamants multipliés par la valeur que vous avez fixée. Le paiement de TikTok est différent. Income by month et ce que vous touchez sont la même estimation, additionnée.
3. **Les spectateurs silencieux** ne peuvent être listés par aucun outil. L'application voit les personnes que TikTok signale : celles qui écrivent, offrent des cadeaux, likent, suivent, partagent, arrivent ou sont classées.
4. **Les listes d'abonnés sont partielles pour les gros comptes.** TikTok ne donne qu'une partie d'une grande liste : personne n'est donc marqué « no longer listed » sauf si presque toute la liste est revenue.
5. **Les anciens lives contiennent moins.** Les scores de battle sont enregistrés depuis la 1.4.0 ; les points multi-invités, le classement de TikTok, les partages, les likes par personne et les personnes qui n'ont fait que regarder depuis la 1.5.0.
6. **Les vérifications tournent sur un minuteur :** une alerte peut donc arriver une minute ou deux après qu'un événement se produit.
7. **Les chiffres que vous avez importés de TikTok Studio** sont ceux de TikTok, pas ceux de l'application. Ils sont marqués comme importés et ne sont pas vérifiés.

## Les données des autres

L'application enregistre ce que d'autres personnes ont fait dans des lives publics : leurs noms, commentaires et cadeaux, et des enregistrements où elles apparaissent. Cela reste sur votre PC sauf si vous l'envoyez quelque part. Quelques points à connaître :

1. **Les enregistrements d'autres personnes sont sous votre responsabilité.** Le droit d'enregistrer, de conserver ou de publier le live de quelqu'un d'autre dépend de la loi de l'endroit où vous êtes et de ses droits. Demandez avant de publier le live d'une autre personne, et supprimez un enregistrement quand elle vous le demande.
2. **Un spectateur peut demander à être retiré.** **Erase this person's data…** supprime ce que l'application a enregistré sur lui. Cela ne peut pas le retirer d'un enregistrement, d'un clip, d'une capture d'écran ou d'un fichier que vous avez déjà exporté ; supprimez ces fichiers s'ils le montrent.
3. **Ce que vous partagez porte leurs noms.** Un rapport de live, une thank-you list, une alerte Discord ou Telegram et un fichier fait pour passer à un autre PC contiennent tous des noms de spectateurs, et certains leurs mots. Envoyez-les seulement aux personnes qui doivent les voir.
4. **Les aides voient ce que vous voyez.** Toute personne que vous jumelez avec l'application mobile peut lire le chat, les cadeaux et les soutiens sauvegardés. Voir [Privacy when a team uses it](phone.md#part-3-privacy-when-a-team-uses-it).
