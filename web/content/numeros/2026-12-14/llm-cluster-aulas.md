---
title: 'Un clúster de IA local con los ordenadores del centro: school-llm-cluster'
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
entradilla: 'Ruben Cancho comparte school-llm-cluster, un proyecto libre que agrupa los PC de aulas y departamentos en un único servicio de IA dentro de la red del centro.'
---
[school-llm-cluster](https://github.com/Canx/school-llm-cluster), de **Ruben Cancho**, propone aprovechar los ordenadores del centro en las horas en que no se usan para ofrecer un servicio de inteligencia artificial propio. Según su documentación, combina Ollama en cada equipo con un proxy LiteLLM en un servidor central, de modo que todo el centro accede a los modelos con una sola dirección interna compatible con la API de OpenAI. El proyecto tiene licencia MIT y una [guía en castellano](https://canx.github.io/school-llm-cluster/) sobre hardware, red, usos en el aula y protección de datos.

El repositorio explica que los equipos dan prioridad al trabajo del profesorado: Ollama se ejecuta con la prioridad más baja, atiende una petición a la vez y reserva memoria para el sistema y el navegador. También admite perfiles distintos según la RAM o la GPU de cada equipo.

## Lo que se comentó en el grupo

Su autor explicó que ya lo usa en su centro con equipos ORO2 y ORO3 de Conselleria (64 GB de RAM y gráfica Radeon 780M), donde mueve el modelo Qwen4:35b, y que se puede adaptar a equipos más modestos con modelos más ligeros. La conversación tocó dos cuestiones prácticas:

- **Red.** Funciona mejor en el aula normalizada. Con VLAN distintas por aula hacen falta ajustes, o bien un servidor por aula.
- **GPU o CPU.** Una persona no conseguía asignar más de 16 GB a la gráfica integrada. El autor respondió que, por defecto, solo se puede usar la mitad de la memoria en la GPU y que se puede cambiar en `/etc/modprobe.d/amdgpu-ttm.conf`; con 32 GB carga una versión cuantizada del modelo (unos 20 GB) y le sale una velocidad de unos 12 tokens por segundo. Otra persona opinó que, en estos equipos, el rendimiento por GPU y por CPU es parecido, con la ventaja de que la CPU accede a toda la RAM. Después del intercambio, actualizó el script de aprovisionamiento para que detecte la GPU.

Las cifras de rendimiento son experiencias de los participantes. No hemos instalado el clúster. Antes de usarlo con el alumnado conviene revisar con el centro la protección de datos y las condiciones de uso de los equipos.
