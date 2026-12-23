CTR Nitro-Fueled Randomizer
===========================

(English version: README_EN.txt)

Randomizer pour le mode Aventure de Crash Team Racing Nitro-Fueled, joué sur PC avec le port
OCTR-NitroFueled-PC v0.5.1 ou plus récent (https://github.com/Ryu7w7/OCTR-NitroFueled-PC). Les ports plus
anciens plantent ou se figent pendant les chargements.

Ce qu'il peut mélanger :
- les circuits derrière les portails (40 circuits : CTR, Crash Nitro Kart, Grand Prix) et les arènes des
  défis cristaux (12 arènes) ;
- les récompenses (trophées, clés de boss, gemmes, jetons CTR, reliques) ;
- les coupes de gemmes ;
- ce qu'il faut pour ouvrir chaque portail (trophées, clés, reliques, gemmes ou jetons) ;
- les emplacements des portails au hub (une bataille ou une coupe peut se trouver à la place d'une course).
Une logique vérifie que chaque graine peut toujours être finie à 100 %.
Confort (onglet « Confort », chaque option se coche à part) :
- passer les indices d'Aku Aku et les cinématiques d'ouverture des portes déjà ouvertes par vos clés ;
- afficher la réserve de boost dans la barre de dérapage (style classique), quand vous ne dérapez pas ;
- pouvoir passer les podiums dès le début, sans attendre la fin de l'animation.
Avec les récompenses mélangées, la mini-carte du hub ne coche un portail que quand ses 3 reliques sont gagnées.

Bon à savoir : les portails Slide Coliseum et Turbo Track ne proposent qu'une course à relique, comme dans
le jeu d'origine (ni trophée, ni défi CTR). Ils gardent ce fonctionnement quel que soit le circuit qu'ils
lancent et l'endroit où ils sont posés : un portail qui lance par exemple Jungle Boogie peut donc ne
proposer qu'une relique.

Il faut
-------
- le jeu (version 01.21) installé avec le port PC ;
- rien d'autre : le programme CTRNF-Randomizer.exe contient tout.

Utilisation
-----------
1. Télécharger CTRNF-Randomizer.exe dans la page « Releases » du dépôt
   (https://github.com/kyogre21/ctrnf-modkit/releases/latest) et le lancer.
   Windows peut afficher « Windows a protégé votre ordinateur » (programme non signé) : cliquer sur
   « Informations complémentaires » puis « Exécuter quand même ».
2. Choisir le dossier du port (celui qui contient bin, patches et out). La fenêtre vérifie la version du jeu.
3. Taper une graine (ou la laisser vide), régler les options dans les onglets (la souris sur une option
   affiche son aide).
4. Cliquer sur « Générer et installer » : le patch est posé dans le dossier patches du port, la graine et
   son journal dans graines_randomizer.
5. Lancer le jeu et commencer une NOUVELLE aventure.

Pour rejouer au jeu normal : supprimer patches\Randomizer.xml dans le dossier du port.

Fichiers posés dans le dossier du jeu
-------------------------------------
Les podiums rapides et la coche des reliques sur la mini-carte modifient deux scripts du jeu. Le logiciel les
lit dans vos archives, les modifie de quelques octets et les pose dans de petites archives à lui, que le jeu
charge au démarrage, dans le dossier archives du jeu (trouvé grâce à launcher.ini du port) :
- archives\update3.pak : coche des reliques sur la mini-carte (avec les récompenses mélangées) ;
- archives\update_hub3.pak : podiums passables dès le début.
Les fichiers du jeu ne sont jamais modifiés : supprimer ces deux archives remet le jeu d'origine. Le logiciel
retire lui-même ses fichiers quand l'option correspondante est coupée. update3.pak est partagé avec l'outil des
autocollants (dossier autocollants de ce dépôt) : la supprimer retire aussi vos autocollants.

Avec Python 3.10 ou plus récent installé, on peut aussi lancer le code source : « Lancer le randomizer.bat »,
ou sans fenêtre : python -m ctrnf_rando --help

Ce dépôt ne contient aucun fichier du jeu : il faut posséder le jeu.

Nouveautés
----------
0.5.4
- Corrigé : avec le port OCTR v0.9.9, notre update4.pak empêchait le port de charger ses propres contenus (plantages
  possibles en ligne). Tout est maintenant dans update3.pak ; les anciennes archives y sont rangées toutes seules.

0.5.1
- Corrigé : avec le port OCTR v0.8.3 ou plus récent, le jeu restait sur un écran noir au lancement (journal du
  port : « native Online mode callback could not be installed »). Le port pose maintenant son propre crochet au
  début de la fonction de chargement des niveaux et exige qu'elle soit intacte ; le randomizer pose le sien juste
  après. Il faut générer une nouvelle graine : un Randomizer.xml d'une version plus ancienne bloque toujours.

0.5.0
- Corrigé : sans autocollants (pas d'archives\update3.pak), le jeu ne chargeait jamais la mini-carte des reliques
  (archives\update4.pak), car il s'arrête à la première archive « updateN » absente. Un « bouche-trou » (un fichier
  du jeu recopié à l'identique, sans effet) prend maintenant la place vide ; il est retiré quand il ne sert plus.
- Dans le Mod Kit : l'interface existe aussi en anglais, et l'onglet Confort propose « Recommencer / Continuer » à la
  fin de chaque course relique (archives\update5.pak).

0.4.0
- Onglet « Confort », nouvelle case (cochée par défaut) : en course aux reliques, la cible affichée sous le chrono
  commence au temps platine. Quand votre chrono le dépasse, elle passe au temps or, puis au temps saphir, avec
  l'icône et la couleur du palier. Les récompenses ne changent pas.
- Le code de partage contient cette option. Les codes faits avec la 0.3.x restent lisibles.

0.3.1
- Corrigé : dans une aventure toute neuve (avant le premier redémarrage du jeu), une course gagnée pouvait ne rien
  donner : la course restait proposée et l'objet n'arrivait pas. Ça arrivait quand le portail lance un circuit
  d'Aventure dont le portail d'origine était déjà gagné (ex. : un portail qui lance Crash Cove, après avoir gagné le
  portail de Crash Cove). Partie commencée avec une version plus ancienne : relancer le jeu une fois, puis rejouer la
  course, suffit.

0.3.0
- Code de partage : après « Générer et installer », un code de 12 caractères (ex. D0W0-09N5-2EH9) contient la
  graine et toutes les options, confort compris. Vos adversaires le collent et cliquent « Utiliser » : même partie,
  même empreinte. Idéal pour s'affronter sur la même graine. Une lettre de contrôle repère les fautes de frappe.
- Préréglages : boutons Découverte, Classique et Chaos, qui règlent les options du tirage d'un coup (le confort ne
  change pas).
- Le randomizer s'utilise aussi dans le CTRNF Mod Kit (un onglet).
- Corrigé : aucune origine de circuits cochée avec « doublons » ne faisait rien ; une graine comme « ² » plantait.
- Les archives update4.pak / update_hub3.pak sont écrites d'un coup (jamais à moitié, même jeu ouvert) ; un
  Randomizer.xml qui n'est pas à nous n'est jamais écrasé ; launcher.ini avec guillemets lu correctement.

0.2.0
- Onglet « Confort » : deux nouvelles cases, cochées par défaut.
  - Réserve de boost : quand vous ne dérapez pas, la barre de dérapage (style classique) montre votre
    réserve de boost. Elle se remplit quand vous enchaînez les turbos (pleine = 5 s ou plus).
  - Podiums rapides : l'écran « appuyez pour passer » s'ouvre dès le début de l'animation du podium.
- La case des indices d'Aku Aku passe aussi les cinématiques d'ouverture des portes déjà ouvertes par vos clés.
- Récompenses mélangées : la mini-carte du hub ne coche un portail que quand ses 3 reliques sont gagnées.
- Corrigé : la clé de boss gagnée restait cachée derrière le pilote sur le podium.
- Corrigé : la cinématique du boss se lance au nombre de trophées demandé par son garage, et non plus quand
  toutes les courses du monde sont gagnées.
- Corrigé : dans les menus de progression, une coupe déplacée sur une ligne de course faussait les icônes ;
  la ligne montre maintenant le nom de la coupe, sans icône.
- « Lancer le randomizer.bat » renvoie vers CTRNF-Randomizer.exe quand Python n'est pas installé.
Une graine générée avec une version précédente doit être regénérée (même numéro) pour avoir ces ajouts.

0.1.1
- Corrigé : plantage au passage à la 2e course d'une coupe ; halo « ouvert » sur un portail fermé ; menus de
  progression qui montraient le portail d'origine au lieu de celui posé à cet endroit.

Crédits
-------
- Idée inspirée du CTR-Randomizer d'icebound777 pour la version PS1
  (https://github.com/icebound777/CTR-Randomizer-Standalone, licence MIT).
- Port PC : CTR-NitroFueled-PC et sa version OCTR-NitroFueled-PC.

Licence : MIT (fichier LICENSE).
