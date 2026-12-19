# OpenCoach 0.1.0 · edición de prueba

## ⚠️ Advertencia importante

**OpenCoach no es un dispositivo médico, no está validado para uso clínico y no sustituye la opinión, el diagnóstico ni la prescripción de un profesional de la salud (fisioterapeuta, médico del deporte, entrenador u otro especialista).**

Es una aplicación de código abierto, educativa y de registro personal. No verifica dosis, no autoriza retorno deportivo, no ofrece vigilancia en tiempo real y no puede invalidar ni reemplazar el juicio de un profesional. Cualquier decisión sobre entrenamiento, lesión o tratamiento debe ser revisada por un profesional cualificado.

---

## ¿Qué es OpenCoach?

OpenCoach es una aplicación local de fuerza, movilidad y seguimiento, **sin cuentas de usuario, sin servidor de intercambio y sin sincronización automática**. Todos los datos quedan en el dispositivo de la persona que la usa.

Está **derivada de openGym** (commit `b6cfe2b`, licencia AGPL v3 de RobbertSC/openGym) y reutiliza componentes de otros proyectos de código abierto. Es un proyecto independiente sin respaldo oficial de ninguno de sus orígenes.

### Tres experiencias sin cuentas

- **Entreno por mi cuenta:** crea planes personales, registra series, esfuerzo, molestias y consulta una biblioteca pública de referencia.
- **Trabajo con pacientes:** el profesional crea expedientes locales separados por alias, diseña planes, firma y exporta solo los campos autorizados.
- **Recibí un plan:** el paciente importa un archivo cifrado y firmado, verifica el emisor, registra lo realmente hecho y devuelve un informe sin modificar la prescripción.

### IA opcional y sin red obligatoria

La inteligencia artificial es opcional. Se puede usar con un modelo local, un proveedor compatible o desactivarse por completo. El producto funciona sin conexión a internet y sin servidor clínico.

---

## Qué NO es OpenCoach

- No es un producto clínico validado ni una historia clínica autorizada.
- No valida ni invalida opiniones profesionales.
- No tiene verificación médica, regulatoria ni de seguridad para uso diagnóstico.
- No recomienda automáticamente continuar ante dolor o molestia.
- No envía datos a analíticas, proveedores ni repositorios remotos.
- No certifica títulos profesionales ni cualificaciones del titular.

---

## Empezar en Windows

Extrae **OpenCoach-Windows.zip** completo. Con Python 3.11 o superior, ejecuta:

```powershell
py -3 -B tools\launcher.py
```

Abre http://127.0.0.1:47835/ en el navegador. Mantén abierta la ventana del iniciador mientras lo uses. Para detenerlo, pulsa Ctrl+C.

No necesitas Node, Codex, OpenCode, un proveedor ni libros para entrenar.

## Empezar en Linux

Consulta la guía detallada en [README_LINUX.md](README_LINUX.md): requisitos por distribución, instalación, PDF/OCR, rutas de datos, pruebas y solución de problemas.

Con Python 3.11 o superior y la web compilada, ejecuta desde la raíz:

```bash
./OpenCoach.sh
```

También funciona `python3 -B tools/launcher.py`. Las herramientas de escritorio tienen lanzadores equivalentes: `./Biblioteca.sh`, `./Ciencia.sh` y `./Modelo.sh`. La biblioteca puede leer DOCX y PPTX en Linux sin dependencias externas. Para PDF y OCR en Linux x64, con Python 3.12 y Tk instalados, prepara las dependencias una sola vez:

```bash
python3.12 -B tools/library_setup.py
```

El instalador usa `tools/library-requirements-linux.txt`, comprueba los hashes de las ruedas y los modelos de idioma, y guarda el intérprete para los procesos hijos. La voz y el modelo local descargable siguen requiriendo motores verificados para Linux; sin ellos se pueden usar Ollama o un proveedor compatible y la aplicación web sigue funcionando.

Elige **entrenamiento personal**, **profesional** o **paciente**. La opción de ejemplo es pública en ese navegador. Para otros perfiles crea un alias y frase locales. Sin recuperación de frase: si la pierdes, no se puede recuperar el perfil.

---

## Móvil

- **iPhone:** sirve el contenido desde un origen HTTPS autorizado, abre en Safari y pulsa Compartir → Añadir a pantalla de inicio.
- **Android:** instala la aplicación desde Chrome o consulta la [guía APK](docs/APK.md).
- El puerto local de Windows no es una URL del teléfono. Prepara cada dispositivo por separado y comprueba el funcionamiento en modo avión antes de salir.

---

## Código y pruebas

Desde la raíz del repositorio:

```powershell
py -3 -B -m unittest discover -s tests -v
npm.cmd --prefix frontend test
npm.cmd --prefix frontend run build
py -3 -B tools/entrega.py
```

En Linux usa `python3` y `npm` en lugar de `py -3` y `npm.cmd`.

Los perfiles de desarrollo y el kit se incluyen solo como fuentes. Para desarrollo consulta `docs/PRODUCTO.md`, `docs/COACH.md`, `docs/PRUEBAS.md`, `CONTRIBUTING.md` y `ESTADO.md`.

---

## Estado del proyecto

Versión **0.1.0 candidata**. Algunos criterios de aceptación están verificados y otros pendiente de dispositivos reales, firma del titular, revisión clínica y pruebas con personas. Consulta `ACEPTACION.json` y `ESTADO.md` para el detalle.

No publicar directamente el historial local. No exponer el corpus de usuarios ni datos de prueba personales.

---

## Licencia

**AGPL v3** (derivado de openGuy). Conserva `LICENSE`, `NOTICE.md` y `THIRD_PARTY_NOTICES` en toda distribución autorizada. El código fuente correspondiente está disponible en el repositorio y se puede descargar desde la aplicación como `fuentes.zip`.

No presentes OpenCoach como producto oficial de openGym ni de ninguno de sus proyectos de origen.

---

## Soporte y recuperación

Consulta `docs/soporte.md` para errores, recuperación sin pérdida y límites de copias o claves extraviadas. Antes de desinstalar, verifica que tienes una copia cifrada en otra instalación.
