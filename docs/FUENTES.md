# Investigación de integración · 17 de diciembre de 2026

Revisión de documentación y repositorios públicos, sin ejecutar los proyectos. Antes de reutilizar código, fijar commit, revisar LICENSE y NOTICE, dependencias, licencias de datos y medios, seguridad, mantenimiento y prueba mínima. Sin permiso claro, remitir al original y escribir una implementación independiente. Un mismo repositorio puede mezclar licencias.

## Selección
|Proyecto|Hallazgo y decisión|
|---|---|
|[GymCoach](https://github.com/gymcoach-app/gymcoach)|Referencia secundaria. MIT declarado, PWA, español, fuerza y cardio, registro offline, PostgreSQL y Next.js. El adaptador compatible se ha probado con un simulador según su autor. Comparar una sesión y adaptador antes de importar módulos. Conservar servicios existentes si pasan las pruebas.|
|[wger](https://github.com/wger-project/wger)|Rutinas, API REST, registro y catálogo. AGPL. Evaluar integración opcional mediante API y permisos por ejercicio. No copiar código ni asumir licencia uniforme de imágenes.|
|[Liftosaur](https://github.com/astashov/liftosaur)|Referencia de programación de fuerza y progresión. AGPL. Estudiar experiencia sin copiar implementación.|
|[OpenTrainer](https://github.com/aothmane-control/OpenTrainer)|Este proyecto concreto controla rodillos de ciclismo Android por Bluetooth. Fuera del núcleo.|
|[Free Exercise DB](https://github.com/yuhonas/free-exercise-db)|Más de 800 ejercicios JSON. Para explorar taxonomía, comprobar procedencia y restricciones de cada activo antes de redistribuir.|
|[Open Exercise Illustrations](https://github.com/hitmanrepo/open-exercise-illustrations)|415 ilustraciones de inicio y fin declaradas CC0. Generadas con IA y sin validación profesional. Ofrecer dos fotogramas revisados como guía visual, nunca fingir un video o interpolar una biomecánica no comprobada. Priorizar demostraciones propias revisadas.|
|[Body Muscles](https://github.com/vulovix/body-muscles)|SVG interactivo, Apache 2.0 declarada. Revisar gráficos, avisos y navegación con teclado. Mantener un selector textual.|
|[Pose Landmarker](https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker?tab=Web)|Puntos y dibujo en navegador. Verificar coste, licencia de pesos y disponibilidad offline.|
|[Kinema Knee ROM](https://github.com/NMS-Rehabilitation-Research-Center/kinema-knee-rom)|Referencia de medición en navegador. El README consultado indica que falta licencia del proyecto. No incorporar código.|
|[OCRmyPDF](https://github.com/ocrmypdf/OCRmyPDF) y [Tesseract](https://github.com/tesseract-ocr/tesseract)|OCR local. Preferir extracción por página para el índice. OCRmyPDF opcional si se quieren copias buscables. Revisar componentes antes de empaquetar binarios.|
|[PubMed MCP](https://github.com/Simon37645/pubmed-mcp)|Herramientas para agentes por stdio, MIT declarada. Opcional para desarrolladores. La app puede usar [NCBI E-utilities](https://www.ncbi.nlm.nih.gov/books/NBK25501/) y [Europe PMC](https://europepmc.org/RestfulWebService) directamente. [Scholar](https://scholar.google.com/intl/en/scholar/help.html) queda como búsqueda asistida.|
|[Scientific Skills](https://github.com/K-Dense-AI/claude-scientific-skills)|Literatura y revisión. Licencia de cada skill por separado y posibles servicios externos. Seleccionar ideas, sin instalar la colección.|
|[Fitness Trainer](https://github.com/itsmarianmc/fitness-trainer)|Referencia de skill, Apache 2.0 declarada. No confundir un prompt con evidencia científica.|
|[FreeLLMAPI](https://github.com/tashfeenahmed/freellmapi)|Posible router que el usuario ya tiene. Confirmar identidad y versión antes de instalar nada. Expone catálogo y chat compatibles. Verificar destino real, capacidades, costes y privacidad de cada ruta.|
|[Codex](https://developers.openai.com/codex/subagents/) y [OpenCode](https://opencode.ai/docs/agents/)|Perfiles de proyecto por CLI. [Codex skills](https://developers.openai.com/codex/skills/) y [OpenCode skills](https://opencode.ai/docs/skills/) admiten .agents/skills. Verificar versión.|
|[Proveedores de OpenCode](https://opencode.ai/docs/providers/)|Copiar el ejemplo solo después de verificar el esquema instalado. La URL y el modelo son marcadores. Las credenciales se inyectan fuera del proyecto.|
|[Apple](https://support.apple.com/guide/iphone/turn-a-website-into-an-app-iph42ab2f3a7/ios), [service workers](https://developer.mozilla.org/en-US/docs/Web/API/Service_Worker_API), [almacenamiento](https://developer.mozilla.org/en-US/docs/Web/API/Storage_API/Storage_quotas_and_eviction_criteria), [GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages)|Configuración móvil, HTTPS, límites y alojamiento estático. Probar origen y ruta definitiva antes de importar datos privados.|
|[Descargas Drive](https://support.google.com/drive/answer/2423534?hl=es), [rclone Drive](https://rclone.org/drive/) y [copy](https://rclone.org/commands/rclone_copy/)|Descargas permitidas por propietario. Usar copias independientes del original.|

## Licencias y lanzamiento
Preservar la licencia de openGym según el commit importado. Mantener inventario con proyecto, URL, hash o commit, archivos copiados, modificaciones, licencia, atribución, ubicación de avisos y responsable de revisión. Tratar aparte imágenes, videos, modelos y datos. No elegir licencia global solo por mayoría. Publicar únicamente tras revisión humana. Los usuarios añaden su propio material privado localmente.
