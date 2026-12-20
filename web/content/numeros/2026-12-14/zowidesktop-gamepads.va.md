---
title: 'ZowiDesktop i els comandaments de joc a LliureX: SDL, evdev o Qt'
date: '2026-12-20'
weight: 6
secciones:
- lliurex
oficial: false
draft: false
fuentes:
- titulo: ZowiDesktop
  url: https://github.com/eduardomillan/ZowiDesktop
  medio: Eduardo Millán (GitHub)
- titulo: QGamepad (Qt 5)
  url: https://doc.qt.io/archives/qt-5.8/qgamepad.html
  medio: Documentación de Qt
conversacion:
- https://t.me/comunitat_lliurex/50688
- https://t.me/comunitat_lliurex/50690
- https://t.me/comunitat_lliurex/50702
- https://t.me/comunitat_lliurex/50708
- https://t.me/comunitat_lliurex/50715
entradilla: 'El desenvolupament de ZowiDesktop obri un debat tècnic sobre com donar suport als comandaments en una aplicació d’escriptori per a LliureX.'
---
[ZowiDesktop](https://github.com/eduardomillan/ZowiDesktop), l’aplicació d’**Eduardo Millán** per a controlar i programar el robot Zowi que presentem en la [peça sobre els grups de robòtica]({{< relref "/numeros/2026-12-14/robotica-bienvenida.md" >}}), va protagonitzar esta setmana una conversa tècnica en la comunitat LliureX. El seu desenvolupador volia moure el robot amb un comandament de joc i va preguntar si LliureX 23 té suport natiu. En el grup es va confirmar que els comandaments funcionen per USB i per Bluetooth, i una persona va contar que els usa amb GDevelop a LliureX 21 i 23 sense instal·lar res més.

L’aplicació, escrita en C++ i QML, necessita el paquet `libsdl2-dev` per a compilar-se, que s’obté activant els repositoris d’Ubuntu. Una persona va desaconsellar SDL per a una aplicació d’escriptori: segons el seu criteri, està pensada per a videojocs, i evdev amb els embolcalls de Qt o GTK n’hi ha prou. El desenvolupador va respondre que QGamepad era de Qt 5 i no es va portar a Qt 6, mentre que ZowiDesktop usa Qt 6.9 (LliureX 25). A més, amb evdev hauria de resoldre a banda el suport de Windows i el mapatge dels comandaments genèrics, que SDL ja porta en la seua base de dades.

Es va aclarir que els paquets `-dev` només calen per a compilar, no per a instal·lar l’aplicació. A LliureX, obtindre’ls pot obligar a llevar la fixació de versions dels repositoris, amb cert risc de trencar el sistema. És un debat tècnic, no una recomanació tancada.
