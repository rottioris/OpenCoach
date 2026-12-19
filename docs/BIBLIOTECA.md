# Biblioteca privada · Windows x64

La biblioteca de Windows tiene dos formas de uso. **Biblioteca.cmd** permite probar carpetas elegidas manualmente. **Mi Coach privado** usa un índice independiente y una carpeta previamente autorizada para la cuenta de Windows. La aplicación web, el Coach de los perfiles, los proveedores, el APK y la memoria de desarrollo carecen de un conector a esos índices.

## Consultar desde Mi Coach privado

1. Abre Inicio y busca **Mi Coach privado** en la cuenta donde se configuró. También puedes abrir `%LOCALAPPDATA%\OpenCoach\Personal\MiCoach.cmd`. Si falta la instalación personal, el lector general sigue funcionando.
2. Escribe una pregunta breve con términos específicos, por ejemplo «¿Qué dice sobre movilidad de hombro?». Pulsa **Consultar** o Intro. Puedes consultar lo ya procesado durante un lote. Si no encuentra coincidencias, prueba palabras sueltas, sinónimos o su equivalente en inglés.
3. Comprueba los términos entre corchetes. SQLite FTS5 busca hasta cinco resultados, con un glosario limitado. Al faltar coincidencias puede quitar términos de la izquierda. Primero se priorizan los fragmentos con más palabras distintas de la pregunta o sus equivalentes del glosario. Si empatan, Qwen local elige un número entre un máximo de tres candidatos. La aplicación presenta el pasaje correspondiente. El modelo puede elegir mal y la coincidencia puede ser parcial. Si falla el modelo se muestra el primer resultado de texto. No se genera una recomendación clínica.
4. Selecciona la fila numerada y pulsa **Comprobar fuente**. Se verifica el SHA-256 antes de abrir la página rasterizada de un PDF, el texto de un bloque de Word o Publisher, una diapositiva o una transcripción automática por minuto. Comprueba los números, tablas y audio contra el original. Pulsa **Limpiar consulta** para cerrar las vistas y vaciar esa pregunta.
5. **Pausar lote** permite acabar el fragmento actual. Espera a que el estado diga pausa. **Reanudar o actualizar** recorre de nuevo el inventario y conserva las unidades guardadas. Cerrar la ventana mantiene el lote. Al apagar o reiniciar el PC, abre el asistente y reanuda manualmente. No hay servicio de inicio automático. **Reintentar fallos** vuelve a probar documentos marcados con error cuando el lote está detenido.

### Privacidad del modo personal

La carpeta `Personal` bajo LocalAppData contiene la aplicación local en `App`, la selección de origen en `origen.json` y el texto y OCR en `Indice`. La aplicación comprueba al arrancar que no haya herencia en la raíz ni permisos de otras identidades en las ubicaciones principales. Las identidades admitidas son la cuenta actual, SYSTEM y administradores. No cambia los permisos del origen. La protección depende de Windows. El índice carece de cifrado propio. Otras personas y programas que utilicen la misma sesión podrían leerlo. Bloquea Windows cuando dejes el equipo y evita compartir la cuenta.

El modo personal usa el ejecutable de inferencia de llama.cpp sin servidor y en modo offline. El programa le pasa la pregunta y hasta tres extractos mediante un temporal en la carpeta protegida. Se retira al terminar normalmente. La salida solo admite un identificador. No se conectan herramientas ni se entrena un modelo. El índice permanece fuera del repositorio. No añadas estas carpetas a Git, nubes, programas de desarrollo ni archivos de intercambio.

### Reproducción técnica

La instalación para una cuenta se mantiene fuera de los ZIP. Para reconstruirla utiliza la versión revisada de los scripts y un directorio Personal nuevo, con permisos explícitos restringidos antes de escribir la configuración. Conserva el índice existente al actualizar. Los scripts se ejecutan con Python 3.12 x64, `-I -B` y Tk. Mantén la selección en el JSON local con los campos `version` igual a 1 y `source` como ruta absoluta local. Evita rutas de red y enlaces.

