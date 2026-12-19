"""Windows x64. Entorno Android aislado y APK de prueba de OpenCoach."""
import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ANDROID = ROOT / "frontend/android"
LOCAL = ROOT / ".local/android"
SDK = LOCAL / "sdk"
JDK = LOCAL / "jdk"
WRAPPER = LOCAL / "wrapper"
BUILDTOOLS = SDK / "build-tools/35.0.0"
GOOGLE = "https://dl.google.com/android/repository/"
ARCHIVES = [
    ("https://github.com/adoptium/temurin21-binaries/releases/download/"
     "jdk-21.0.13.1%2B2/OpenJDK21U-jdk_x64_windows_hotspot_21.0.13.1_2.zip",
     "bbebea1469996b276683c9299c227b294f85c847039c82633218186a4ad4fbf2", JDK),
    (GOOGLE + "platform-36_r02.zip",
     "37607369a28c5b640b3a7998868d45898ebcb777565a0e85f9acf36f29631d2e",
     SDK / "platforms/android-36"),
    (GOOGLE + "build-tools_r35_windows.zip",
     "5753c679a1b90bcf6fbc9945a2ce39dfb9e74f1df0831a1e1866ae5b594326f0",
     BUILDTOOLS),
    (GOOGLE + "platform-tools_r37.0.4-win.zip",
     "03970b47fa3fa4115287c1ed1a47226bbee4d7af467abf42b31ddcdbac02722a",
     SDK / "platform-tools"),
]
GRADLE_JAR = ("https://raw.githubusercontent.com/gradle/gradle/v8.14.3/gradle/wrapper/gradle-wrapper.jar",
              "7d3a4ac4de1c32b59bc6a4eb8ecb8e612ccd0cf1ae1e99f66902da64df296172")


def checksum(file):
    with file.open("rb") as fh:
        return hashlib.file_digest(fh, "sha256").hexdigest()


def fetch(url, digest):
    folder = LOCAL / "downloads"
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / url.rsplit("/", 1)[1]
    if not target.exists():
        print("Descargando", target.name, flush=True)
        with tempfile.NamedTemporaryFile(dir=folder, delete=False) as tmp:
            with urllib.request.urlopen(url, timeout=180) as response:
                if not response.geturl().startswith("https://"):
                    raise SystemExit("Se rechazó el transporte sin TLS.")
                shutil.copyfileobj(response, tmp)
        if checksum(Path(tmp.name)) != digest:
            raise SystemExit("Descarga no verificada.")
        Path(tmp.name).rename(target)
    if checksum(target) != digest:
        raise SystemExit(f"Huella inesperada en {target.name}. Comprueba la descarga.")
    return target


def bootstrap():
    for url, digest, destination in ARCHIVES:
        if destination.is_dir():
            continue
        with zipfile.ZipFile(fetch(url, digest)) as archive:
            stage = Path(tempfile.mkdtemp(dir=LOCAL))
            archive.extractall(stage)
        folder, = stage.iterdir()
        destination.parent.mkdir(parents=True, exist_ok=True)
        folder.rename(destination)
    jar = WRAPPER / "gradle/wrapper/gradle-wrapper.jar"
    jar.parent.mkdir(parents=True, exist_ok=True)
    if not jar.exists():
        shutil.copyfile(fetch(*GRADLE_JAR), jar)


def isolated_env():
    home = LOCAL / "home"
    temp = LOCAL / "tmp"
    for path in (home, temp):
        path.mkdir(parents=True, exist_ok=True)
    env = {k: os.environ[k] for k in ("SystemRoot", "WINDIR", "COMSPEC", "PATHEXT", "OS",
                                      "NUMBER_OF_PROCESSORS", "PROCESSOR_ARCHITECTURE") if k in os.environ}
    env.update(JAVA_HOME=str(JDK), ANDROID_HOME=str(SDK),
               ANDROID_USER_HOME=str(home / ".android"), USERPROFILE=str(home),
               LOCALAPPDATA=str(home / "AppData/Local"), APPDATA=str(home / "AppData/Roaming"),
               GRADLE_USER_HOME=str(LOCAL / "gradle"), TEMP=str(temp), TMP=str(temp),
               JAVA_OPTS=f'"-Duser.home={home}"',
               PATH=os.pathsep.join([str(JDK / "bin"), os.environ["SystemRoot"] + r"\System32"]))
    return env


def gradle(tasks, offline=False):
    jar = WRAPPER / "gradle/wrapper/gradle-wrapper.jar"
    if not jar.is_file() or checksum(jar) != GRADLE_JAR[1] or not (JDK / "bin/java.exe").is_file():
        raise SystemExit("Faltan herramientas verificadas. Lee docs/APK.md para prepararlas.")
    for relpath in ("gradlew.bat", "gradle/wrapper/gradle-wrapper.properties"):
        shutil.copyfile(ANDROID / relpath, WRAPPER / relpath)
    options = ["--offline"] if offline else []
    subprocess.run([WRAPPER / "gradlew.bat", "--no-daemon", "--max-workers=2", *options, *tasks],
                   cwd=ANDROID, check=True, env=isolated_env())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preparar", action="store_true", help="Descargar JDK, SDK aceptado y Gradle")
    parser.add_argument("--offline", action="store_true", help="Usar caché completa local de Gradle")
    parser.add_argument("--release", action="store_true", help="Generar además APK sin firmar")
    args = parser.parse_args()
    if args.preparar:
        bootstrap()
        gradle(["--version"])
        return
    if not (ROOT / "frontend/dist/index.html").is_file():
        raise SystemExit("Primero compila la web con npm --prefix frontend run build")
    tasks = [":app:testDebugUnitTest", ":app:assembleDebug"]
    gradle(tasks + ([":app:assembleRelease"] if args.release else []), args.offline)
    apk = ANDROID / "app/build/outputs/apk/debug/app-debug.apk"
    subprocess.run([JDK / "bin/java.exe", "-jar", BUILDTOOLS / "lib/apksigner.jar",
                    "verify", "--verbose", apk], check=True, env=isolated_env())
    subprocess.run([sys.executable, "-B", ROOT / "tools/android_test.py"], check=True)
    print("SHA-256", checksum(apk), apk.relative_to(ROOT))
    if args.release:
        release = ANDROID / "app/build/outputs/apk/release/app-release-unsigned.apk"
        subprocess.run([sys.executable, "-B", ROOT / "tools/android_test.py", "--release"], check=True)
        print("Sin firmar · SHA-256", checksum(release), release.relative_to(ROOT))


if __name__ == "__main__":
    main()
