# OpenCoach · 19 de diciembre de 2026 · main · 0.1.0 candidata

Código funcional en 0aca6e0, documentación y empaquetado en 3d19d30. Este cierre actualiza pruebas, estado y aceptación. Usa git log -1 y git status -sb para comprobar la revisión actual y cambios posteriores. Sin remoto ni publicación. La extracción fue única. No repetir el preparador. Los artefactos locales quedan fuera de Git en entregas/. Revisar docs/DECISIONES.md, docs/PRUEBAS_MEMORIA.md y docs/PRUEBAS.md. La especificación local v6 prevalece.

## Actualización de escritorio

- Consulta personal en Windows separada del Coach público. Ver docs/BIBLIOTECA.md y D05. No buscar ni copiar configuraciones personales en el proyecto. El progreso de un lote se consulta con el comando de estado documentado. Nunca iniciar otro piloto ni repetir el preparador al retomar una sesión.
- `py -3 -B -m unittest discover -s tests` pasó 46 pruebas sin omisiones. Las 20 de la web siguen verdes. Memoria técnica D05 verificada. La revisión documental sigue en 18 de 31. El orden de relevancia del modelo pequeño tiene limitaciones, documentadas en la guía. Quedan pendientes la evaluación de exactitud, el control del resultado al terminar el lote y la validación con el titular.
- Los paquetes de la candidata inicial quedan separados de la instalación personal. No incluyen el índice, la selección privada ni motores descargados.

## Último resultado de la candidata

Instalación limpia de Windows con Python, fuentes sin openGym-src y build idéntico. Servidor de escritorio temporal en http://127.0.0.1:47835/ con py -3 -B tools/launcher.py. Node 26, Edge y FFmpeg para pruebas. No hay dependencias de IA en el producto manual. Desde raíz:

- py -3 -B -m unittest discover -s tests -v pasó 32 pruebas. npm.cmd --prefix frontend test pasó 20.
- npm.cmd --prefix frontend run build y los seis recorridos de docs/PRUEBAS.md pasaron. Sesión de 25 minutos recuperada sin red, dos expedientes, retorno firmado e idempotente, ajuste semanal reversible y cámara sintética.
- py -3 -B tools/test_model.py pasó con Qwen y servidor efímero. Para repetir, mantener activo el iniciador de Windows y libre el puerto 47902. Libros privados no utilizados. Pruebas de OCR y consulta pública en docs/BIBLIOTECA.md y docs/CIENCIA.md.
- py -3 -B tools/android.py --offline --release produjo APK de depuración con firma v2 y APK de distribución sin firma. Sin emulador ni instalación. Ejecutar tools/package.py y tools/test_install.py después de actualizar artefactos y versionar fuentes.
- Memoria MCP persistente probada en procesos separados y dos clientes Codex efímeros. OpenCode 2.2.5 lee la configuración pero no anuncia el servidor. El iniciador de mantenimiento OpenCode-FreeLLMAPI.cmd usa perfil privado aislado. Prueba del proveedor con modelo sintético correcta. No guardar la clave en el proyecto.
- py -3 -B tools/entrega.py devuelve 1 con 18 de 31 verificados. Los trece motivos están en ACEPTACION.json. Consultar SHA256SUMS.txt de entregas para identificar los paquetes actuales.

## Portabilidad Windows/Linux · 19 de diciembre de 2026

- Se añadió `tools/platform_support.py` para centralizar carpeta de datos, bloqueo exclusivo, entorno de procesos hijos e intérprete del lector. `library_personal` usa `fcntl` en Linux y conserva `msvcrt` en Windows; `library_worker` usa `RLIMIT_AS` en POSIX y conserva el Job Object en Windows; `library`, `library_personal`, `library_ui` y `science` usan rutas de datos portables.
- Se añadieron lanzadores `OpenCoach.sh`, `Biblioteca.sh`, `Ciencia.sh` y `Modelo.sh`. `library_setup.py` guarda el intérprete usado y exige un manifiesto de dependencias verificado por plataforma; los motores opcionales descargables mantienen sus hashes de Windows y rechazan Linux hasta disponer de manifiestos verificados.
- En Linux se ejecutó `npm --prefix frontend ci`, `npm --prefix frontend run build` y `npm --prefix frontend test` (20/20). Los seis recorridos Playwright (`flows`, `weekly`, `journey`, `resilience`, `offline` y `coach`) pasaron usando Chromium del sistema; `journey` funciona desde raíz o desde `frontend`.
- Se añadió `tools/library-requirements-linux.txt` con hashes verificados de PyPI para Linux x64/Python 3.12. Con `tools/library_setup.py`, PDFium, Pillow, TesserOCR y los modelos de idioma quedaron instalados en `.local/library`; `python3 -B -m unittest discover -s tests -v` pasó 49 pruebas con 1 omitida (voz) y `tools/library_benchmark.py` se ejecutó con OCR real. Siguen pendientes los motores opcionales de voz y modelo local para Linux; Ollama o un proveedor compatible cubren la IA en Linux.
- Se añadió `README_LINUX.md` con compatibilidad por distribución, requisitos, instalación de la web y PDF/OCR, lanzadores, rutas de datos, pruebas y problemas frecuentes. `README.md` enlaza la guía desde la sección de Linux. La matriz de distros aún no se ejecutó; solo Fedora 45 x86_64 está verificada.

## Próximas tareas
1. Repetir control de entrega. Si hay dispositivos y origen HTTPS autorizados, ensayar A03, A04 y A07. No publicar, firmar ni instalar en dispositivos sin autorización. Si faltan, pasar al punto 2.
2. Completar revisión de dependencias, restricciones, privacidad y migraciones. Avanzar A13, A15, A16 y A17 con cámara real y lectores disponibles. Reproducir el fallo de descubrimiento de MCP en OpenCode sin alterar preferencias globales.
3. Con autorización y credencial renovada introducida localmente, validar FreeLLMAPI, costes y modelo de herramientas. Coordinar firma del titular, revisión clínica, comprensión humana y cierre A18. Codex mantiene el desarrollo hasta aceptación.

Siguiente comando exacto desde raíz
```bash
python3 -B -m unittest discover -s tests -v
```
