# Politique de signature du code

**État : l'installateur n'est pas encore signé pour Windows.** TT HostKit prépare sa demande auprès de la
SignPath Foundation pour la signature de code gratuite des projets open source. Tant qu'elle n'est pas acceptée,
`TTHostKit-Setup.exe` n'est pas signé, Windows affiche son avertissement « Windows protected your PC », et
chaque version publie des sommes de contrôle SHA-256 pour qu'un téléchargement puisse être vérifié.

**La copie du Microsoft Store est signée.** Depuis la version 2.2.4, chaque version génère aussi un paquet Microsoft Store (MSIX) à partir du même code source. Le Store signe ce paquet : une copie installée depuis le Store s'ouvre donc sans l'avertissement. L'installateur sur GitHub n'a pas changé et n'est toujours pas signé.

Par ailleurs, depuis la version 2.2.0, l'application vérifie elle-même ses mises à jour : la liste des sommes de contrôle de la version
est signée avec une clé qui appartient à ce projet, et l'application refuse une mise à jour dont la liste n'est pas
signée avec elle. Ce n'est pas un certificat de signature de code Windows, et il ne fait pas disparaître l'avertissement.
Voir [La clé de mise à jour du projet](#the-projects-own-update-key).

Une fois le projet accepté, les versions porteront cette mention :

> Free code signing provided by SignPath.io, certificate by SignPath Foundation

Le certificat appartient à la SignPath Foundation : Windows affichera donc **SignPath Foundation**
comme éditeur de l'installateur.

## Ce qui est signé

Seulement `TTHostKit-Setup.exe`, l'installateur, construit à partir du code source de
[tthostkit/tthostkit](https://github.com/tthostkit/tthostkit). Il contient les fichiers de ce projet
et rien qui vienne d'ailleurs ; la liste complète figure dans les
[mentions des composants tiers](https://github.com/tthostkit/tthostkit/blob/main/THIRD-PARTY-NOTICES.md).

## La clé de mise à jour du projet

`SHA256SUMS.txt`, la liste des sommes de contrôle des fichiers Windows d'une version, est signée pendant la construction
avec une clé Ed25519. La signature est publiée à côté, sous le nom `SHA256SUMS.txt.sig`. La moitié
privée est un secret du dépôt GitHub, utilisé uniquement par la construction ; la moitié publique est dans l'application
(`tthostkit/update_key.py`). Avant d'installer une mise à jour, l'application vérifie la signature de la
liste, puis le téléchargement par rapport à la liste, et n'installe rien si l'une des deux vérifications échoue.

Depuis la version 2.2.0, la liste des sommes de contrôle des fichiers Mac (`SHA256SUMS-mac-*.txt`) est signée de la
même façon, avec sa signature à côté. Rien ne vérifie cette signature à votre place : elle est là pour
quiconque veut vérifier à la main un téléchargement Mac.

Ce que cela ne couvre pas : l'installateur qu'une personne télécharge à la main, les lignes d'installation Windows et Mac
(elles ne vérifient que la somme de contrôle) et un git clone. Cela ne protège pas non plus contre quelqu'un qui
aurait pris le contrôle du dépôt lui-même.

## Comment une version est construite

1. Une étiquette de version (par exemple `v2.0.4`) est poussée dans le dépôt.
2. GitHub Actions exécute [`build-installer.yml`](https://github.com/tthostkit/tthostkit/blob/main/.github/workflows/build-installer.yml)
   sur une machine Windows hébergée par GitHub. Rien n'est construit sur un ordinateur personnel.
3. La construction compresse les fichiers suivis par git et compile l'installateur. Elle installe ensuite le résultat
   dans un dossier temporaire, y exécute les tests de l'application, puis le désinstalle.
4. Après l'acceptation, la même exécution enverra l'installateur à SignPath. Une demande de signature est
   approuvée à la main pour chaque version, et SignPath vérifie que le fichier vient de cette construction de
   ce dépôt.
5. La même exécution joint l'installateur, le zip, leurs sommes de contrôle SHA-256, la signature de
   cette liste et les scripts d'installation à une version GitHub en brouillon pour l'étiquette. La seule étape faite par une personne est de lire ce brouillon et de le publier ;
   aucun fichier n'est téléchargé puis renvoyé à la main.

## Rôles de l'équipe

| Rôle | Qui |
|---|---|
| Auteurs de commits et relecteurs | [Propriétaires de l'organisation TTHostKit](https://github.com/orgs/TTHostKit/people?query=role%3Aowner) |
| Approbateurs | [Propriétaires de l'organisation TTHostKit](https://github.com/orgs/TTHostKit/people?query=role%3Aowner) |

Le projet a un seul mainteneur, KIT ([@kit.surii](https://www.tiktok.com/@kit.surii)), qui écrit
le code, relit chaque contribution de toute autre personne avant qu'elle soit fusionnée, et approuve chaque
demande de signature. Toutes les personnes ayant un accès utilisent une connexion multifacteur sur GitHub et sur SignPath.

## Politique de confidentialité

TT HostKit n'a ni compte ni serveur propre, et n'envoie à personne ni télémétrie, ni statistiques, ni rapports
de plantage. Ce qu'il enregistre reste sur le PC de l'utilisateur.

Pour faire son travail, il se connecte aux services suivants, et à rien d'autre :

- **TikTok**, pour vérifier les comptes ajoutés par l'utilisateur, lire et enregistrer les lives, et lire le chat des lives.
- **Un service de signature (Euler Stream)** utilisé par la bibliothèque open source TikTokLive pour ouvrir la
  connexion au chat du live. Il reçoit le nom d'utilisateur du live auquel on se connecte.
- **GitHub**, une fois par jour par défaut, pour voir s'il existe une version plus récente ; cela peut être désactivé
  dans Settings → Updates. Aussi l'index des paquets Python (PyPI) : quand l'application se met à jour elle-même, et
  une fois par jour par défaut pour garder à jour les outils de téléchargement, ce qui peut être désactivé au même endroit.
- **ntfy.sh**, seulement si l'utilisateur active les notifications sur téléphone. C'est désactivé par défaut.
- **Discord ou Telegram**, seulement si l'utilisateur configure des alertes pour une équipe avec son propre webhook ou
  son propre bot. C'est désactivé par défaut, et seul le texte des alertes choisies est envoyé.

L'application mobile, également désactivée par défaut, est servie par le PC de l'utilisateur aux appareils de son propre
réseau et n'envoie rien sur Internet.

La déclaration complète se trouve sur la [page de confidentialité](https://tthostkit.github.io/privacy.html), et
l'installateur y renvoie avant que quoi que ce soit soit installé.

## Installation et suppression

L'installateur indique ce qu'il va ajouter (des raccourcis, et le démarrage avec Windows, chacun avec sa propre case
à cocher) avant de rien faire, ne demande aucun droit d'administrateur, et enregistre un programme de désinstallation
dans Windows Settings → Apps. La désinstallation conserve les enregistrements, les données et les réglages de l'utilisateur.

## Signaler un problème

Si vous pensez qu'un fichier signé pour ce projet enfreint les règles de SignPath, écrivez à
support@signpath.io. Pour tout autre sujet, [ouvrez un ticket](https://github.com/tthostkit/tthostkit/issues).
