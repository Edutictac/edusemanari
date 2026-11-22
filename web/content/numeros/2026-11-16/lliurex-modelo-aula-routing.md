---
title: "LliureX: el modelo de aula, a debate, y una herramienta para enrutar dominios por otra wifi"
date: 2026-11-22
weight: 5
secciones: ["lliurex"]
oficial: false
entradilla: "La comunidad discute el cambio de modelo de aula en las dotaciones nuevas y comparte llx-external-routing, de Eduardo Millán, que envía el tráfico de dominios concretos por una interfaz wifi externa."
fuentes:
  - titulo: "llx-external-routing"
    url: "https://github.com/eduardomillan/llx-external-routing"
    medio: "Eduardo Millán · GitHub"
conversacion:
  - "https://t.me/edutictac/112604"
  - "https://t.me/edutictac/112640"
  - "https://t.me/edutictac/112642"
  - "https://t.me/edutictac/112643"
  - "https://t.me/edutictac/112644"
---
Una conversación de esta semana ha puesto sobre la mesa el cambio de modelo de aula en las dotaciones nuevas de LliureX. Un centro explica que ya tiene el aula montada y un servidor con LDAP en funcionamiento, y que solo quería sustituir veinte equipos obsoletos del alumnado. Según su relato, el tique abierto obliga a cambiar el sistema y a prescindir del servidor.

El docente enumera lo que perdería: inicio de sesión sin Internet, acceso a los trabajos cuando falla OneDrive, cambio de puesto de cualquier alumno con su configuración y sus archivos. La comunidad respondió con comprensión y con la impresión de que LliureX abandona el modelo de aula, aunque no hay una confirmación oficial en el hilo.

## llx-external-routing, de Eduardo Millán

En la misma conversación se compartió **llx-external-routing**, una herramienta de **Eduardo Millán** para enrutar de forma selectiva el tráfico de dominios concretos por una interfaz wifi externa, mientras el resto sigue usando la conexión corporativa. Puede ser útil cuando la red del centro filtra o bloquea un servicio y se dispone de otra conexión.

- Requiere Linux con NetworkManager, `iproute2`, `dnsutils` y `nmcli`.
- Se instala con `sudo ./install.sh` y se configura por dominios o direcciones IP.
- Incluye un servicio y un temporizador de systemd para refrescar las rutas cada 15 minutos.

[Ver llx-external-routing en GitHub](https://github.com/eduardomillan/llx-external-routing).

**Límites:** el caso del centro es un testimonio, no una política general. La herramienta es un proyecto comunitario y no la hemos probado; conviene revisar su documentación y requisitos antes de instalarla.
