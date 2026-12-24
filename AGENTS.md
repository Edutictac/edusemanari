# AGENTS.md · EduSetmanari

Semanario bilingüe (castellano y valenciano) a partir de comunidades docentes de Telegram.

## Estructura

- `semanario/`: recogida (`collect.py`), almacenamiento SQLite (`storage.py`) y exportación semanal (`export_week.py`).
- `web/`: web Hugo. Contenido en `web/content/`, plantillas en `web/layouts/`, estilos en `web/assets/css/`.
- `scripts/publish-pages.sh`: publica la web en EduTicTac Pages (rama `pages` del remoto Forgejo `edutictac`) y avisa en los grupos participantes.
- `scripts/draft-week.sh` y `systemd/edusemanari-draft.{service,timer}`: preparan el borrador semanal (exportación privada y vista previa en la tailnet) los domingos a las 08:30. `systemd/edusemanari-preview.service` sirve la vista previa en el puerto 8123.
- `semanario/redaccion.py`, `scripts/redactar.sh` y `prompts/`: redactan el número con Claude y lo hacen revisar por otra sesión. Las sesiones trabajan en `~/.local/state/edusetmanari/AAAA-MM-DD/`, sin terminal ni acceso a los repositorios; el programa valida el resultado y lo copia al repo con `draft: true`. No hace commit, no publica, no avisa a los grupos ni aplica los hallazgos de la revisión. Se ejecuta con el agente `edusetmanari` de `agents-debiandesktop`, sin horario.
- `semanario/announce.py`: envía el aviso de una edición publicada a `announce_groups` (`@edutictac`, `@portaledu`, `@aules`, `@comunitat_lliurex`, `@cv_tic`, `@robotica_infantil_y_primaria_cv` y `@robotica_secundaria_cv`). Los dos grupos de robótica reciben el aviso en castellano (`announce_languages`) y su propio perfil en `avisos.json`; el resto, en valenciano.
- `systemd/edusemanari-collector.service`: unidad de usuario enlazada con `systemctl --user link`.

## Comandos

- Pruebas: `python3 -m unittest discover -s tests -v`.
- Vista previa con buscador: `scripts/preview.sh` (compila, genera el índice de Pagefind y sirve `web/public`).
- Vista previa de contenido: `hugo server -D --source web`.
- Compilación: `hugo --source web --minify`.
- Índice del buscador: `npx --yes pagefind@1.6.0 --site web/public` (tras compilar en `web/public`).
- Aviso sin enviar: `.venv/bin/python -m semanario.announce --config config.json --week AAAA-MM-DD --dry-run`.
- Comprobar si se puede redactar, sin llamar a Claude: `scripts/redactar.sh --dry-run`.
- Borrador sin avisar: `scripts/draft-week.sh --no-notify`.

## Reglas

- Nunca mostrar el token del bot ni pasarlo como argumento. Vive en `pass`.
- `config.json`, `*.sqlite3*` y `exports/` contienen datos privados: no imprimirlos ni versionarlos.
- No publicar nada sin aprobación humana. Todo número nuevo se crea con `draft: true`.
- La automatización del borrador no publica ni envía avisos a los grupos: solo exporta los mensajes, sirve la vista previa y avisa al Telegram personal.
- Cada edición recoge desde el domingo 00:00, donde cerró la anterior, hasta el sábado 23:59, y se publica el domingo. Lo que se habla el domingo entra en la edición siguiente; no se pierde ningún día.
- El aviso de una edición se envía solo después de publicar la web y solo a `announce_groups`; `@cv_tic` también recibe su aviso por autorización del usuario. No repetir avisos ya enviados sin `--force`.
- Seguir `EDITORIAL.md`: cubrir la mayoría de temas educativos relevantes, aunque no tengan enlace externo; distinguir hechos contrastados de experiencias, dudas y avisos atribuidos. Sin nombres ni alias de participantes al resumir conversaciones. Al presentar obras o programas, citar su autoría pública comprobada (persona, seudónimo o equipo) y enlazar el recurso de forma visible en la pieza. Los avisos citan la obra y su autoría, pero solo enlazan el número; enlazar un recurso en un aviso es una excepción para temas de mucha importancia, con el visto bueno del usuario (la previsualización sigue siendo la del número).
- Toda pieza y todo texto de interfaz existen en los dos idiomas (`*.md` y `*.va.md`, `i18n/es.toml` y `i18n/va.toml`). Valenciano normativo con formas de la AVL (`esta`, `servix`, `vore`).
- El número 0 (`web/content/numeros/2026-10-26/`) es una muestra hecha solo con avisos de portal.edu.gva.es, aprobada el 2026-11-03.
