# OpenCoach para Android

## Preparar y construir

Abre PowerShell en la raíz del proyecto en Windows x64. Usa Python 3.11 o posterior y Node 22.12 o posterior. La preparación requiere acceso a Internet. Antes de descargar el SDK revisa y acepta los [términos de Android](https://developer.android.com/studio#downloads). El propietario de este entorno autorizó la preparación local sin emulador. El script usa el SDK solo dentro de `.local/android`. No configura programas del sistema.

```powershell
npm --prefix frontend ci --ignore-scripts --no-audit --no-fund
npm --prefix frontend run build
py -3 -B tools/android.py --preparar
py -3 -B tools/android.py
```

En equipos ya preparados, después de cada cambio web vuelve a ejecutar la compilación web y la de Android. Con la caché de Gradle completa, `py -3 -B tools/android.py --offline` permite repetir la compilación Android sin descargar dependencias. La APK de depuración se encuentra en `frontend/android/app/build/outputs/apk/debug/app-debug.apk`. El comando verifica su firma de depuración y compara el contenido web con `frontend/dist`. El SHA-256 que imprime identifica esa compilación. La clave de depuración la genera Gradle en el entorno local aislado. Nunca la distribuyas.

Las herramientas fijadas por `tools/android.py` incluyen Temurin 21.0.13.1+2, Android SDK Platform 36 r02, Build Tools 35.0.0, Platform Tools 37.0.4 y [Gradle 8.14.3](https://gradle.org/release-checksums/). Se verificaron las descargas iniciales frente a los metadatos públicos de [Adoptium](https://api.adoptium.net/v3/assets/latest/21/hotspot?architecture=x64&os=windows&image_type=jdk), [Google](https://dl.google.com/android/repository/repository2-3.xml) y Gradle. Las siguientes instalaciones comparan SHA-256 antes de extraer. El Wrapper se prepara con `gradlew.bat` revisado y el JAR oficial, excluido del kit de auditoría. El script limita Gradle a dos trabajadores, usa un proceso de un solo uso y configura las rutas exclusivamente para el subproceso. Las dependencias de AndroidX se resuelven con Gradle desde Google y Maven Central.

## Cambios respecto a openGym

El 19 de diciembre de 2026 se adaptó [frontend/android de openGym](https://github.com/RobbertSC/openGym/tree/b6cfe2bbd3f099523ffbf2677438864e9a09a06f/frontend/android) de Duarte Santos. Se conservan los avisos y la licencia AGPL del proyecto de origen. Gradle Wrapper conserva el aviso Apache 2.0 del archivo. La configuración, los módulos Gradle y la actividad principal conservan las versiones de SDK, las medidas de barras y teclado y sus pruebas. El código de impresión usa la vista actual de OpenCoach en lugar de aceptar HTML externo. El icono vectorial Android es una adaptación original de `frontend/public/icon.svg` del equipo OpenCoach bajo AGPL-3.0-or-later.

Se sustituyeron la identidad, los recursos visuales y el paso de construcción móvil que copiaba el catálogo. Gradle empaqueta `dist` dentro de `assets/public` y Capacitor 8.5.3 lo sirve localmente. La app no depende de una URL remota ni de un PC. No se incorporaron la instalación automática, Health Connect, ubicación, telemetría, paquetes de animación ni acceso general a los archivos. El permiso de Internet permite las funciones en línea voluntarias. La cámara es opcional y el navegador de Android gestiona su petición cuando el usuario abre la medición. Se desactivan las copias automáticas y el tráfico HTTP en claro. El selector de documentos permite escoger el destino de exportación sin conservar acceso a la carpeta. Si se elige un servicio de nube, éste recibirá el archivo. Escoge almacenamiento local para conservarlo en el dispositivo.

La [guía de pruebas Android de Google](https://github.com/android/skills/blob/8e780adf75c24cefcd8d0f239c4b9cd0a4227724/testing/testing-setup/SKILL.md), Apache 2.0, se consultó sin instalarla. Se separan las pruebas unitarias, las comprobaciones del paquete y las pruebas con dispositivo.

## Evidencia del 19 de diciembre de 2026

1. `py -3 -B tools/android_test.py` falló al inicio por falta de APK. Las pruebas de Java reprodujeron la ausencia del complemento de exportación. Tras programarlo, una regresión adicional detectó que se podía incluir un alias en el nombre. Se limitaron las cuatro extensiones a nombres con base `open`.
2. `py -3 -B tools/android.py --preparar` funcionó con Windows x64. La comprobación inicial informó la falta de Platform Tools. Se incluyó la descarga verificada con versión fija y se desactivó la descarga automática de SDK en Gradle. El intento anterior a la primera web falló al faltar `frontend/dist/index.html`. Es una precondición de la APK.
3. `py -3 -B tools/android.py --release` completó la compilación 0.1.0. Las cinco pruebas JUnit de geometría de barras y exportación pasaron. En cada variante pasaron las tres comprobaciones de identidad, permisos, ajuste de copias automáticas, HTTP en claro y contenido local. La primera compilación comprobó que los seis archivos de la web coincidían byte a byte. Se comprobó la firma v2 de depuración y la alineación de la variante de distribución sin firmar.
4. Android Lint avisó de un recurso aparentemente sin uso. `javap` confirmó que Cordova busca `config.xml` mediante `getIdentifier` en tiempo de ejecución. Se declaró ese recurso dinámico en `res/raw/org_opencoach_keep.xml`. La repetición de `:app:lintDebug` terminó sin incidencias. Para repetir con las dependencias descargadas, ejecuta `py -3 -B -c "import tools.android as a; a.gradle([':app:lintDebug'], True)"`.
5. Quedan pendientes la firma del titular, la instalación, la prueba de actualización y las pruebas con dispositivo de los apartados A04 y A24. No se inició emulador. Estas pruebas de compilación tampoco miden la accesibilidad con una persona usuaria, la precisión de la cámara ni la validez clínica.

## Instalar, actualizar y conservar datos

Usa exclusivamente datos ficticios en depuración. Transfiere la APK verificada a un Android 7.0 o posterior con WebView actualizado. Si el sistema lo requiere, habilita temporalmente la instalación de aplicaciones para el gestor de archivos elegido y retira ese permiso después. Abre la APK para instalarla. Antes de actualizar, exporta una copia privada y comprueba su recuperación. Para mantener los datos, instala encima una versión con el mismo identificador y clave y un número de versión mayor. La variante de depuración `org.opencoach.mobility.debug`, la de distribución `org.opencoach.mobility` y la PWA tienen almacenes independientes. Para migrar entre ellas usa una copia privada verificada. Desinstalar elimina los datos locales.

En el teléfono prueba apertura en frío sin red, una serie, pausa, cierre forzado, reanudación y conservación tras actualizar. Comprueba Atrás, teclado, orientación, controles táctiles, zoom y TalkBack. Cancela y repite la importación y exportación con Archivos. Rechaza y concede la cámara en pruebas separadas. Verifica que se detenga al salir. Registra el modelo, Android, WebView, versiones, resultados y fallos sin capturar datos identificables.

## Firma de distribución por el titular

La opción `py -3 -B tools/android.py --release` prepara también `frontend/android/app/build/outputs/apk/release/app-release-unsigned.apk` sin firma. Usa `versionCode` creciente en `frontend/android/app/build.gradle`. Antes de publicar, revisa fuentes, avisos, licencia y pruebas con dispositivos. Mantén la clave de distribución y su copia protegida fuera del repositorio, del paquete y del historial de comandos. El titular debe controlar la clave. Si aún no dispone de una, puede crearla una vez con `keytool -genkeypair`. Usa rutas privadas fuera del proyecto y deja que los programas pidan las contraseñas de forma interactiva.

```powershell
$java = '.local/android/jdk/bin/java.exe'
$bt = '.local/android/sdk/build-tools/35.0.0'
$apk = 'frontend/android/app/build/outputs/apk/release/app-release-unsigned.apk'
$clave = Read-Host 'Ruta privada del almacén de distribución .p12'
$salida = Read-Host 'Ruta nueva para la APK firmada'
# Solo en la primera firma, si no hay clave existente
if (-not (Test-Path -LiteralPath $clave)) {
  & .local/android/jdk/bin/keytool.exe -genkeypair -keystore $clave -storetype PKCS12 -alias opencoach -keyalg RSA -keysize 3072 -validity 10000
  if ($LASTEXITCODE) { throw 'No se creó el almacén' }
}
if (Test-Path -LiteralPath $salida) { throw 'Elige otro destino para conservar la versión actual' }
& "$bt/zipalign.exe" -c -P 16 4 $apk
if ($LASTEXITCODE) { throw 'Revisar alineación antes de firmar' }
& $java -jar "$bt/lib/apksigner.jar" sign --ks $clave --ks-key-alias opencoach --out $salida $apk
if ($LASTEXITCODE) { throw 'Firma incompleta' }
& $java -jar "$bt/lib/apksigner.jar" verify --verbose --print-certs $salida
if ($LASTEXITCODE) { throw 'Firma inválida' }
Get-FileHash -Algorithm SHA256 -LiteralPath $salida
```

Verifica que el certificado coincide con el que controla el titular. El ejemplo usa el alias `opencoach`. Si existe una clave anterior, usa su alias real y conserva ese mismo almacén. Referencias de [apksigner](https://developer.android.com/tools/apksigner) y [zipalign](https://developer.android.com/tools/zipalign).
