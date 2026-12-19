# Biblioteca privada · Windows x64

El lector de escritorio funciona por separado de la PWA, el chat y la memoria de desarrollo. La app web y el modelo carecen de acceso al índice. El piloto probado usa únicamente cinco archivos artificiales.

## Preparación única

Abre PowerShell en la raíz de una instalación local del código fuente. Requiere CPython 3.12 x64 con Tk, pip y el iniciador py. El primer comando descarga aproximadamente 41 MB de dependencias públicas fijadas y comprueba sus hashes. El segundo abre el lector sin iniciar un servidor. Tras preparar el lector basta el segundo comando, incluso sin Internet.

```powershell
py -3.12 -I -B tools/library_setup.py
py -3.12 -B tools/library.py
```

Si aparece un error al instalar, revisa la versión de Python y el espacio disponible. Nunca omitas la comprobación de hash. Usa una copia limpia para actualizar las dependencias. El instalador coloca los paquetes y los dos modelos en `.local/library` del proyecto. Esta ruta queda fuera de Git.

## Recorrido

1. Mantén la biblioteca en una carpeta física privada fuera del proyecto y del índice. Usa solo archivos ya disponibles localmente. No selecciones carpetas sincronizadas ni la raíz de una unidad. La app respeta las subcarpetas, incluso si dos niveles se llaman igual. Se omiten enlaces y puntos de reanálisis.
2. Pulsa **Piloto de 5 PDF** y elige cinco archivos de la misma carpeta. Observa método por página, tiempo, errores, recuentos y tamaño del índice. Reserva espacio según los resultados, especialmente si hay escaneos. Una muestra corta no permite estimar de forma fiable un pack grande.
3. Para procesar más documentos, pulsa **Indexar o reanudar carpeta**. Aprueba el inventario de la carpeta completa. El lector recorre todos los formatos para el inventario y calcula hashes SHA-256 en bloques de 1 MiB. Solo abre los PDF para extraer texto. Los archivos comprimidos y audiovisuales se contabilizan sin descomprimir o reproducir. No se mueve ni altera el original.
4. Pulsa **Pausar** y espera el cierre del lote. Al volver, selecciona la misma carpeta. Cada página se guarda en una transacción propia. El lector detecta cambios por tamaño y fecha de modificación antes de volver a calcular el hash. Los duplicados idénticos comparten páginas. Si se ha alterado un archivo conservando tamaño y fecha, retira la versión y vuelve a indexar. La vista de página verifica siempre el SHA-256.
5. Busca, por ejemplo, «tobillo» o «ankle». Se muestran hasta cinco coincidencias por relevancia. La búsqueda ignora diacríticos y tiene un glosario bilingüe limitado. La cita incluye origen, hash, página PDF desde 1, etiqueta si existe, versión, método y fragmento. **Ver página original** verifica la referencia y presenta una imagen local de esa página sin lanzar un visor externo ni ejecutar instrucciones. Una página ausente o modificada provoca un aviso. Los fragmentos pueden quedar desactualizados hasta la siguiente revisión.
6. **Retirar del índice** elimina esa versión, sus referencias duplicadas y su OCR, previa confirmación. Una futura indexación explícita del mismo archivo podrá añadirlo de nuevo. Una exploración completa de la carpeta retira referencias ausentes solo si termina sin omisiones del sistema de archivos. El piloto y la pausa conservan el resto. Para un fallo de extracción, comprueba que el documento se abre, que no exige contraseña y que hay espacio. Después selecciona **Reintentar fallos**.

## Límites y privacidad

Los originales permanecen en su ubicación. SQLite contiene rutas, texto, índices de búsqueda y resultados OCR en `%LOCALAPPDATA%\OpenCoach\Indice\biblioteca.sqlite`. El OCR se conserva en la tabla de páginas, sin caché de imágenes ni segunda copia del texto extraído fuera de SQLite. Los recursos del lector, el índice, los libros, los perfiles y la memoria técnica tienen ubicaciones independientes. El índice es local y legible por la cuenta de Windows, sin cifrado propio. Protege la cuenta y el disco. No subas la carpeta ni la añadas al proyecto. La retirada lógica usa borrado seguro de SQLite y FTS5, sin garantías sobre copias del sistema o recuperación forense. Desinstalar el lector deja el índice y los libros en su sitio.

