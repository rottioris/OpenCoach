# OpenCoach · 19 de diciembre de 2026 · main

Primera versión local funcional. Consultar git log -1 y git status -sb antes de cambiar. Sin remoto ni publicación. El encargo privado se conserva fuera del índice. La memoria documental es suficiente para continuar. Ver docs/PRUEBAS_MEMORIA.md y docs/DECISIONES.md.

Última demostración con Edge y producción. Desde frontend, npm.cmd run build y node tests/journey.mjs recuperaron una sesión de 25 min, una serie y molestia tras cierre con servidor detenido y sin red. Desde raíz, py -3 -B tools/launcher.py sirve http://127.0.0.1:47835/ y en otra consola node frontend/tests/flows.mjs verificó dos expedientes, importación y retorno cifrado, informe repetido, pausa, bloqueo y reapertura. Trabajo local en frontend, tools y tests. Verificación documental inicial 0/31. No equivale al estado real de los recorridos.

Android compiló debug verificada y release sin firma con Gradle aislado. No hay móviles, claves reales, emulador ni revisión clínica. Memoria MCP autónoma y dos instancias Codex comprobadas. Falta comprobar OpenCode. Biblioteca OCR y ciencia de escritorio separadas en docs/BIBLIOTECA.md y docs/CIENCIA.md. Solo sintéticos.
1. Reproducir pruebas de regresión y verificar los cambios del cliente, perfiles y permisos.
2. Recompilar APK tras regenerar dist con py -3 -B tools/android.py --offline --release y auditar los artefactos.
3. Completar registro de evidencia y exportación limpia. Continuar por los primeros criterios alcanzables.
Siguiente comando desde raíz
```
py -3 -B -m unittest discover -s tests -v
```
