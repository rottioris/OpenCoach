"""Pruebas de la APK generada por Gradle, sin teléfono ni claves de usuario."""
import hashlib
import json
import re
import subprocess
import sys
import unittest
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "frontend"
RELEASE = "--release" in sys.argv
APK = WEB / "android/app/build/outputs/apk" / (
    "release/app-release-unsigned.apk" if RELEASE else "debug/app-debug.apk")
AAPT = ROOT / ".local/android/sdk/build-tools/35.0.0/aapt.exe"
APP_ID = "org.opencoach.mobility"


class ApkTest(unittest.TestCase):
    def setUp(self):
        self.assertTrue(APK.is_file(), f"Falta construir {APK.name}")

    def test_identidad_y_permisos_del_manifiesto_final(self):
        info = subprocess.check_output([AAPT, "dump", "badging", APK]).decode("utf8")
        package = APP_ID if RELEASE else APP_ID + ".debug"
        self.assertIn(f"package: name='{package}'", info)
        self.assertIn("application-label:'OpenCoach'", info)
        self.assertIn("sdkVersion:'24'", info)
        self.assertIn("targetSdkVersion:'36'", info)
        permisos = set(re.findall(r"uses-permission[^:]*: name='([^']+)'", info))
        self.assertEqual(permisos - {package+".DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION"},
                         {"android.permission.INTERNET", "android.permission.CAMERA"})
        self.assertEqual("application-debuggable" in info, not RELEASE)

    def test_sin_copias_automaticas_ni_http(self):
        xml = subprocess.check_output([AAPT, "dump", "xmltree", APK, "AndroidManifest.xml"]).decode("utf8")
        for field in ("allowBackup", "usesCleartextTraffic", "fullBackupContent"):
            self.assertRegex(xml, rf"android:{field}[(][^)]+[)]=[(]type 0x12[)]0x0\b")

    def test_paquete_web_completo_y_local(self):
        with zipfile.ZipFile(APK) as apk:
            cfg = json.loads(apk.read("assets/capacitor.config.json"))
            self.assertEqual(cfg["appId"], APP_ID)
            self.assertNotIn("server", cfg)
            self.assertFalse(cfg["android"]["allowMixedContent"])
            self.assertEqual(cfg["loggingBehavior"], "none")
            self.assertFalse(cfg["android"]["webContentsDebuggingEnabled"])
            dist = WEB / "dist"
            expected = {p.relative_to(dist).as_posix() for p in dist.rglob("*") if p.is_file()}
            self.assertIn("index.html", expected)
            actual = {n.removeprefix("assets/public/") for n in apk.namelist()
                      if n.startswith("assets/public/") and not n.endswith("/")}
            self.assertSetEqual(actual, expected)
            for name in actual:
                packed = hashlib.sha256(apk.read(f"assets/public/{name}")).digest()
                self.assertEqual(packed, hashlib.sha256((dist / name).read_bytes()).digest(), name)
            for name in apk.namelist():
                self.assertNotRegex(name.lower(), r"catalogue/media|gymvisual|exercise-media|opengym|[.](pem|jks|key|keystore|ocplan|ocreport|ocbackup|pdf|sqlite|env)$")


if __name__ == "__main__":
    unittest.main(argv=[s for s in sys.argv if s != "--release"], verbosity=2)