Prepara el lector como se indica abajo. Para el modelo usa `py -3.12 -I -B tools/local_model.py --preparar` y para voz `py -3.12 -I -B tools/library_audio_setup.py`. Estas preparaciones descargan dependencias públicas. Copia en `App/tools` los módulos library, library_worker, library_ui, library_audio, library_personal, library_personal_ui y local_model. En `App/.local` conserva la estructura de library y model con los motores comprobados. En model basta el GGUF, el ZIP de verificación, las DLL y llama-completion.exe. Instala los ejecutables locales verificados ffmpeg y ffprobe en library/audio. Comprueba los hashes de tools/library_audio.py antes de copiarlos. No se requieren credenciales.

En una instalación nueva, el operador ejecuta `piloto` solo para una carpeta autorizada. Elige los cinco PDF más pequeños de las subcarpetas para probar el recorrido. Con el lote autorizado, `iniciar` lanza el proceso en segundo plano. Para inspeccionar contadores sin exponer títulos se usa el siguiente comando en PowerShell.

```powershell
py -3.12 -I -B "$env:LOCALAPPDATA\OpenCoach\Personal\App\tools\library_personal.py" estado
```

El contador de completos descuenta duplicados por hash. Una unidad es página, bloque, diapositiva o minuto procesado. Puede estar vacía. El número de archivo indica la posición del recorrido. El estado activo corresponde al bloqueo exclusivo del escritor. La aplicación de consulta abre SQLite solo para lectura.

El texto de Office excluye macros y vínculos externos. Word toma el cuerpo principal, PowerPoint el texto de las diapositivas en orden y Publisher el bloque TEXT de Quill cuando existe. Se omiten imágenes, diagramas, notas y otros elementos sin capa de texto. El audio MP4 se decodifica por descriptor con FFmpeg y se transcribe por segmentos de hasta un minuto con Whisper local. No se interpretan fotogramas ni se conserva una copia del vídeo. Límite de 12 horas por MP4, 1.536 MiB por proceso de audio y 100 segundos por segmento. Las transcripciones pueden contener errores incluso en silencios.

## Preparación del lector general

Abre PowerShell en la raíz de una instalación local del código fuente. Requiere CPython 3.12 x64 con Tk, pip y el iniciador py. El primer comando descarga aproximadamente 41 MB de dependencias públicas fijadas y comprueba sus hashes. El segundo abre el lector sin iniciar un servidor. Tras preparar el lector basta el segundo comando, incluso sin Internet.

```powershell
py -3.12 -I -B tools/library_setup.py
py -3.12 -B tools/library.py
```

Si aparece un error al instalar, revisa la versión de Python y el espacio disponible. Nunca omitas la comprobación de hash. Usa una copia limpia para actualizar las dependencias. El instalador coloca los paquetes y los dos modelos en `.local/library` del proyecto. Esta ruta queda fuera de Git.

## Recorrido

1. Mantén la biblioteca en una carpeta física privada fuera del proyecto y del índice. Usa solo archivos ya disponibles localmente. No selecciones carpetas sincronizadas ni la raíz de una unidad. La app respeta las subcarpetas, incluso si dos niveles se llaman igual. Se omiten enlaces y puntos de reanálisis.
2. Pulsa **Piloto de 5 PDF** y elige cinco archivos de la misma carpeta. Observa método por página, tiempo, errores, recuentos y tamaño del índice. Reserva espacio según los resultados, especialmente si hay escaneos. Una muestra corta no permite estimar de forma fiable un pack grande.
3. Para procesar más documentos, pulsa **Indexar o reanudar carpeta**. Aprueba el inventario de la carpeta completa. El lector recorre todos los formatos para el inventario y calcula hashes SHA-256 en bloques de 1 MiB. Extrae texto de PDF, DOCX, PPTX y PUB compatibles. El lector general contabiliza comprimidos y audiovisuales sin abrir su contenido. No se mueve ni altera el original.
4. Pulsa **Pausar** y espera el cierre del lote. Al volver, selecciona la misma carpeta. Cada página se guarda en una transacción propia. El lector detecta cambios por tamaño y fecha de modificación antes de volver a calcular el hash. Los duplicados idénticos comparten páginas. Si se ha alterado un archivo conservando tamaño y fecha, retira la versión y vuelve a indexar. La vista de página verifica siempre el SHA-256.
5. Busca, por ejemplo, «tobillo» o «ankle». Se muestran hasta cinco coincidencias por relevancia. La búsqueda ignora diacríticos y tiene un glosario bilingüe limitado. La cita incluye origen, hash, página PDF desde 1, etiqueta si existe, versión, método y fragmento. **Comprobar fuente** verifica la referencia y presenta una imagen local de esa página sin lanzar un visor externo ni ejecutar instrucciones. Una página ausente o modificada provoca un aviso. Los fragmentos pueden quedar desactualizados hasta la siguiente revisión.
6. **Retirar del índice** elimina esa versión, sus referencias duplicadas y su OCR, previa confirmación. Una futura indexación explícita del mismo archivo podrá añadirlo de nuevo. Una exploración completa de la carpeta retira referencias ausentes solo si termina sin omisiones del sistema de archivos. El piloto y la pausa conservan el resto. Para un fallo de extracción, comprueba que el documento se abre, que no exige contraseña y que hay espacio. Después selecciona **Reintentar fallos**.

