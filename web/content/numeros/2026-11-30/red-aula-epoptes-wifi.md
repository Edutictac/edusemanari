---
title: 'Epoptes, wifi y equipos que se apagan: la comunidad comparte un vigilante de conexión'
date: '2026-12-06'
weight: 9
secciones:
- aula
oficial: false
entradilla: Detecciones irregulares en Epoptes, portátiles que no reconectan y equipos
  que se apagan tras arrancar LliureX; la comunidad aporta eduwifi-watchdog, de Eduardo
  Millán.
fuentes:
- titulo: eduwifi-watchdog
  url: https://github.com/eduardomillan/eduwifi-watchdog
  medio: GitHub · Eduardo Millán
conversacion:
- https://t.me/edutictac/112715
- https://t.me/edutictac/112716
- https://t.me/edutictac/112717
- https://t.me/edutictac/112720
- https://t.me/edutictac/112703
- https://t.me/edutictac/112706
- https://t.me/edutictac/112707
- https://t.me/edutictac/112711
---
Varios centros han compartido esta semana problemas distintos en el aula de informática. En un caso, Epoptes detecta solo 8 de los 20 equipos, a veces 12 y a veces 6, sin un patrón. El SAI respondió con una captura en la que se veían los 20 y cerró el tique; el docente no encuentra un botón para actualizar la detección y ha vuelto a abrirlo.

En otro caso, los portátiles del alumnado no pueden desconectar y volver a conectar la wifi cuando falla la conexión. El SAI ha ido dos veces y sostiene que es el comportamiento esperado; el docente ha reabierto el tique y ha pedido que lo escalen.

Para ese problema, la comunidad comparte [eduwifi-watchdog, de Eduardo Millán](https://github.com/eduardomillan/eduwifi-watchdog), un vigilante que reconecta automáticamente. Requiere permiso de administración en los equipos. Quien lo usa dice que le funciona; no lo hemos probado.

También se han comunicado apagados repetidos de equipos ORH1 y ORJ2 al arrancar LliureX. Un centro reinstaló LliureX, añadió las etiquetas locales —un archivo que indica si el equipo es GVA, profesor, alumno o laboratorio— y dejó de fallar esa semana. Es una experiencia aislada, sin causa confirmada.

**Límites:** son casos de la comunidad. Si afectan a tu centro, documenta las pruebas y traslada el caso al SAI.
