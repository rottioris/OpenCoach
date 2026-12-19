# OpenCoach · Decisión técnica y revisión de fuentes
17 diciembre 2026 · Plan de implementación para Codex

## Recomendación
La base elegida es openGym. GymCoach y LoadProgress quedan como referencias. Esta investigación revisó documentación pública y licencias declaradas, sin ejecutar los repositorios, leer todos sus archivos ni validar el hardware del usuario. Confirmar cada conclusión con el commit exacto que se descargue. La aplicación tiene que funcionar sin Codex ni OpenCode instalados.

## Contexto de la elección
|Criterio|[GymCoach](https://github.com/gymcoach-app/gymcoach)|[LoadProgress](https://github.com/nitishmalpotra/LoadProgress)|[openGym](https://github.com/RobbertSC/openGym)|
|---|---|---|---|
|Base|Next.js, TypeScript, Prisma y PostgreSQL, despliegue Docker documentado|PWA React con IndexedDB mediante Dexie|PWA y servidor Node con archivos JSON|
|Ventaja|Programas, entrenador, español, registro offline y pruebas de integración|Sin cuenta ni base remota para registrar, historial y herramientas de copia|Funcionamiento offline, sincronización y medios propios|
|Principal incógnita|Inicio en frío sin servidor, autenticación expirada, demostraciones y compatibilidad real del proveedor|Trabajo que falta para rutinas, investigación, sincronización, lenguaje y entrenador|Separación de materiales con derechos propios y peso de adaptación|
|Licencia declarada|MIT|MIT|AGPL v3 para código. El autor limita el uso de las ilustraciones y animaciones de Gym visual. No reutilizarlas de forma automática.|
|Decisión|Referencia de IA|Referencia offline|Base elegida, reemplazar medios restringidos|

### Verificación de openGym
1. Inspeccionar en carpetas externas aisladas. Revisar repositorio canónico, SHA, LICENSE, licencias de activos, SECURITY, gestor, lockfile, scripts de instalación, variables, migraciones, pruebas y últimas incidencias relevantes. No copiar .git, configuraciones de agentes o credenciales. No ejecutar scripts externos sin inspección. Registrar versiones y comandos.
2. Generar un perfil ficticio con sesión de dos movimientos, imagen local y clip de prueba. Instalar la compilación de producción bajo HTTPS, guardar la semana y después detener el servidor, cerrar la aplicación y reabrir sin red. Probar recursos directos y rutas internas. Verificar que un usuario con sesión vencida pueda acceder a su propia copia de forma segura, sin saltarse la autenticación.
3. Registrar dos series, una duración, una corrección y una omisión. Cerrar durante el descanso y reabrir. Repetir importación, provocar conflictos y restaurar copia en perfil nuevo. Ninguna duplicación, pérdida ni mezcla de cuentas. Registrar consola, red y tiempos de arranque, disco y RAM reales.
4. Probar compatibilidad de la API con un doble local y luego con una consulta sintética autorizada. Retirar proveedor y repetir sesión. Evaluar tareas restantes con estimaciones por componente y esfuerzo de mantener cambios aguas arriba.
5. Registrar brechas de openGym y corregirlas en módulos comprobables. No cambiar la base sin consultar al usuario.

## Componentes y datos
- [Open Rehab Exercises](https://github.com/cutemo0953/open-rehab-exercises) declara 76 ejercicios y siete idiomas, incluye español, descripciones y señales de voz. El contenido se declara CC BY 4.0 y los esquemas y código MIT. Antes de importar, comprobar autoría, campos, restricciones, traducción y atribución por versión. Está orientado a posoperatorio. No asignar al usuario por similitud de síntomas.
- [Open Exercise Illustrations](https://github.com/hitmanrepo/open-exercise-illustrations) declara CC0 y dos posiciones. El autor advierte sobre imágenes sintéticas y errores. Publicar solo demostraciones revisadas. Un ejercicio puede tener fotos, video propio o dos posiciones. Nunca presentar ángulos interpolados como instrucción clínica.
- [MediaPipe Pose Landmarker](https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker?tab=Web) admite puntos y dibujo en web. Modo experimental con control de visibilidad, encuadre y lado. Validar primero la geometría con vectores conocidos. Una validación matemática no equivale a exactitud en humanos. Referencia de alcance específico: [estudio de flexión de codo](https://pubmed.ncbi.nlm.nih.gov/40644081/). No extrapolar su precisión a cadera, rodilla o columna.
- [CERT](https://pubmed.ncbi.nlm.nih.gov/27707738/) sirve como referencia para describir programas reproducibles. Cada tarjeta debería identificar materiales, ejecución, dosis con unidades, descanso, ajustes, revisión, origen y registro de lo realizado. No usar la plantilla como algoritmo de prescripción.
- [wger](https://github.com/wger-project/wger) y [Liftosaur](https://github.com/astashov/liftosaur) son referencias de API y programación. Evitar incorporar módulos AGPL sin considerar el modelo de distribución. Documento de atribuciones por archivo. La decisión final de licencia corresponde al titular del proyecto.

## Riesgos que deben cambiar el diseño
|Fallo|Prevención y prueba|
|---|---|
|La web abre pero el video nunca se guardó|[Vite PWA](https://vite-pwa-org.netlify.app/guide/faq) indica un límite predeterminado de 2 MiB para precaché. Preparar medios completos bajo demanda y verificar bytes y hash. Para audio/video probar desplazamiento a mitad de archivo y solicitudes parciales según [Workbox](https://developer.chrome.com/docs/workbox/serving-cached-audio-and-video).|
|El sistema borra recursos o no sincroniza en segundo plano|[WebKit](https://webkit.org/blog/14403/updates-to-storage-policy/) explica persistencia y expulsión. [Background Sync](https://developer.mozilla.org/en-US/docs/Web/API/Background_Synchronization_API) tiene compatibilidad limitada. Comprobar almacenamiento al entrar, copia restaurable, cola al abrir y acción manual. No prometer sincronización mientras la app esté cerrada.|
|La actualización corta una sesión|[Aviso de actualización](https://vite-pwa-org.netlify.app/guide/prompt-for-update) al cerrar sesión deportiva y migración con reversión. Probar dos versiones consecutivas.|
|La extracción se come la memoria|[pypdf](https://pypdf.readthedocs.io/en/stable/user/extract-text.html) advierte sobre streams descomprimidos. Usar procesos acotados, un lote corto y registro de errores. Comparar Tesseract con [Docling](https://github.com/docling-project/docling) solo para tablas o columnas complejas que fallen. Revisar pesos, memoria y licencias antes de descargar modelos.|
|Una cita rara no se encuentra o está retractada|Usar [FTS5](https://www.sqlite.org/fts5.html) y glosario bilingüe. Comprobar DOI/PMID y [Retraction Watch mediante Crossref](https://www.crossref.org/documentation/retrieve-metadata/retraction-watch/). Si el estado se desconoce, declararlo. Verificar licencia de cada [artículo de PMC](https://www.ncbi.nlm.nih.gov/pmc/tools/openftlist/). No subir los libros privados al repositorio.|
|Una fuente intenta controlar la aplicación|Aplicar separación de datos y acciones de [OWASP sobre inyección indirecta](https://genai.owasp.org/llmrisk/llm01-prompt-injection/). El modelo lector no dispone de shell, credenciales o escritura en la historia del usuario. Validar referencias en el servidor antes de mostrar citas.|
|Una ruta “gratis” se redirige a un destino distinto|Confirmar si el proveedor es realmente [este router](https://github.com/tashfeenahmed/freellmapi). Configurar solo rutas aprobadas, credenciales sin facturación, sin fallback ajeno y registrar destino efectivo si está disponible. Si no se puede garantizar, usar modo local sin IA externa. No identificar Nemotron Parse con cualquier modelo de chat que se llame Nemotron.|

## Qué skills merece la pena evaluar
|Origen|Aplicación|Decisión|
|---|---|---|
|[Google DeepMind, pubmed_database](https://github.com/google-deepmind/science-skills/blob/main/skills/pubmed_database/SKILL.md)|Búsqueda PubMed y prácticas de consulta|Revisar SKILL_LICENSES y términos de NCBI. El producto consulta las API directamente.|
|[K-Dense Scientific Skills](https://github.com/K-Dense-AI/claude-scientific-skills)|Revisión, extracción y crítica de evidencia|Comparar el procedimiento. Descartar pasos que exijan servicios no aprobados o fuentes sin trazabilidad.|
|[Microsoft Playwright CLI](https://github.com/microsoft/playwright-cli)|Explorar interfaces, grabar regresiones y probar rutas|Primera candidata de desarrollo. Mantener pruebas permanentes en Playwright Test. [Emular](https://playwright.dev/docs/emulation) no prueba un iPhone real.|
|[Vercel Agent Skills](https://github.com/vercel-labs/agent-skills)|react-best-practices y web-design-guidelines|Aplicar solo al stack elegido, tras revisar el contenido y cualquier descarga remota.|
|[axe-core](https://github.com/dequelabs/axe-core)|Comprobar accesibilidad|Biblioteca de pruebas. Combinar con teclado, zoom y lector de pantalla. No hace falta otro agente remoto.|
|[Fitness Trainer](https://github.com/itsmarianmc/fitness-trainer)|Ideas de interacción|No usar sus respuestas como referencia médica ni como barrera de seguridad.|

El kit trae procedimientos originales para estas decisiones. Ninguna skill externa ha sido instalada. Registrar procedencia, commit y permisos de cada incorporación. La [guía de tareas largas de Codex](https://developers.openai.com/blog/run-long-horizon-tasks-with-codex) sugiere especificación, hitos y verificación. Mantener [AGENTS.md](https://developers.openai.com/codex/guides/agents-md/) breve y usar [skills locales](https://developers.openai.com/codex/skills/) para el detalle. Los subagentes son una ayuda de construcción. En producción deben quedar funciones y contratos ejecutables sin ninguna CLI.

## Qué significa terminar
Codex implementa y prueba todo el alcance de ACEPTACION.json. Debe poder instalarse un paquete limpio, abrirse sin suscripción de desarrollo y realizar una sesión completa desde el móvil después de apagar el PC. El entrenamiento ya aprobado, el historial y la exportación siguen utilizables sin IA. Las consultas a modelos remotos y las actualizaciones de literatura requieren conectividad y proveedor cuando corresponda. Ningún criterio se da por cumplido por disponer solo de un simulador. El verificador incluido valida campos y existencia de archivos de evidencia, no su veracidad. Para mantenimiento se conserva OpenCode, opcional y fuera del flujo de usuario.
