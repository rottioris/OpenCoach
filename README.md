# OpenCoach · Kit de entrega v5
Fuerza, movilidad y seguimiento en una aplicación abierta. Este directorio contiene planificación, agentes, procedimientos y herramientas de verificación. La aplicación aún debe construirse. El contenido es genérico. No tiene claves, libros, enlaces privados ni perfiles.

Lee docs/BASE.md para conocer las licencias, la skill de Robert C. Martin y los límites de publicación.

## Arranque en Windows
1. Extrae la carpeta completa en una ruta local corta y fuera de carpetas públicas. Conserva los directorios con punto inicial. Abre OpenCoach en Codex con tu cuenta actual. Si ya tienes otro proyecto, usa una carpeta nueva para evitar sobreescribirlo.
2. Copia INICIO.txt en Codex. Consulta PASO_A_PASO.md.
3. Si se interrumpe el trabajo, vuelve a abrir la misma carpeta con Codex y usa RETOMAR.md. Tras la aceptación, OpenCode podrá usar MANTENIMIENTO.md. Si tu versión no descubre agentes personalizados, los procedimientos se pueden leer como Markdown.
4. Lee primero docs/INVESTIGACION.md y después docs/FUENTES.md para entender qué se puede reutilizar. La versión derivada de openGym conservará su AGPL v3. La skill original ub-mode se incluye bajo MIT. El código de openGym todavía debe incorporarse. No publiques el kit antes de revisar permisos y licencias.
5. Herramientas opcionales de solo lectura con Python 3.11 o superior. Ejecuta desde esta carpeta. La comprobación de catálogos requiere una dirección configurada por ti. El inventario no consulta Internet.

    py -3 -m unittest discover -s tests
    py -3 tools/entrega.py  # código de salida 1 mientras falten comprobaciones
    py -3 tools/inventario.py "D:\Biblioteca" > inventario.local.json
    py -3 tools/modelos.py

El informe cuenta archivos y bytes, calcula SHA-256 y agrupa posibles duplicados idénticos. No identifica escaneos. Para evitar descargas involuntarias usa únicamente una carpeta ya descargada. Puede tardar. No incluyas ese informe en Git. Configura FREELLM_BASE_URL (terminada en /v1) y FREELLM_API_KEY por medios privados en la sesión. No escribas claves en archivos de proyecto o capturas.

V5 · Lee docs/PRODUCTO.md primero. Producto sin cuentas ni servidor de intercambio, solo archivos privados. No hay sincronización clínica automática. Consulta docs/ANDROID_Y_WEB.md y docs/DOCUMENTACION.md.

Lee docs/COACH.md y fuentes/iniciales.json. El Coach integrado con modelo intercambiable y conocimiento público inicial es obligatorio en la entrega. Su uso es opcional. La biblioteca privada se importa aparte.
