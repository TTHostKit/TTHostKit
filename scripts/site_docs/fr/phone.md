# TT HostKit sur votre téléphone

Il y a deux choses distinctes, et vous pouvez utiliser l'une, l'autre ou les deux. La [partie 3](#part-3-privacy-when-a-team-uses-it) concerne le cas où d'autres personnes aident pour vos lives : qui peut voir quoi, et les bonnes pratiques pour une équipe.

| | Alertes téléphone | Application téléphone |
|---|---|---|
| Ce que c'est | Un message sur votre téléphone dès que quelque chose se passe | Un complément de l'application sur votre PC : TT HostKit lui-même, à la taille d'un téléphone, dans n'importe quel navigateur |
| À utiliser pour | « Nova is LIVE », nouvelles publications, un enregistrement terminé | Consulter, rejouer un live avec son chat, les donateurs, les statistiques, lancer un enregistrement |
| Fonctionne où | Partout où votre téléphone a Internet | À la maison, sur le même Wi-Fi que votre PC |
| Il faut sur le téléphone | L'application gratuite **ntfy** | Rien à installer : juste un navigateur. Une tablette ou un autre ordinateur convient aussi |
| Il faut sur le PC | TT HostKit en marche | TT HostKit en marche |
| À configurer dans | Settings → **Notifications** | Settings → **Phone app** |

Le PC fait tout le travail dans les deux cas. Si le PC est éteint ou en veille, ou si TT HostKit est fermé, rien n'est vérifié et ni l'un ni l'autre n'a rien à montrer.

---

## Partie 1. Alertes téléphone

Les alertes passent par **ntfy**, un service de notification gratuit. Votre PC publie chaque alerte sur un canal privé, et l'application ntfy de votre téléphone l'affiche.

### Mise en place

1. Sur votre téléphone, installez **ntfy** depuis le Play Store (Android) ou l'App Store (iPhone).
2. Sur votre PC, ouvrez TT HostKit → **Settings** → **Notifications**. Un code s'affiche en haut.
3. Dans l'application ntfy, touchez **+** et scannez le code. Si l'appareil photo de votre téléphone ouvre une page web à la place, touchez **Subscribe** sur cette page.
4. De retour sur le PC, activez **ntfy push to phone**.
5. Appuyez sur **Send test to phone**. Votre téléphone doit vibrer en quelques secondes.

### Le voir sans téléphone

Settings → Notifications → **See it on a phone** montre l'écran verrouillé d'un téléphone avec des exemples des alertes que vos réglages enverraient, avec les mots de l'application. Rien n'est envoyé. L'aspect exact dépend du téléphone ; **Send test to phone** en vérifie un vrai.

### Choisir ce qui arrive sur votre téléphone

- **Quels événements.** Settings → Notifications a une ligne pour chaque type d'événement, avec un interrupteur pour le PC et un pour le téléphone.
- **Quels comptes.** Ouvrez un compte → ses propres réglages → **Alerts on**, pour couper un compte sans toucher aux autres.
- **Quand.** **Quiet hours** retient les alertes pendant la nuit ; **Do not disturb** retient tout jusqu'à ce que vous le coupiez.
- **Quel volume.** Chaque événement a une priorité de 1 à 5. L'application ntfy peut traiter les hautes priorités autrement, par exemple en les laissant passer malgré le mode ne pas déranger de votre téléphone.

### Garder le secret

Le nom du canal est long et aléatoire, et il fonctionne comme un mot de passe : **toute personne qui le connaît peut lire vos alertes**. Ne publiez pas de capture d'écran du code. S'il a pu fuiter, appuyez sur **New topic** dans Settings → Notifications et scannez le nouveau code.

Les alertes passent par le service ntfy.sh sur Internet. Elles contiennent ce que vous voyez dans l'alerte : le nom du compte et ce qui s'est passé. Si vous préférez ne pas utiliser un service public, ntfy peut tourner sur votre propre serveur ; mettez son adresse dans **ntfy server**.

### Alertes téléphone : quand quelque chose ne va pas

| Ce que vous voyez | Pourquoi | Que faire |
|---|---|---|
| Le test n'arrive jamais | Le téléphone n'est pas abonné à ce canal | Scannez de nouveau le code dans l'application ntfy, et vérifiez que le canal dans la liste de l'application correspond au lien affiché sur le PC. |
| Le test arrive, pas les vraies alertes | L'interrupteur téléphone de cet événement est coupé, ou les alertes du compte sont coupées | Settings → Notifications : activez la colonne téléphone pour les événements voulus. Vérifiez le **Alerts on** propre au compte. |
| Rien n'arrive à certaines heures | Quiet hours ou Do not disturb dans TT HostKit | Settings → Notifications → **Quiet**. **Quiet** en bas de la barre latérale indique si Do not disturb est activé. |
| Les alertes arrivent en retard sur Android | Le téléphone économise la batterie en mettant ntfy en veille | Réglages Android → Applications → ntfy → Batterie → **Unrestricted**. Dans ntfy, les réglages du canal peuvent aussi utiliser « instant delivery ». |
| Les alertes arrivent sans son | Les réglages de notification du téléphone pour ntfy | Réglages du téléphone → Notifications → ntfy : autorisez le son. Dans ntfy, vérifiez que le canal n'est pas en sourdine. |
| Rien du tout, et le PC affiche « ntfy failed » dans Logs | Le PC ne peut pas joindre le serveur ntfy | Vérifiez l'Internet du PC. Si vous utilisez un VPN ou un proxy, vérifiez qu'il autorise ntfy.sh. |
| Les alertes se sont arrêtées après « New topic » | Le téléphone écoute encore l'ancien canal | Scannez le nouveau code. Supprimez l'ancien canal dans l'application ntfy. |

---

## Partie 2. L'application téléphone

Activez-la et votre téléphone peut ouvrir TT HostKit dans son navigateur : pas de boutique d'applications, rien à installer, et rien n'est envoyé sur Internet. Votre téléphone ne parle qu'à votre propre PC.

C'est un **complément** de l'application sur votre PC, pas une application séparée avec ses propres données. Le PC continue de surveiller, d'enregistrer et de sauvegarder ; le complément est une fenêtre ouverte dessus. Comme c'est une page web que votre PC sert, **tout navigateur récent de votre réseau domestique peut l'ouvrir** : un téléphone, une tablette, un portable ou un autre PC.

### Ce que vous pouvez y faire

<table>
<tr>
<td><img src="images/phone_home.png" alt="The phone app's home: who is live now, quick buttons and recent activity"></td>
<td><img src="images/phone_replay.png" alt="A saved live on the phone: the recording with its chat in step"></td>
<td><img src="images/phone_insights.png" alt="Analytics on the phone: how gifting has gone over the period"></td>
<td><img src="images/phone_supporters.png" alt="Top supporters on the phone"></td>
</tr>
</table>

| Onglet | Ce qu'on y trouve |
|---|---|
| **Home** | Qui est en live maintenant, avec un chronomètre. Les boutons Check all, Pause et Quiet. Puis les mêmes sections que le Dashboard du PC, dans l'ordre choisi là-bas avec **Customise** : enregistrés et manqués, dernier live comparé à l'habitude, cette semaine, donateurs à remercier, espace restant, tendance des abonnés, activité récente. |
| **Accounts** | Chaque compte que vous surveillez. Ouvrez-en un pour sa tendance d'abonnés, ses lives, ses dernières publications et ses trois interrupteurs : watch, alerts, record every live. Ajoutez un compte avec **+**. |
| **Replays** | Chaque live sauvegardé. Ouvrez-en un pour **lire l'enregistrement avec son chat, ses cadeaux et ses battles qui défilent en phase**. Touchez une ligne de chat, un temps fort ou un invité pour y amener la vidéo. |
| **Insights** | Les statistiques du PC : vue d'ensemble, objectifs, cadeaux, donateurs, qui reconquérir, moment des cadeaux, battles, ce qui marche, meilleure durée, bilan de chaque publication, croissance des publications, meilleur moment pour publier, liste de remerciements, revenus par mois, chiffres importés de TikTok Studio et plus, sur n'importe quelle période. |
| **More** | Toute l'activité avec recherche, recherche parmi les comptes et les personnes, espace utilisé, sombre ou clair, la langue, et « Forget this phone ». |

**Langue.** L'application téléphone est dans la langue de l'application du PC, et change avec elle : choisissez-la sur le PC sous Settings → General → **Language**. Pour qu'un téléphone soit dans une autre langue, ouvrez **More → Language** sur ce téléphone et choisissez-en une ; **Same as the PC** revient en arrière. Seul ce téléphone change, et le choix y est gardé. Les chiffres et rapports calculés sur le PC restent dans la langue du PC. L'anglais est en tête de liste et s'écrit toujours « English ». L'arabe et l'ourdou sont affichés de droite à gauche. Les traductions ont été faites par machine et n'ont pas encore été relues par des locuteurs natifs ; le chat, les noms et les noms de cadeaux s'affichent tels que TikTok les envoie.

Quand un compte est en live, le toucher sur Home ouvre sa **live room** : spectateurs, diamants, likes et cadeaux au fil de leur évolution, les top donateurs jusque-là, le chat à mesure qu'il arrive, et des boutons **Record** et **Mark moment**.

### Ce qu'il vous faut

- TT HostKit 2.1 ou plus récent, ouvert sur votre PC. Un lien par aide, l'accès en lecture seule et les notes partagées demandent la 2.2.
- Le téléphone et le PC sur le **même Wi-Fi ou réseau domestique**.
- Tout navigateur récent : Chrome sur Android, Safari sur iPhone ou iPad, ou Edge, Chrome ou Safari sur un autre ordinateur.

### Jumeler votre téléphone

1. Sur le PC : **Settings** → **Phone app** → activez **Phone app**.
2. Si Windows affiche une boîte bleue **Windows Defender Firewall**, cochez **Private networks** et appuyez sur **Allow access**. C'est ce qui permet à votre téléphone d'atteindre le PC ; laissez « Public networks » décoché.
3. Un code apparaît en haut de cette page. Pointez l'**appareil photo** de votre téléphone dessus et touchez le lien qui s'affiche.
4. TT HostKit s'ouvre dans le navigateur du téléphone. Ce téléphone est maintenant jumelé et le reste.

Chaque téléphone se jumelle une seule fois. Pour jumeler un autre téléphone ou une tablette, scannez le même code avec.

### L'ouvrir sur une tablette ou un autre ordinateur

Une tablette se jumelle comme un téléphone : scannez le code avec son appareil photo. Un ordinateur n'a pas d'appareil photo à pointer, utilisez donc le lien.

1. Sur le PC qui fait tourner TT HostKit : Settings → Phone app → **Copy link**.
2. Envoyez le lien à vous-même, par exemple dans un e-mail ou une note que vous seul pouvez lire.
3. Sur l'autre ordinateur, ouvrez le lien dans son navigateur. Il est maintenant jumelé, comme un téléphone.

L'autre ordinateur doit être sur le même réseau. Le lien contient la clé de jumelage, envoyez-le donc seulement à vos propres appareils. Sur un grand écran, le complément reste une colonne bien rangée au milieu de la fenêtre.

### L'essayer d'abord sur le PC

Settings → Phone app → **Try it on this PC** ouvre l'application téléphone dans une fenêtre à la taille d'un téléphone sur l'ordinateur, avec vos propres données. Aucun téléphone n'est nécessaire, c'est donc un moyen rapide de voir ce qu'elle fait, et de distinguer une panne de l'application d'une panne du réseau : si cela marche ici mais pas sur le téléphone, la cause est le Wi-Fi, le pare-feu ou un VPN (voir le tableau plus bas).

La fenêtre utilise Edge ou Chrome s'il y en a un d'installé, sinon votre navigateur habituel.

### La mettre sur votre écran d'accueil

Elle s'ouvre alors en plein écran depuis une icône, comme n'importe quelle autre application.

- **Android (Chrome) :** touchez **⋮** en haut à droite → **Add to Home screen**.
- **iPhone (Safari) :** touchez le bouton **Share** → **Add to Home Screen**.

### Regarder seulement, ou regarder et contrôler

Settings → Phone app → **Let the phone make changes** (sous **Advanced** sur cette page).

- **On :** le téléphone peut mettre en pause et reprendre les vérifications, vérifier maintenant, couper les alertes, démarrer et arrêter un enregistrement, marquer un moment, ajouter un compte et basculer les trois interrupteurs d'un compte.
- **Off :** le téléphone ne peut que regarder.

Dans les deux cas, le téléphone **ne peut rien supprimer**, ne peut pas changer les autres réglages de l'application, et ne peut pas voir vos fichiers : on ne lui donne que les images et vidéos que TT HostKit a lui-même enregistrées.

### Envoyer un enregistrement à un téléphone

Sur la page **Recordings** du PC, appuyez sur les trois points d'un enregistrement → **Send to phone…** et scannez le code avec un téléphone jumelé sur le même Wi-Fi. L'enregistrement s'y lit, et le navigateur du téléphone peut le sauvegarder. Le code ne contient aucune clé : un téléphone non jumelé doit d'abord se jumeler. Seuls les enregistrements et les clips peuvent être envoyés ainsi.

### Le partager avec des aides : un lien par personne

Le code en haut de Settings → Phone app est **le vôtre**. Si d'autres personnes aident pour les lives, ne leur donnez pas votre code : donnez à chacune un lien à elle, avec son nom dessus. Vous pouvez alors voir qui est connecté, laisser certaines personnes seulement regarder, et arrêter une personne sans déranger les autres.

![Settings, Phone app: people who can connect, each with their own access](images/dark_phone_people.png)

![The phone app for a view-only helper](images/phone_view_only.png)

**Ajouter une personne**

1. Sur le PC : Settings → Phone app → **People who can connect**.
2. Saisissez son nom, choisissez **Full access** ou **View only**, et appuyez sur **Add a person**.
3. Un code et un lien apparaissent, **une seule fois**. La personne scanne le code avec son téléphone, ou vous lui envoyez le lien. Elle doit être sur le même Wi-Fi que le PC.

L'application ne garde qu'une forme brouillée de la clé de chaque personne, le lien ne peut donc pas être affiché une seconde fois. S'il est perdu, appuyez sur **New link** à côté de son nom ; l'ancien lien cesse de fonctionner immédiatement.

**Ce que chaque type de personne peut faire**

| | Vous (votre propre code) | Full access | View only |
|---|---|---|---|
| Voir qui est en live, replays, chat, donateurs, top donateurs, statistiques, activité | Oui | Oui | Oui |
| Lire la note de passation d'un compte | Oui | Oui | Oui |
| Lire les notes sur les spectateurs | Seulement si vous l'activez | Seulement si vous l'activez | Seulement si vous l'activez |
| Mettre en pause, vérifier maintenant, couper les alertes, enregistrer, marquer un moment, ajouter un compte, basculer les interrupteurs d'un compte | Oui | Oui | **Non** |
| Écrire des notes de passation, et des notes sur les spectateurs une fois partagées | Oui | Oui | Non, sauf si vous l'autorisez |
| Supprimer quoi que ce soit, changer d'autres réglages, voir vos fichiers, ajouter ou retirer des personnes | Non. Cela se fait sur le PC | Non | Non |

Une personne en lecture seule voit **View only** en haut de chaque écran, et les boutons qui modifient quelque chose n'y sont pas. La règle est appliquée par le PC, pas par la page : une modification envoyée depuis un téléphone en lecture seule est refusée, quoi que ce téléphone affiche. Désactiver **Let the phone make changes** interdit toute modification depuis tous les téléphones, le vôtre compris, y compris l'écriture de notes. Votre propre téléphone indique alors sous **More** que les modifications depuis un téléphone sont désactivées sur le PC.

L'écran de chaque personne indique qui elle est : **More** → **Signed in as Maya · view only**.

**Modifier ou retirer une personne**

- **Changer son accès :** choisissez Full access ou View only à côté de son nom. Cela s'applique dès sa toute prochaine touche.
- **Lui donner un nouveau lien :** **New link**. Le lien qu'elle avait cesse de fonctionner immédiatement.
- **La retirer :** la corbeille à côté de son nom, puis **Remove**. Son lien cesse de fonctionner et un téléphone qu'elle a ouvert est coupé en quelques secondes. Les notes qu'elle a écrites sont conservées, avec son nom. Personne d'autre n'est touché.

**New key** (à côté de votre propre code) ne change que votre propre code. Il ne retire pas les personnes de la liste : retirez-les là.

La liste montre quand chaque personne s'est connectée pour la dernière fois. Pointez cette ligne pour voir l'adresse sur votre réseau d'où elle venait.

### Notes que votre équipe partage

Il y a deux sortes de notes, et elles ne sont pas partagées de la même façon.

- Les **notes de passation** sont pour l'équipe. Toute personne jumelée peut toujours les lire.
- Les **notes sur les spectateurs** restent sur le PC. Aucun téléphone ne peut les lire ni les écrire tant que vous n'avez pas activé **Show notes about viewers in the phone app**. C'est désactivé par défaut, pour que des notes écrites pour vous seul ne soient pas montrées aux aides par accident.

**Une note sur un spectateur.** Une fois cela activé, ouvrez un donateur dans l'application téléphone (un compte → **Supporters** → une personne) pour lire la note le concernant, et l'écrire si vous en avez le droit : un anniversaire, ce qu'il aime, ce qui a été promis. C'est la même note que l'application du PC montre quand vous ouvrez ce donateur, et le PC dit de laquelle il s'agit : « Private note (only on this PC) » ou une note que les personnes jumelées peuvent lire. En dessous figure qui l'a modifiée en dernier et quand, par exemple « Last edited by Maya, 2 h ago », et **History** liste chaque version précédente. Un petit crayon à côté d'un nom dans la liste Supporters signifie que cette personne a une note.

Si deux personnes modifient la même note au même moment, c'est la dernière sauvegarde qui est affichée. Le texte précédent n'est **pas perdu** : il est dans History, et la personne qui a sauvegardé en second est prévenue que la note avait changé pendant qu'elle écrivait. Sur le PC, l'application demande d'abord : si quelqu'un a modifié une note sur un spectateur pendant que vous l'aviez ouverte, elle montre sa note et la vôtre et rien n'est sauvegardé tant que vous n'avez pas choisi **Keep theirs**, **Keep mine** ou **Go back** pour continuer à modifier.

**Une note de passation sur un compte.** Une courte note « pour qui prend la suite », en haut de l'écran de ce compte : ce qui est prévu, ce qu'il faut surveiller. Toute personne jumelée peut la lire, quel que soit l'interrupteur des notes sur les spectateurs. Sur le PC, elle est en haut de l'Overview du compte. Elle a la même ligne « last edited by » et le même History.

Les notes sont du texte brut, jusqu'à 2 000 caractères pour un spectateur et 500 pour une note de passation.

Deux interrupteurs dans Settings → Phone app → **Notes** (sous **Advanced** sur cette page) :

- **Show notes about viewers in the phone app.** Désactivé par défaut : les notes sur les spectateurs restent sur le PC, et aucun téléphone jumelé ne peut les lire ni les écrire. Activez-le et toute personne jumelée peut les lire sur la page d'un donateur. Relisez vos notes d'abord : tout ce qui a été écrit pour vous seul sera vu par vos aides.
- **View-only people may write notes.** Désactivé par défaut. Activez-le pour laisser les personnes en lecture seule écrire des notes de passation et, quand elles sont partagées, des notes sur les spectateurs. Elles ne peuvent toujours rien changer d'autre.

### Qui peut voir quoi

Dit clairement, pour qu'il n'y ait pas de surprise :

- **Toute personne que vous avez jumelée**, avec votre code ou un lien à elle, voit ce que l'application a enregistré sur les comptes que vous surveillez : lives, chat, cadeaux, donateurs, enregistrements, publications, statistiques, activité, espace disque utilisé, et notes de passation. View only limite ce qu'une personne peut **changer**, pas ce qu'elle peut **voir**.
- Les **notes sur les spectateurs** ne sont vues de personne sur un téléphone tant que vous n'activez pas « Show notes about viewers in the phone app ». Une fois activé, toutes les personnes jumelées les voient.
- **Le nom d'une personne** s'affiche à côté des notes qu'elle écrit, pour toutes les personnes jumelées.
- **Vous**, sur le PC, voyez le nom de chaque personne, son accès, sa dernière connexion et l'adresse sur votre réseau d'où elle s'est connectée. Rien d'autre sur son téléphone n'est enregistré.
- **Personne en dehors de votre réseau** ne voit quoi que ce soit. L'application téléphone ne répond qu'aux appareils du même réseau que le PC, et rien n'y est envoyé sur Internet. Une aide dans une autre maison ne peut pas l'utiliser ; pour elle, utilisez les alertes téléphone ou les alertes d'équipe dans Settings → Notifications.
- **Effacer une personne** à sa demande (ses données, depuis le PC) supprime aussi la note la concernant et chacune de ses versions précédentes.

### Comment elle reste sûre

- Elle est **désactivée** tant que vous ne l'activez pas.
- Elle ne répond qu'aux appareils du propre réseau de ce PC. Un appel venant d'Internet, ou de l'autre côté d'un VPN, est refusé quelle que soit la clé qu'il détient.
- Rien ne s'ouvre sans la **clé de jumelage**, qui est dans le code que vous scannez. Traitez une photo de ce code comme un mot de passe.
- La clé est bien trop longue pour être devinée. Après dix mauvaises clés depuis une même adresse de votre réseau en dix minutes, cette adresse doit attendre dix minutes ; la bonne clé fonctionne toujours immédiatement, personne ne peut donc vous bloquer.
- Pour dissocier un téléphone : sur ce téléphone, **More** → **Forget this phone**.
- Pour dissocier d'un coup tous les téléphones qui ont utilisé **votre propre code** : sur le PC, Settings → Phone app → **New key**. Un téléphone connecté à cet instant est coupé en quelques secondes. Scannez ensuite le nouveau code sur les téléphones que vous voulez garder.
- Pour arrêter une personne que vous avez ajoutée : Settings → Phone app → **People who can connect** → la corbeille à côté de son nom. Elle est coupée en quelques secondes. La clé de chaque personne lui est propre, et seule une forme brouillée en est gardée sur le PC.
- Pour arrêter tout le monde d'un coup : désactivez **Phone app**.

Une chose à savoir : à l'intérieur de votre réseau domestique, la connexion n'est pas chiffrée, comme pour une imprimante ou une télé connectée. Utilisez-la sur un réseau de confiance. Ne l'activez pas quand le PC est sur un Wi-Fi public comme celui d'un café ou d'un hôtel.

### L'application téléphone : quand quelque chose ne va pas

| Ce que vous voyez | Pourquoi | Que faire |
|---|---|---|
| La page ne se charge jamais (« site can't be reached ») | Le téléphone et le PC ne sont pas sur le même réseau | Mettez le téléphone sur le même Wi-Fi que le PC. Les données mobiles ne marcheront pas. Un réseau Wi-Fi **invité** ne peut généralement pas joindre les autres appareils : utilisez le principal. |
| Elle ne se charge jamais, et les deux sont sur le même Wi-Fi | Le pare-feu Windows la bloque | Sur le PC : Démarrer → tapez **Allow an app through Windows Firewall** → Change settings → trouvez **Python** (TT HostKit s'appuie dessus) → cochez **Private** → OK. Puis réessayez. |
| Elle ne se charge jamais, et le pare-feu est autorisé | Un VPN sur le PC le coupe du réseau domestique | Dans l'application VPN, activez « allow local network access » (cela peut s'appeler LAN access ou split tunnelling). Sans cela, un VPN cache le PC à votre téléphone. |
| Cela marchait, et maintenant ne se charge plus | Le PC s'est mis en veille, TT HostKit a été fermé, ou le routeur a donné une nouvelle adresse au PC | Réveillez le PC et ouvrez TT HostKit. Si cela échoue encore, scannez de nouveau le code : l'adresse qu'il contient est toujours l'actuelle. |
| La page « Pair this phone » apparaît | Ce téléphone n'a pas de clé, ou la clé a été changée avec **New key** | Scannez de nouveau le code dans Settings → Phone app. |
| « That code is no longer valid » | Le code a été scanné depuis une ancienne photo ou un ancien lien | Scannez le code tel qu'il est sur l'écran du PC maintenant. |
| « Too many wrong tries » | Dix mauvaises clés sont venues de ce téléphone, souvent d'un ancien lien | Scannez le code tel qu'il est sur l'écran du PC maintenant. La bonne clé fonctionne immédiatement. |
| Settings indique « could not start on this port » | Un autre programme utilise ce numéro de port | Settings → Phone app → **Port** : essayez 8788 ou 8790. Le code se met à jour tout seul ; scannez-le de nouveau. |
| Aucun code n'est affiché | L'application téléphone est désactivée | Activez **Phone app** sur cette page. |
| Un replay montre le chat mais « No recording for this live » | Ce live n'a pas été enregistré | Activez **Record every live** pour le compte. Le chat, les cadeaux et les chiffres sont sauvegardés pour chaque live que l'application rejoint (Settings → Live → **Auto-connect to live chat**). |
| « The recording cannot play in a phone browser » | Il a été sauvegardé en MKV, que les téléphones ne lisent pas | Settings → Live → **Recording format** → MP4. Les enregistrements faits à partir de là se lisent sur le téléphone. |
| La vidéo est noire ou ne démarre pas, sur un téléphone plus ancien | L'enregistrement utilise un format vidéo récent que le téléphone ne sait pas décoder | Settings → Live → Smaller recordings → **Encode with** → **H.264: plays everywhere**, pour les enregistrements faits à partir de là. Lisez celui-ci sur le PC. |
| Des boutons comme Record manquent | Le contrôle est désactivé | Settings → Phone app → Advanced → **Let the phone make changes**. |
| « View only » est en haut, et des boutons manquent | Ce téléphone a été jumelé avec un lien en lecture seule | Le propriétaire le change sur le PC : Settings → Phone app → People who can connect → **Full access** à côté de votre nom. |
| Une aide voit soudain « Pair this phone » | Elle a été retirée, ou a reçu un nouveau lien | Envoyez-lui le nouveau lien, ou ajoutez-la de nouveau dans People who can connect. |
| Il n'y a pas de note sur la page d'un donateur | Les notes sur les spectateurs restent sur le PC tant que vous ne les partagez pas | Settings → Phone app → Advanced → Notes → **Show notes about viewers in the phone app**. Toutes les personnes jumelées pourront alors les lire. |
| « Too many wrong tries » sur le téléphone d'une aide seulement | Ce téléphone a continué d'ouvrir un ancien lien | Donnez-lui un **New link**. Les autres ne sont pas touchés : le compte est tenu pour chaque adresse de votre réseau. |
| La live room indique « not connected to this live's chat » | L'application n'a pas rejoint ce salon | Settings → Live → **Auto-connect to live chat**, ou ouvrez le live dans le lecteur sur le PC. |
| L'application téléphone est dans une langue que je ne sais pas lire | La langue du PC a été changée, ou une langue a été choisie sur ce téléphone | Sur le téléphone : **More** (le dernier onglet) → ouvrez la liste déroulante de cet écran → **English**. Elle est près du haut de la liste et toujours écrite « English ». Pour changer le PC et tous les téléphones qui le suivent, voir [Dépannage](troubleshooting.md#language). |
| Les chiffres semblent anciens | La page était en arrière-plan | Rouvrez-la ; elle se rafraîchit toute seule. Tirez vers le bas ou rouvrez l'onglet sinon. |
| Cela ne marche pas hors de chez moi | Par conception | L'application téléphone est pour votre réseau domestique. Hors de chez vous, utilisez les alertes téléphone (partie 1). |

Toujours bloqué ? Voir [Dépannage](troubleshooting.md), ou [ouvrez un ticket](https://github.com/tthostkit/tthostkit/issues/new/choose) en indiquant ce que vous avez essayé.

---

## Partie 3. Confidentialité quand une équipe l'utilise

TT HostKit enregistre ce que d'autres personnes ont fait dans des lives publics : leurs noms, leurs commentaires, leurs cadeaux, et les enregistrements où elles apparaissent. Seul, cela reste sur votre PC. Avec une équipe, une partie parvient à d'autres personnes. Cette partie dit exactement quoi, et comment garder cela en ordre.

### Toutes les façons dont quelque chose parvient à une autre personne

| Ce que vous activez ou faites | Ce qui quitte le PC | Qui peut alors le voir | Comment l'arrêter |
|---|---|---|---|
| L'application téléphone, avec votre propre code | Rien ne va sur Internet. Les appareils de votre réseau qui détiennent votre clé peuvent lire ce que l'application a enregistré | Vous, sur vos propres appareils | **New key** (cela ne change que votre propre code ; les aides gardent leurs liens), ou désactivez l'application téléphone |
| Un lien pour une aide (full access ou view only) | La même chose, pour l'appareil de cette personne | Cette personne : lives, chat, cadeaux, donateurs, enregistrements, publications, statistiques, activité, notes de passation | La corbeille à côté de son nom |
| **Show notes about viewers in the phone app** (désactivé par défaut) | Vos notes sur les spectateurs, vers les appareils jumelés | Toutes les personnes jumelées, avec le nom de celle qui a écrit chaque note | Désactivez-le de nouveau |
| Alertes téléphone (ntfy) | Le texte de chaque alerte, via le service ntfy | Toute personne qui connaît le nom de votre canal | **New topic** |
| **Alerts for a team** (Discord ou Telegram) | Le texte de chaque alerte que vous avez cochée, et son lien s'il en a un. Pas d'images, pas de fichiers | Tout le monde dans ce canal ou cette discussion, et Discord ou Telegram eux-mêmes | Désactivez le canal ; supprimez le webhook ou révoquez le token du bot |
| Un **Report** d'un live, une liste de remerciements, une liste exportée | Un fichier ou un texte que vous envoyez vous-même | Qui vous l'envoyez, et ceux à qui cette personne le transmet | Impossible à reprendre une fois envoyé |
| **Send to phone…** | Un enregistrement, vers un téléphone jumelé sur votre réseau | La personne qui tient ce téléphone, qui peut sauvegarder le fichier | Impossible à reprendre une fois sauvegardé |
| **Move to another PC** | Un fichier zip avec la base de données et ce que vous avez coché | Qui détient le fichier. Il n'a pas de mot de passe | Supprimez le fichier après le déménagement |

Rien dans ce tableau n'est actif tant que vous ne l'activez pas ou ne le faites pas. L'application n'a pas de serveur à elle, et pas de télémétrie.

### Ce que view only veut dire et ne veut pas dire

**View only** empêche une personne de changer des choses : elle ne peut pas mettre en pause, enregistrer, marquer un moment, ajouter un compte ni, sauf si vous l'autorisez, écrire des notes. Cela ne cache rien. Une aide en lecture seule lit le même chat, les mêmes cadeaux, les mêmes donateurs et les mêmes statistiques que vous, chiffres d'argent compris. Si quelqu'un ne doit pas voir cela, ne le jumelez pas ; envoyez-lui un rapport ou utilisez les alertes d'équipe.

### Ce que vous, le propriétaire, pouvez voir des aides

Le nom de chaque personne, son accès, sa dernière connexion et l'adresse sur votre réseau d'où elle s'est connectée. Rien d'autre sur son téléphone n'est enregistré. Son nom s'affiche à côté des notes qu'elle écrit, pour toutes les personnes jumelées, et il reste sur ces notes après que vous l'avez retirée.

### Ce qui est gardé où

- **Clés de jumelage.** L'application ne garde qu'une forme brouillée de la clé de chaque aide, un lien ne peut donc pas être montré deux fois. Votre propre clé de jumelage, et les clés Discord et Telegram, sont gardées telles quelles dans le fichier de réglages sur le PC : toute personne qui peut ouvrir votre compte Windows peut les lire.
- **Sur votre réseau**, la connexion de l'application téléphone n'est pas chiffrée. Utilisez-la sur un réseau de confiance.
- **Un fichier pour un autre PC** ne contient ni la liste des aides ni aucune clé de jumelage. Importer un fichier laisse les jumelages de ce PC tels qu'ils étaient ; sur un nouveau PC, vous activez donc l'application téléphone et ajoutez de nouveau vos aides.

### Quand un spectateur demande à être retiré

Sur le PC, faites un clic droit sur la personne → **Erase this person's data…**. Cela supprime ce que l'application a enregistré sur elle, y compris votre note la concernant et chacune de ses versions précédentes, et peut empêcher qu'elle soit enregistrée de nouveau. Cela ne peut pas atteindre ce qui a déjà quitté le PC : un rapport envoyé à quelqu'un, un message Discord ou Telegram, un enregistrement sauvegardé sur le téléphone d'une aide, un fichier fait pour un autre PC. Demandez à ceux qui les détiennent de les supprimer. Les enregistrements, clips et captures d'écran où la personne apparaît ne sont pas modifiés non plus ; supprimez les fichiers si elle doit en disparaître. Les détails sont dans la [FAQ](faq.md#a-viewer-asked-me-to-remove-their-data-how-do-i-do-that).

### Bonnes pratiques pour une équipe

1. **Un lien par personne.** Ne partagez jamais votre propre code ni le lien d'une aide avec une deuxième personne. Ainsi, retirer une personne ne dérange personne d'autre, et chaque note porte le bon nom.
2. **Commencez par View only.** Donnez Full access aux personnes qui ont vraiment besoin de mettre en pause, d'enregistrer ou d'ajouter des comptes.
3. **Relisez vos notes avant de les partager.** N'activez les notes sur les spectateurs que lorsque tout ce qu'elles contiennent peut être lu par toute l'équipe. Écrivez les notes comme si le spectateur pouvait un jour demander à les voir.
4. **Retirez les personnes quand elles quittent l'équipe,** le jour même. Regardez « last connected » de temps en temps ; retirez toute personne que vous ne reconnaissez pas et appuyez sur **New key** pour votre propre code.
5. **Gardez les alertes d'équipe dans un canal privé.** Utilisez un canal Discord ou une discussion Telegram où il n'y a que l'équipe, et ne cochez que les alertes dont l'équipe a besoin. Les alertes peuvent contenir le nom ou les mots d'un spectateur.
6. **Traitez liens, codes et clés comme des mots de passe.** Envoyez un lien de jumelage directement à la personne, jamais dans un groupe. Ne publiez pas de capture d'écran de la page Phone app ou Notifications.
7. **Envoyez les rapports seulement à l'hôte et aux personnes que l'hôte désigne.** Ils listent les spectateurs et ce que chacun a donné.
8. **Supprimez ce qui n'était nécessaire qu'une fois :** un fichier fait pour un autre PC, un enregistrement envoyé à un téléphone, une liste exportée.
9. **Les enregistrements d'autres personnes sont votre responsabilité.** Le droit d'enregistrer, de garder ou de publier le live de quelqu'un d'autre dépend de la loi là où vous êtes et de ses droits. Convenez dans l'équipe de qui peut publier quoi, et supprimez un enregistrement quand la personne qui y figure le demande.
10. **Seulement sur un réseau de confiance.** Désactivez l'application téléphone quand le PC est sur un Wi-Fi public.
