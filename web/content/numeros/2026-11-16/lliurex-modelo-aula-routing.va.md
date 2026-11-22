---
title: "LliureX: el model d'aula, a debat, i una ferramenta per a encaminar dominis per una altra wifi"
date: 2026-11-22
weight: 5
secciones: ["lliurex"]
oficial: false
entradilla: "La comunitat discutix el canvi de model d'aula en les dotacions noves i comparteix llx-external-routing, d'Eduardo Millán, que envia el trànsit de dominis concrets per una interfície wifi externa."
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
Una conversació d'esta setmana ha posat sobre la taula el canvi de model d'aula en les dotacions noves de LliureX. Un centre explica que ja té l'aula muntada i un servidor amb LDAP en funcionament, i que només volia substituir vint equips obsolets de l'alumnat. Segons el seu relat, el tiquet obert obliga a canviar el sistema i a prescindir del servidor.

El docent enumera el que perdria: inici de sessió sense Internet, accés als treballs quan falla OneDrive, canvi de lloc de qualsevol alumne amb la seua configuració i els seus fitxers. La comunitat va respondre amb comprensió i amb la impressió que LliureX abandona el model d'aula, encara que no hi ha una confirmació oficial en el fil.

## llx-external-routing, d'Eduardo Millán

En la mateixa conversació es va compartir **llx-external-routing**, una ferramenta d'**Eduardo Millán** per a encaminar de manera selectiva el trànsit de dominis concrets per una interfície wifi externa, mentre la resta continua usant la connexió corporativa. Pot ser útil quan la xarxa del centre filtra o bloqueja un servici i es disposa d'una altra connexió.

- Requerix Linux amb NetworkManager, `iproute2`, `dnsutils` i `nmcli`.
- S'instal·la amb `sudo ./install.sh` i es configura per dominis o adreces IP.
- Inclou un servici i un temporitzador de systemd per a refrescar les rutes cada 15 minuts.

[Vore llx-external-routing en GitHub](https://github.com/eduardomillan/llx-external-routing).

**Límits:** el cas del centre és un testimoni, no una política general. La ferramenta és un projecte comunitari i no l'hem provada; convé revisar la seua documentació i requisits abans d'instal·lar-la.
