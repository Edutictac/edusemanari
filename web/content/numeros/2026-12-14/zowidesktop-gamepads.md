---
title: 'ZowiDesktop y los mandos de juego en LliureX: SDL, evdev o Qt'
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
entradilla: 'El desarrollo de ZowiDesktop abre un debate técnico sobre cómo dar soporte a los mandos en una aplicación de escritorio para LliureX.'
---
[ZowiDesktop](https://github.com/eduardomillan/ZowiDesktop), la aplicación de **Eduardo Millán** para controlar y programar el robot Zowi que presentamos en la [pieza sobre los grupos de robótica]({{< relref "/numeros/2026-12-14/robotica-bienvenida.md" >}}), protagonizó esta semana una conversación técnica en la comunidad LliureX. Su desarrollador quería mover el robot con un mando de juego y preguntó si LliureX 23 tiene soporte nativo. En el grupo se confirmó que los mandos funcionan por USB y por Bluetooth, y una persona contó que los usa con GDevelop en LliureX 21 y 23 sin instalar nada más.

La aplicación, escrita en C++ y QML, necesita el paquete `libsdl2-dev` para compilarse, que se obtiene activando los repositorios de Ubuntu. Una persona desaconsejó SDL para una aplicación de escritorio: según su criterio, está pensada para videojuegos, y evdev con los envoltorios de Qt o GTK basta. El desarrollador respondió que QGamepad era de Qt 5 y no se portó a Qt 6, mientras que ZowiDesktop usa Qt 6.9 (LliureX 25). Además, con evdev tendría que resolver aparte el soporte de Windows y el mapeo de los mandos genéricos, que SDL ya trae en su base de datos.

Se aclaró que los paquetes `-dev` solo hacen falta para compilar, no para instalar la aplicación. En LliureX, obtenerlos puede obligar a quitar la fijación de versiones de los repositorios, con cierto riesgo de romper el sistema. Es un debate técnico, no una recomendación cerrada.
