---
title: "Minecraft Education en Linux: un llançador en AppImage i una alternativa lliure"
date: 2026-11-29
weight: 5
secciones: ["herramientas", "aula"]
oficial: false
entradilla: "La comunitat comparteix mce-linux, que executa la versió Android del joc dins de Waydroid, i recorda VoxeLibre sobre Luanti com a opció lliure. El Desafiament de la GVA, però, lliga a la versió oficial."
fuentes:
  - titulo: "mce-linux (fork d'Eduardo Millán)"
    url: "https://github.com/eduardomillan/mce-linux"
    medio: "GitHub"
  - titulo: "mce-linux (projecte original de ray491)"
    url: "https://github.com/ray491/mce-linux"
    medio: "GitHub"
  - titulo: "VoxeLibre (abans MineClone2), de Wuzzy"
    url: "https://content.luanti.org/packages/Wuzzy/mineclone2/"
    medio: "Luanti ContentDB"
conversacion:
  - "https://t.me/edutictac/112653"
  - "https://t.me/comunitat_lliurex/50580"
  - "https://t.me/edutictac/112658"
  - "https://t.me/edutictac/112661"
  - "https://t.me/edutictac/112662"
  - "https://t.me/edutictac/112671"
---
Minecraft Education no té versió per a Linux. **Eduardo Millán** ha compartit el seu fork de **mce-linux**, un projecte de **ray491** que empaqueta en un AppImage un llançador per a LliureX i altres distribucions amb Wayland.

Segons la seua documentació, el llançador instal·la Waydroid (Android en un contenidor), descarrega i instal·la l'aplicació Android de Minecraft Education i l'obri en una finestra de l'escriptori. Tot queda en la carpeta de dades de l'aplicació.

- Requerix un equip x86_64, sessió Wayland, uns 6 GB de disc i 4 GB de RAM, i la contrasenya d'administració la primera vegada.
- La primera execució descarrega uns 2,4 GB.
- Cal un compte de Microsoft 365 Education per a jugar.
- El paquet del joc es descarrega d'APKPure, un repositori de tercers. El projecte no està afiliat a Microsoft ni a Mojang.

## L'alternativa lliure: VoxeLibre sobre Luanti

En el grup es va recordar que hi ha alternatives lliures: **VoxeLibre**, de **Wuzzy** (abans MineClone2), un joc de tipus Minecraft per al motor Luanti, amb llicència GPL-3.0 o posterior. Un docent que ha escrit sobre el seu ús a l'aula va assenyalar que permet activitats molt interessants, però que no és compatible amb els mons de Minecraft. Un altre va recordar que el Desafiament Minecraft Education que convoca cada any la GVA obliga a usar la versió oficial.

[mce-linux d'Eduardo Millán](https://github.com/eduardomillan/mce-linux) · [VoxeLibre en ContentDB](https://content.luanti.org/packages/Wuzzy/mineclone2/).

**Límits:** no hem provat mce-linux. Descarregar el joc d'un repositori de tercers té riscos; convé llegir la documentació i consultar la coordinació TIC abans d'instal·lar-lo en equips del centre.