## Límites y privacidad

Los originales permanecen en su ubicación. SQLite contiene rutas, texto, índices de búsqueda y resultados OCR en `%LOCALAPPDATA%\OpenCoach\Indice\biblioteca.sqlite`. El OCR se conserva en la tabla de páginas, sin caché de imágenes ni segunda copia del texto extraído fuera de SQLite. Los recursos del lector, el índice, los libros, los perfiles y la memoria técnica tienen ubicaciones independientes. El índice es local y legible por la cuenta de Windows, sin cifrado propio. Protege la cuenta y el disco. No subas la carpeta ni la añadas al proyecto. La retirada lógica usa borrado seguro de SQLite y FTS5, sin garantías sobre copias del sistema o recuperación forense. Desinstalar el lector deja el índice y los libros en su sitio.

El lector de PDF agrupa hasta 24 páginas por proceso y termina el grupo tras tres páginas sin texto nativo suficiente. Windows limita la memoria de proceso a 640 MiB, el supervisor espera hasta 45 segundos por lote. Se admiten PDF de hasta 6.000 páginas, con tope de 90.000 caracteres de capa por página. La extracción usa PDFium sin anotaciones en el renderizado, con OCR español e inglés si escasea el texto útil. Es una heurística. Una página con texto nativo y una tabla incrustada como imagen puede perder la tabla. Algunas columnas pueden mezclarse. Un fallo de lote marca el documento como pendiente de reintento y lo excluye de las búsquedas. El aislamiento de proceso limita fallos y recursos, sin constituir un entorno de seguridad para archivos hostiles. El lector no vincula fuentes privadas a un proveedor. Revisa cifras, contexto y tablas en la página antes de citarlos. La confianza media de Tesseract es una estimación del motor.

## Verificación del 19 de diciembre de 2026

```powershell
py -3.12 -B -m unittest discover -s tests -p test_library.py -v
py -3.12 -B -X utf8 tools/library_benchmark.py
```

El arnés de prueba crea un PDF digital, un escaneo, un PDF mixto de dos páginas, una copia exacta y un archivo dañado. Se usa una carpeta temporal ajena a los datos personales. Si faltan dependencias, la prueba integral se indica como omitida y debe repetirse tras la instalación. El primer intento falló por ausencia del módulo. Después se corrigió el descarte de palabras con puntuación, que provocaba OCR innecesario, y una ruta ascendente fuera de la selección. Cuatro pruebas pasaron con Python 3.12 y con el lanzador predeterminado Python 3.15 que delega la lectura a 3.12.