Cada proceso hijo recibe hasta cuatro páginas por vez. Windows limita la memoria de proceso a 640 MiB, el supervisor espera hasta 45 segundos por lote. Se admiten PDF de hasta 6.000 páginas, con tope de 90.000 caracteres de capa por página. La extracción usa PDFium sin anotaciones en el renderizado, con OCR español e inglés si escasea el texto útil. Es una heurística. Una página con texto nativo y una tabla incrustada como imagen puede perder la tabla. Algunas columnas pueden mezclarse. Un fallo de lote marca el documento como pendiente de reintento y lo excluye de las búsquedas. El aislamiento de proceso limita fallos y recursos, sin constituir un entorno de seguridad para archivos hostiles. El lector no vincula fuentes privadas a un proveedor. Revisa cifras, contexto y tablas en la página antes de citarlos. La confianza media de Tesseract es una estimación del motor.

## Verificación del 19 de diciembre de 2026

```powershell
py -3.12 -B -m unittest discover -s tests -p test_library.py -v
py -3.12 -B -X utf8 tools/library_benchmark.py
```

El arnés de prueba crea un PDF digital, un escaneo, un PDF mixto de dos páginas, una copia exacta y un archivo dañado. Se usa una carpeta temporal ajena a los datos personales. Si faltan dependencias, la prueba integral se indica como omitida y debe repetirse tras la instalación. El primer intento falló por ausencia del módulo. Después se corrigió el descarte de palabras con puntuación, que provocaba OCR innecesario, y una ruta ascendente fuera de la selección. Cuatro pruebas pasaron con Python 3.12 y con el lanzador predeterminado Python 3.15 que delega la lectura a 3.12.

- Cinco páginas únicas. Dos usaron OCR y ambas conservaron la cifra 42. Confianza media 94/100. Una copia y un PDF dañado detectados. La instrucción incrustada quedó como texto indexable, sin ejecutar la acción. La prueba no mide la exactitud en columnas complejas ni equivale a una auditoría del tráfico.
- Pausa tras una página y reinicio con cuatro páginas nuevas. Cero páginas reprocesadas sin cambios. Se comprobaron selección parcial, retirada, modificación, apertura rasterizada, referencia caducada y eliminación de resultados de búsqueda y OCR. Consulta con Tk en ventana oculta sobre un índice temporal. Falta una prueba de usabilidad con personas y libros elegidos por el titular.
- SQLite FTS5 obtuvo 5 aciertos entre los cinco primeros para 5 consultas con página conocida. Una ejecución tardó 3,66 s en indexar y 0,193 ms de mediana por consulta. Base de 53.248 bytes y pico de trabajo de 22,67 MiB en el proceso principal. Los hijos se limitan aparte. Estos valores dependen del equipo y de la muestra. La primera medición de RAM se corrigió al representar el identificador de proceso con tamaño de puntero.
- [OpenViking en la revisión estudiada](https://github.com/volcengine/OpenViking/tree/e93e6393223529eee9d35f4d2665590bd8e1e6b6) requiere un servidor, embeddings y un modelo visual en su configuración documentada. Se mantuvo FTS5 por su compatibilidad local y por el resultado obtenido. La prueba comparativa de rendimiento de OpenViking queda pendiente. No se ejecutó un piloto real ni se midió la biblioteca del titular.

## Procedencia

Se revisó `tools/inventario.py` y se adaptó su verificación de enlaces, hashes y metadatos para soportar pausa y reanudación. Para la extracción, [pypdf](https://pypdf.readthedocs.io/en/stable/user/extract-text.html) precisa un segundo motor de renderizado para escaneos. [pypdfium2](https://github.com/pypdfium2-team/pypdfium2) 5.15.2 reúne capa de texto y rasterización bajo BSD-3-Clause o Apache-2.0, con avisos adicionales de PDFium. [Pillow](https://github.com/python-pillow/Pillow) 13.0.0 usa MIT-CMU. [tesserocr](https://github.com/sirfz/tesserocr) 2.13.0 usa MIT y carga Tesseract 5.5.4. Los modelos [tessdata_fast en español e inglés](https://github.com/tesseract-ocr/tessdata_fast/tree/87416418657359cb625c412a48b6e1d6d41c29bd) se usan bajo Apache-2.0. El instalador obtiene ruedas y datos originales, sin incluir esos binarios en la distribución fuente. Versiones y sumas en `tools/library-requirements.txt` y `tools/library_setup.py`.
