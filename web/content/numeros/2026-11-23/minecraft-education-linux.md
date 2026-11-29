---
title: "Minecraft Education en Linux: un lanzador en AppImage y una alternativa libre"
date: 2026-11-29
weight: 5
secciones: ["herramientas", "aula"]
oficial: false
entradilla: "La comunidad comparte mce-linux, que ejecuta la versión Android del juego dentro de Waydroid, y recuerda VoxeLibre sobre Luanti como opción libre. El Desafiament de la GVA, sin embargo, ata a la versión oficial."
fuentes:
  - titulo: "mce-linux (fork de Eduardo Millán)"
    url: "https://github.com/eduardomillan/mce-linux"
    medio: "GitHub"
  - titulo: "mce-linux (proyecto original de ray491)"
    url: "https://github.com/ray491/mce-linux"
    medio: "GitHub"
  - titulo: "VoxeLibre (antes MineClone2), de Wuzzy"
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
Minecraft Education no tiene versión para Linux. **Eduardo Millán** ha compartido su fork de **mce-linux**, un proyecto de **ray491** que empaqueta en un AppImage un lanzador para LliureX y otras distribuciones con Wayland.

Según su documentación, el lanzador instala Waydroid (Android en un contenedor), descarga e instala la aplicación Android de Minecraft Education y la abre en una ventana del escritorio. Todo queda en la carpeta de datos de la aplicación.

- Requiere un equipo x86_64, sesión Wayland, unos 6 GB de disco y 4 GB de RAM, y la contraseña de administración la primera vez.
- La primera ejecución descarga unos 2,4 GB.
- Hace falta una cuenta de Microsoft 365 Education para jugar.
- El paquete del juego se descarga de APKPure, un repositorio de terceros. El proyecto no está afiliado a Microsoft ni a Mojang.

## La alternativa libre: VoxeLibre sobre Luanti

En el grupo se recordó que hay alternativas libres: **VoxeLibre**, de **Wuzzy** (antes MineClone2), un juego de tipo Minecraft para el motor Luanti, con licencia GPL-3.0 o posterior. Un docente que ha escrito sobre su uso en el aula señaló que permite actividades muy interesantes, pero que no es compatible con los mundos de Minecraft. Otro recordó que el Desafiament Minecraft Education que convoca cada año la GVA obliga a usar la versión oficial.

[mce-linux de Eduardo Millán](https://github.com/eduardomillan/mce-linux) · [VoxeLibre en ContentDB](https://content.luanti.org/packages/Wuzzy/mineclone2/).

**Límites:** no hemos probado mce-linux. Descargar el juego de un repositorio de terceros tiene riesgos; conviene leer la documentación y consultar con la coordinación TIC antes de instalarlo en equipos del centro.
