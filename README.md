# OpenCoach 0.1.0 · edición de prueba
Aplicación local en español de fuerza, movilidad y seguimiento, sin cuentas. Derivada de openGym. Usa datos ficticios. No está validada para uso clínico. La entrega sigue abierta y los resultados están en [el registro de pruebas](docs/PRUEBAS.md).

## Empezar en Windows

Extrae **OpenCoach-Windows.zip** completo. Con Python 3.11 o superior y el iniciador py, haz doble clic en **OpenCoach.cmd**. También puedes ejecutar `py -3 -B tools/launcher.py`. Abre http://127.0.0.1:47835/ en el navegador habitual y sirve únicamente el cliente y su archivo fuente. Mantén abierta la ventana del iniciador mientras lo uses. Para detenerlo pulsa Ctrl+C. Si ya está abierto, entra por esa misma dirección. No necesitas Node, Codex, OpenCode, un proveedor ni libros para entrenar.

Elige [entrenamiento personal](docs/usuarios/independiente.md), [profesional](docs/usuarios/profesional.md) o [paciente](docs/usuarios/paciente.md). La opción de ejemplo es pública en ese navegador. Para otros perfiles crea un alias y frase locales. Sin recuperación de frase. Antes de cambiar de equipo o desinstalar sigue [soporte y copias](docs/soporte.md).

## Móvil

En un origen HTTPS autorizado, sirve el contenido de OpenCoach-web.zip sin cambiar rutas ni retirar fuentes.zip. No se ha publicado ningún sitio. En Safari del iPhone abre esa dirección, pulsa Compartir → Añadir a pantalla de inicio y entra desde el icono. En Android usa Instalar aplicación en Chrome o consulta [APK](docs/APK.md). El puerto local de Windows no es una URL del teléfono. Prepara cada dispositivo por separado, abre los recursos y comprueba el funcionamiento en modo avión antes de salir.

## Complementos de PC
- [Coach y proveedores](docs/soporte.md). Sin modelo hay plantillas y fichas locales. Para Qwen opcional descarga los componentes con `py -3 -B tools/local_model.py --preparar` una sola vez y abre Modelo.cmd. Necesitas unos 520 MB de descarga y espacio para el motor.
- [Biblioteca](docs/BIBLIOTECA.md). Instala dependencias locales con Python 3.12 x64 mediante `py -3.12 -I -B tools/library_setup.py`. Abre Biblioteca.cmd y selecciona tus documentos solo desde la interfaz.
- [Ciencia](docs/CIENCIA.md). Abre Ciencia.cmd con Python 3.12 y Tk. Consulta general bajo demanda. Las dos herramientas de escritorio son independientes del historial del gimnasio.

## Código y pruebas
Desde fuentes.zip, con Node 26 y npm 11 se probó `npm.cmd --prefix frontend ci --ignore-scripts --no-audit --no-fund`, `npm.cmd --prefix frontend run build` y `py -3 -B tools/launcher.py`. Los perfiles de desarrollo y el kit se incluyen solo como fuentes. Para desarrollo consulta docs/PRODUCTO.md, docs/ARQUITECTURA.md, docs/PRUEBAS.md, CONTRIBUTING.md y ESTADO.md. Consulta LICENSE, NOTICE.md y THIRD_PARTY_NOTICES. Conserva el código correspondiente y los avisos en toda distribución autorizada. No publicar directamente el historial local.
