import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools import platform_support as platform


class Plataforma(unittest.TestCase):
    def test_lock_exclusivo(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'lote.lock'
            with platform.exclusive_lock(path):
                with self.assertRaises(OSError):
                    with platform.exclusive_lock(path):
                        pass
            with platform.exclusive_lock(path):
                pass

    def test_datos_por_plataforma(self):
        with tempfile.TemporaryDirectory() as tmp:
            key = 'LOCALAPPDATA' if platform.IS_WINDOWS else 'XDG_DATA_HOME'
            with patch.dict(os.environ, {key: tmp}):
                self.assertEqual(platform.data_dir('OpenCoach', 'Personal'), Path(tmp)/'OpenCoach'/'Personal')

    def test_entorno_hijo(self):
        env = platform.worker_env({'TEMP': '/tmp'})
        self.assertEqual(env['TEMP'], '/tmp')
        self.assertNotIn('OPENCOACH_SECRET_TEST', env)

    def test_interprete_por_nombre(self):
        with patch.dict(os.environ, {'OPENCOACH_PYTHON': 'python3.12'}), \
                patch.object(platform.shutil, 'which', return_value='/usr/bin/python3.12'):
            self.assertEqual(platform.worker_python('.'), ['/usr/bin/python3.12'])