- Cinco páginas únicas. Dos usaron OCR y ambas conservaron la cifra 42. Confianza media 94/100. Una copia y un PDF dañado detectados. La instrucción incrustada quedó como texto indexable, sin ejecutar la acción. La prueba no mide la exactitud en columnas complejas ni equivale a una auditoría del tráfico.
- Pausa tras una página y reinicio con cuatro páginas nuevas. Cero páginas reprocesadas sin cambios. Se comprobaron selección parcial, retirada, modificación, apertura rasterizada, referencia caducada y eliminación de resultados de búsqueda y OCR. Consulta con Tk en ventana oculta sobre un índice temporal. Falta una prueba de usabilidad con personas y libros elegidos por el titular.
- SQLite FTS5 obtuvo 5 aciertos entre los cinco primeros para 5 consultas con página conocida. Una ejecución tardó 3,66 s en indexar y 0,193 ms de mediana por consulta. Base de 53.248 bytes y pico de trabajo de 22,67 MiB en el proceso principal. Los hijos se limitan aparte. Estos valores dependen del equipo y de la muestra. La primera medición de RAM se corrigió al representar el identificador de proceso con tamaño de puntero.
- [OpenViking en la revisión estudiada](https://github.com/volcengine/OpenViking/tree/e93e6393223529eee9d35f4d2665590bd8e1e6b6) requiere un servidor, embeddings y un modelo visual en su configuración documentada. Se mantuvo FTS5 por su compatibilidad local y por el resultado obtenido. La prueba comparativa de rendimiento de OpenViking queda pendiente. Las cifras de esta sección son exclusivamente sintéticas. La operación personal autorizada se controla fuera de la documentación pública.

## Consulta de escritorio · pruebas con datos ficticios

Ejecuta `py -3.12 -B -m unittest tests.test_personal tests.test_library tests.test_package` con motores instalados. Las pruebas de voz usan un sintetizador de Windows y FFmpeg. Primero faltaba el módulo, después fallaron la lectura de Office sin PDFium, la secuencia de diapositivas y la instalación de la utilidad de inferencia. La prueba inicial con tono solo validaba el contenedor. Una frase sintética detectó la falta de salida de Whisper por el canal estándar. Tras solicitar texto explícitamente, la prueba comprueba que se guarda una transcripción. La ventana probada con un DOCX artificial recuperó su fuente mientras un lector separado tenía acceso al índice. Se comprobó el bloqueo de un segundo escritor, la reapertura en modo de lectura, la desaparición de fuentes, el XML inválido, la protección de la plantilla de instrucciones, el rechazo de estructuras dañadas en Quill y la limpieza de la pregunta.

La ventana mostró el extracto y abrió su bloque con un ejemplo de una sola fuente. Se volvió a comprobar con dos documentos artificiales empatados y el ejecutable de Qwen activo. Con dos frases de prueba el modelo por sí solo eligió la primera para ambas preguntas y solo acertó una. El control posterior de coincidencias recuperó dos de dos y una consulta adicional en inglés. Es una regresión pequeña. No usar el orden propuesto como comprobación de pertinencia. Se mantienen los resultados de búsqueda para la revisión personal. Quedan pendientes la medición de precisión de transcripción y la revisión visual por el titular.

El modelo de voz base multilingüe de [Whisper](https://github.com/openai/whisper/blob/main/LICENSE) y [whisper.cpp b5907](https://github.com/ggml-org/whisper.cpp/releases/tag/b5907) se preparan localmente con hashes en `tools/library_audio_setup.py`. Los binarios de FFmpeg y los pesos quedan fuera del paquete. La lectura de Publisher usa [olefile 0.47](https://pypi.org/project/olefile/0.47/) bajo BSD y consulta la estructura descrita en el [lector de Quill de libmspub](https://github.com/LibreOffice/libmspub/blob/master/src/lib/MSPUBParser.cpp). No se redistribuye libmspub.

## Procedencia

Se revisó `tools/inventario.py` y se adaptó su verificación de enlaces, hashes y metadatos para soportar pausa y reanudación. Para la extracción, [pypdf](https://pypdf.readthedocs.io/en/stable/user/extract-text.html) precisa un segundo motor de renderizado para escaneos. [pypdfium2](https://github.com/pypdfium2-team/pypdfium2) 5.15.2 reúne capa de texto y rasterización bajo BSD-3-Clause o Apache-2.0, con avisos adicionales de PDFium. [Pillow](https://github.com/python-pillow/Pillow) 13.0.0 usa MIT-CMU. [tesserocr](https://github.com/sirfz/tesserocr) 2.13.0 usa MIT y carga Tesseract 5.5.4. Los modelos [tessdata_fast en español e inglés](https://github.com/tesseract-ocr/tessdata_fast/tree/87416418657359cb625c412a48b6e1d6d41c29bd) se usan bajo Apache-2.0. El instalador obtiene ruedas y datos originales, sin incluir esos binarios en la distribución fuente. Versiones y sumas en `tools/library-requirements.txt` y `tools/library_setup.py`.
