# OpenCoach en Linux

Guía de instalación y uso en Linux. La aplicación web, los perfiles, el intercambio de archivos y la biblioteca DOCX/PPTX funcionan sin servidor clínico y sin cuentas.

## Estado de compatibilidad

- **Verificado en:** Fedora 45 x86_64, Python 3.15 para el iniciador, Python 3.12 para PDF/OCR, Node 26 y Chromium.
- **Diseñado para:** distribuciones Linux **x86_64** modernas con **glibc 2.28 o superior**: Ubuntu 20.04 o posterior, Debian 10 o posterior, Fedora 30 o posterior, RHEL/Rocky Linux 8 o posterior y derivadas.
- **No compatible con los manifiestos actuales:** Alpine Linux u otras distribuciones basadas en musl, ARM64/ARMv7, sistemas de 32 bits ni distribuciones con glibc anterior a 2.28.
- Todavía no se ha probado en una matriz de contenedores de distintas distribuciones. Si algo falla, revisa primero los requisitos de esta página.

## Requisitos

| Uso | Requisito |
|---|---|
| Web e iniciador | Python 3.11 o superior y un navegador moderno (Firefox, Chromium, Chrome o similar). |
| Compilar la web | Node **20.19+** o **22.12+** y npm. Solo es necesario para generar `frontend/dist`; no para usar un paquete que ya lo incluya. |
| Biblioteca/Ciencia (interfaz) | Tkinter instalado en el Python que ejecuta `./Biblioteca.sh` o `./Ciencia.sh` (normalmente `python3`). |
| Biblioteca PDF/OCR | Python **3.12 x86_64** con `pip`, más las dependencias verificadas de `tools/library-requirements-linux.txt`. |
| Voz y modelo local descargable | No hay binarios Linux verificados todavía. En Linux usa Ollama o un proveedor compatible con la API del Coach. |

Instala Tkinter con el gestor de paquetes de tu distribución. Los nombres habituales son:

- Ubuntu, Debian y Linux Mint: `python3-tk`
- Fedora y RHEL/Rocky: `python3-tkinter`
- Arch Linux y derivadas: `tk`

También necesitas el navegador instalado por el sistema. En un equipo sin entorno gráfico, la web funciona con `./OpenCoach.sh --sin-abrir`, pero las ventanas de Biblioteca y Ciencia requieren una sesión gráfica (X11 o Wayland).

## Inicio rápido

Desde la raíz del proyecto:

```bash
# Solo en una copia nueva del repositorio: genera frontend/dist
npm --prefix frontend ci
npm --prefix frontend run build

# Inicia el servidor local y abre el navegador
./OpenCoach.sh
```

La aplicación queda disponible en:

```text
http://127.0.0.1:47835/
```

Mantén abierta la terminal mientras la uses. Para detenerla, pulsa `Ctrl+C`. Si el navegador no se abre automáticamente, copia la dirección en tu navegador. Para iniciar sin intentar abrir una ventana:

```bash
./OpenCoach.sh --sin-abrir
```

También puedes ejecutar directamente:

```bash
python3 -B tools/launcher.py
```

`frontend/dist`, `frontend/node_modules` y `.local` están excluidos de Git. En una copia limpia del repositorio hay que compilar la web; si recibes el aviso **“Falta la web”**, ejecuta de nuevo `npm --prefix frontend ci` y `npm --prefix frontend run build`.

## Biblioteca y PDF/OCR

La biblioteca puede leer DOCX y PPTX en Linux sin dependencias externas. Para leer PDF y OCR necesita instalar una sola vez sus dependencias en `.local/library`:

```bash
python3.12 -B tools/library_setup.py
./Biblioteca.sh
```

El instalador:

- exige **Python 3.12 x86_64**;
- instala ruedas manylinux con hashes comprobados desde `tools/library-requirements-linux.txt`;
- descarga los modelos de idioma inglés y español con hashes verificados;
- guarda el intérprete usado para que los procesos hijos utilicen el Python correcto.

Las ruedas incluyen libtesseract y libleptonica, por lo que no necesitas instalar Tesseract desde la distribución. Si `python3.12` no existe en tu distribución, puedes obtenerlo con `uv`:

