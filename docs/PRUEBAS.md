# Evidencia reproducible · 19 de diciembre de 2026

Windows 11 x64, Node 26.13.0, npm 11.20.0, Python 3.15 y 3.12, Edge instalado. Ejemplos exclusivamente sintéticos. El verificador de entrega solo valida los registros.

## Reproducción

En PowerShell, desde el proyecto con los componentes preparados según README.md y docs/APK.md.

```powershell
py -3 -B -m unittest discover -s tests -v
npm.cmd --prefix frontend test
npm.cmd --prefix frontend run build
py -3 -B tools/launcher.py --sin-abrir
```

Con el servidor local en ejecución, abre otra consola desde la raíz.

```powershell
Push-Location frontend
node tests/journey.mjs
node tests/flows.mjs
node tests/weekly.mjs
node tests/resilience.mjs
node tests/offline.mjs
node tests/coach.mjs
Pop-Location
py -3 -B tools/test_model.py
py -3 -B tools/android.py --offline --release
py -3 -B tools/package.py
py -3 -B tools/test_install.py
py -3 -B tools/entrega.py
```

El vídeo sintético requiere FFmpeg. El modelo requiere prepararlo según soporte.md y tener libre el puerto 47902. La reconstrucción Android sin conexión requiere caché completa. El empaquetador se ejecuta en el repositorio con archivos revisados versionados y el build actual. La prueba de instalación usa la caché npm previamente poblada. Sin Git y sin lector preparado algunas pruebas del kit se omiten. No contarlas como ejecutadas.

## Registro de pruebas

|Área y guía|Prueba y resultado observado|
|---|---|
|Licencias · RECURSOS.md|Preparador sobre raíz vacía, comprobó b6cfe2bbd3f099523ffbf2677438864e9a09a06f, licencia coincidente y 7.761 ficheros seleccionados. Compilación original con avisos. Inspección de artefactos, hash y exclusiones. Un comodín de Git llegó a incluir ocho Markdown públicos temporales de auditoría en el primer commit. Se retiraron del árbol en el siguiente sin reescribir historia. No publicar el historial.|
|Personal · usuarios/independiente.md|journey en Edge 414 × 896, 25 minutos y cinco movimientos, registro y molestia, cierre de página, servidor apagado, contexto sin red, reapertura con pausa exacta y finalización. weekly en 768 px verificó dos mediciones comparables, cambio de 4°, corrección de descanso, aceptación y reversión semanal, y búsqueda de una referencia por tema. Comprobaciones unitarias de límite temporal, revisión semanal con y sin datos, permisos y actualización inmutable.|
|Perfiles · usuarios/profesional.md y paciente.md|flows en contextos Edge separados de 1200 y 390 px. Dos expedientes, confirmación cruzada de huellas, nota excluida, firma, importación, pausa, omisión y molestia sin red, dos importaciones del mismo informe sin duplicado y sin mezcla, restauración cifrada, bloqueo y reapertura. No es una prueba de dos teléfonos.|
|Intercambio · formatos/archivo.md|exchange, roles y guards verifican identidad ajena, integridad tras recalcular cifrado, repetición, conflictos, caducidad, frases erróneas, tipo, límite de tamaño, revisión anterior, aislamiento y receptor. La restauración profesional solo deja un archivo de consulta.|
|Accesibilidad y cámara · usuarios/independiente.md|resilience en Edge 320 px con movimiento reducido y Tab/Enter. Axe sin infracciones detectadas en inicio, edición y entrenamiento en las reglas seleccionadas. Cámara simulada, sin peticiones externas, parada de pistas y 90° por marcación. Error de cuota simulado no incrementa series. Reintento, recarga y corrección correctos. session prueba 0°, 45°, 90°, 180°, oclusión declarada y vector nulo. No se ha medido precisión en personas.|
|Caché · soporte.md|offline detecta recurso truncado, repara con red, decodifica vídeo sintético de 2.622.191 bytes sin red y salta al segundo 2,5. HTTP 206 con 31 bytes para rango 12–42. La prueba inicial reveló que verificar solo longitud no detectaba corrupción. Se corrigió usando hashes. Al añadir iconos el servidor de pruebas falló por MIME ausente. Se incorporó PNG y se repitió el recorrido.|
|Coach · soporte.md|coach simulado y test_model con motor local real. Consulta de catálogo, inferencia, JSON, recarga del cliente, modelo conservado, tarjetas revisables, guardado y desconexión antes de iniciar. Dos procesos de prueba del motor por separado. Pruebas unitarias de 401, 429, 503, falta de JSON, citas y ejercicios inválidos. No hay prueba con credencial remota.|
|Biblioteca y ciencia|Ver BIBLIOTECA.md y CIENCIA.md. Cinco archivos artificiales, extracción, duplicación, indexación incremental y borrado lógico. Consulta pública real en dos bases. Las pruebas reproducibles utilizan únicamente documentos ficticios.|
|Android · APK.md|Dos variantes de Gradle con los ocho archivos de la web final comprobados byte a byte. Tres controles en cada variante, firma v2 en depuración y distribución sin firma. Sin instalación o actualización física.|
|Instalación · README.md|tools/test_install.py extrae Windows y código en carpetas nuevas, comprueba páginas y fuentes, instala 25 paquetes con npm ci offline, reproduce exactamente el build y recupera la sesión sin red. El paquete Windows precompilado requiere Python, sin herramientas de IA.|
|Biblioteca de escritorio · BIBLIOTECA.md|tests/test_personal.py prueba Office, voz sintética, Quill, exclusión de escritor, pausa y consulta. tests/test_package.py rechaza parámetros y estados personales. La web local devolvió 404 al pedir la base, origen, estado, carpeta personal y script.|

## Verificación posterior de escritorio

`py -3 -B -m unittest discover -s tests` pasó 46 pruebas. `npm.cmd --prefix frontend test` pasó 20. Las primeras pruebas fallaron al importar el modo personal, conservar el orden de diapositivas, activar el canal de transcripción y resolver coincidencias ambiguas. El control de empaquetado aceptaba por error parámetros JSON con nombres reservados. La prueba de regresión ahora los rechaza. La validación de instalación detectó que el preparador solo extraía el servidor de inferencia. También debe extraer la utilidad de línea de comandos para consultas sin servidor.

Se ejecutó `tools.package.build()` con destino temporal. Los 197 archivos de fuentes y los ZIP resultantes pasaron las comprobaciones de exclusión de documentos, configuración personal y motores descargados. Una consulta puntual de los procesos de extracción no encontró conexiones TCP ni sockets UDP. Esta comprobación no constituye una captura continua. Los paquetes de la candidata se conservaron sin cambios.

## Límites

Faltan teléfonos físicos, firma del titular, prueba humana, lectores de pantalla, migración entre versiones reales y revisión clínica y regulatoria. La prueba de cámara es manual asistida y no detecta automáticamente mala orientación. La consulta del corpus se limita al asistente personal de Windows. El Coach web y el móvil reciben únicamente fuentes públicas. Los tiempos por repetición son estimaciones. La evidencia no valida las dosis de los ejemplos. No se instalaron los analizadores auxiliares de ub-mode y no se reclaman métricas de complejidad ni mutación. Sin publicación ni credenciales reales.
