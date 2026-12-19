# Bandeja científica de escritorio

Desde la raíz, abre la herramienta con `py -3.12 -B tools/science.py`. Utiliza Python con Tk y SQLite. No requiere una cuenta, un modelo ni un editor. Las consultas por Internet son opcionales.

## Revisar novedades

1. Elige un tema. La línea superior muestra la consulta pública en inglés que se enviará a PubMed y Europe PMC. Se admiten seis temas cerrados para evitar que un expediente o una nota privada se conviertan en búsquedas. Ambos destinos reciben además los datos normales de una conexión HTTPS, incluida la dirección IP.
2. Pulsa **Consultar ahora**. Las referencias nuevas aparecen en la bandeja. Cada fuente puede aportar hasta diez registros por búsqueda. Repetir una consulta dentro de 24 horas utiliza los resultados locales de esa fuente. Una caída de una API conserva la bandeja y permite recibir información de la otra.
3. Selecciona una referencia y comprueba título, autores, año, DOI o PMID, fuentes y fecha. **Abrir en PubMed** permite verificar el artículo. La herramienta conserva metadatos, no guarda los resúmenes ni descarga textos completos. Los enlaces de PEDro y Google Scholar abren el navegador solo al pulsarlos.
4. Verifica manualmente el contexto y los límites del artículo. Separa posoperatorio y manejo conservador. Completa población, intervención, comparación, desenlaces, contraindicaciones publicadas, limitaciones y pertinencia. Si faltan datos, indica que la decisión sigue pendiente. Pulsa **Guardar revisión local** antes de cambiar de selección.
5. Para actualizar un único tema cada siete días, marca su casilla. La consulta vence al cabo de una semana y se realiza al abrir la herramienta. Para detenerla, selecciona el tema indicado como activo y desmarca la casilla. No se instala ningún servicio permanente.

La bandeja se guarda en `%LOCALAPPDATA%\OpenCoach\Evidencia\publica.sqlite`. Contiene metadatos y las anotaciones que introduzcas. Guarda solo observaciones bibliográficas públicas. SQLite no cifra el archivo. Las fichas no cambian ejercicios, restricciones, planes ni el conocimiento del Coach de forma automática. La herramienta tampoco lee el índice privado ni los perfiles.

## Límites y evidencia

La consulta usa [NCBI E-utilities](https://www.ncbi.nlm.nih.gov/sites/books/NBK25497/) con ESearch y EFetch y la [API de Europe PMC](https://europepmc.org/RestfulWebService) con registros MED. Se aplican pausas de al menos medio segundo por solicitud en una instancia, 15 segundos de espera de red, un límite de 2 MB por respuesta y espera según Retry-After en HTTP 429. Las referencias se reúnen por PMID o DOI normalizado. Si faltan identificadores, se intenta título normalizado y año. Una colisión de identificadores incompatibles impide importar el lote afectado. Consulta el [aviso de derechos de NCBI](https://www.ncbi.nlm.nih.gov/About/disclaimer.html).

Las alertas proceden de los tipos de publicación y las relaciones bibliográficas disponibles. Una alerta puede identificar el aviso o la publicación afectada. Se conservan alertas anteriores. Sin notificación explícita, el estado se muestra sin confirmar. Comprueba el original y sus correcciones antes de utilizarlo. Las búsquedas acotadas por relevancia o fecha no son una vigilancia exhaustiva de todos los artículos guardados.

En Windows, el 19 de diciembre de 2026 se consultó el tema general «Fuerza y movilidad en adultos» en una base volátil. De 20 resultados se recuperaron 18 referencias distintas y dos estaban en ambas fuentes. Los índices cambian y esos conteos pueden variar. Se comprobó la construcción del panel Tk en ventana oculta y el iniciador con base en memoria. Queda pendiente observación de uso por profesionales.

## Reproducir

Las seis regresiones sintéticas de `tests/test_science.py` pasaron con Python 3.12 y 3.15. Se reprodujeron primero la ausencia del módulo, el formato de alerta incorrecto y la falta de interfaz. Tras la corrección se comprobó también el cierre de las respuestas 429.

```powershell
py -3 -B -W always::ResourceWarning -m unittest discover -s tests -p test_science.py -v
```

La siguiente comprobación inicia una consulta real con el primer tema público y descarta los datos al cerrar el proceso.

```powershell
py -3.12 -B -X utf8 -c "import sqlite3; from tools.science import initialize, search, inbox, TOPICS; db=initialize(sqlite3.connect(':memory:')); print(search(db,next(iter(TOPICS)))); rows=inbox(db); print(len(rows),sum(len(r['sources'])==2 for r in rows)); print([r[0] for r in db.execute('SELECT source FROM queries')])"
```