```bash
uv python install 3.12
PY312="$(uv python find 3.12)"
"$PY312" -B tools/library_setup.py
```

La descarga de dependencias y modelos necesita conexión a internet la primera vez. Después, la lectura y el OCR se ejecutan en local. Si mueves el proyecto de carpeta o cambias de intérprete, vuelve a ejecutar `tools/library_setup.py` para actualizar la ruta guardada.

La preparación anterior es para el lector de PDF/OCR. La interfaz de escritorio de Biblioteca y Ciencia sigue usando `python3` y necesita Tkinter.

## Ciencia

La bandeja científica se abre con:

```bash
./Ciencia.sh
```

Necesita Tkinter y una sesión gráfica. Las consultas a fuentes públicas se realizan cuando actualizas la bandeja; la base local se guarda en la carpeta de datos del usuario.

## Modelo local e inteligencia artificial

- **Opcional:** OpenCoach funciona sin IA.
- En Linux puedes configurar **Ollama** o un proveedor compatible desde la aplicación.
- `./Modelo.sh` y la descarga automática de `llama.cpp`/Qwen siguen teniendo manifiestos verificados solo para Windows x64. En Linux el instalador rechaza descargar el binario para evitar instalar un ejecutable no verificado.
- La transcripción de voz también usa motores verificados solo para Windows. En Linux no se descarga ningún binario de voz.

## Dónde se guardan los datos

En Linux se usa la carpeta estándar de datos del usuario:

```text
${XDG_DATA_HOME:-~/.local/share}/OpenCoach/
```

Las dependencias y modelos del lector se guardan aparte, dentro del proyecto, en `.local/library/`. Esa carpeta no debe copiarse a un paquete ni compartirse.

El servidor solo escucha en `127.0.0.1:47835`; no expone la aplicación a la red local. Si el puerto está ocupado, cierra la instancia anterior o comprueba con:

```bash
pgrep -af "tools/launcher.py"
```

## Pruebas y verificación

Desde la raíz del proyecto:

```bash
python3 -B -m unittest discover -s tests -v
npm --prefix frontend test
npm --prefix frontend run build
python3 -B tools/entrega.py
```

`tools/entrega.py` solo revisa el registro documental y devuelve código 1 mientras queden criterios pendientes en `ACEPTACION.json`; no sustituye la ejecución de las pruebas.

Las pruebas del navegador usan Playwright. En Linux se puede usar Chromium instalado por el sistema o el caché de Playwright. Si Playwright no encuentra un navegador, instala el suyo:

```bash
cd frontend
npx playwright install chromium
cd ..
```

Con el servidor iniciado en otra terminal (`./OpenCoach.sh --sin-abrir`), los recorridos de integración se ejecutan con:

```bash
for test in flows weekly journey resilience offline coach; do
  node "frontend/tests/$test.mjs"
done
```

`offline.mjs` necesita FFmpeg con un codificador H.264 (`libx264` o `libopenh264`). `.local` y `frontend/node_modules` no están versionados, así que en una copia nueva hay que generarlos antes de ejecutar las pruebas.

## Problemas frecuentes

| Síntoma | Solución |
|---|---|
| `Falta la web` | Ejecuta `npm --prefix frontend ci` y `npm --prefix frontend run build`. |
| `Puerto local 47835 ocupado` | Cierra la instancia anterior o localiza el proceso con `pgrep -af "tools/launcher.py"`. |
| `ModuleNotFoundError: No module named 'tkinter'` | Instala Tkinter para el `python3` del sistema (`python3-tk`, `python3-tkinter` o `tk`). |
| `Abre con Python 3.12...` | Ejecuta `tools/library_setup.py` con Python 3.12 x86_64; si no está instalado, usa `uv`. |
| La interfaz abre pero el OCR falla | Vuelve a ejecutar `python3.12 -B tools/library_setup.py` y comprueba que `.local/library/interpreter.txt` apunta a un Python existente. |
| No se abre el navegador | Abre manualmente `http://127.0.0.1:47835/` o inicia con `./OpenCoach.sh --sin-abrir`. |
