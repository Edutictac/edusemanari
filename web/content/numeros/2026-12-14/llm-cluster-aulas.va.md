---
title: 'Un clúster d’IA local amb els ordinadors del centre: school-llm-cluster'
date: '2026-12-20'
weight: 2
secciones:
- ia
- lliurex
oficial: false
draft: false
fuentes:
- titulo: school-llm-cluster
  url: https://github.com/Canx/school-llm-cluster
  medio: Ruben Cancho (GitHub) · MIT
- titulo: Guía de school-llm-cluster para centros
  url: https://canx.github.io/school-llm-cluster/
  medio: Ruben Cancho
conversacion:
- https://t.me/comunitat_lliurex/50649
- https://t.me/comunitat_lliurex/50654
- https://t.me/comunitat_lliurex/50655
- https://t.me/comunitat_lliurex/50662
- https://t.me/comunitat_lliurex/50666
- https://t.me/comunitat_lliurex/50671
entradilla: 'Ruben Cancho compartix school-llm-cluster, un projecte lliure que agrupa els PC d’aules i departaments en un únic servei d’IA dins de la xarxa del centre.'
---
[school-llm-cluster](https://github.com/Canx/school-llm-cluster), de **Ruben Cancho**, proposa aprofitar els ordinadors del centre en les hores en què no s’usen per a oferir un servei d’intel·ligència artificial propi. Segons la seua documentació, combina Ollama en cada equip amb un proxy LiteLLM en un servidor central, de manera que tot el centre accedix als models amb una sola adreça interna compatible amb l’API d’OpenAI. El projecte té llicència MIT i una [guia en castellà](https://canx.github.io/school-llm-cluster/) sobre maquinari, xarxa, usos a l’aula i protecció de dades.

El repositori explica que els equips donen prioritat a la faena del professorat: Ollama s’executa amb la prioritat més baixa, atén una petició cada vegada i reserva memòria per al sistema i el navegador. També admet perfils diferents segons la RAM o la GPU de cada equip.

## El que es va comentar en el grup

El seu autor va explicar que ja l’usa en el seu centre amb equips ORO2 i ORO3 de Conselleria (64 GB de RAM i gràfica Radeon 780M), on mou el model Qwen4:35b, i que es pot adaptar a equips més modestos amb models més lleugers. La conversa va tocar dues qüestions pràctiques:

- **Xarxa.** Funciona millor a l’aula normalitzada. Amb VLAN diferents per aula calen ajustos, o bé un servidor per aula.
- **GPU o CPU.** Una persona no aconseguia assignar més de 16 GB a la gràfica integrada. L’autor va respondre que, per defecte, només es pot usar la mitat de la memòria en la GPU i que es pot canviar en `/etc/modprobe.d/amdgpu-ttm.conf`; amb 32 GB carrega una versió quantitzada del model (uns 20 GB) i li ix una velocitat d’uns 12 tokens per segon. Una altra persona va opinar que, en estos equips, el rendiment per GPU i per CPU és semblant, amb l’avantatge que la CPU accedix a tota la RAM. Després de l’intercanvi, va actualitzar l’script d’aprovisionament perquè detecte la GPU.

Les xifres de rendiment són experiències dels participants. No hem instal·lat el clúster. Abans d’usar-lo amb l’alumnat convé revisar amb el centre la protecció de dades i les condicions d’ús dels equips.
