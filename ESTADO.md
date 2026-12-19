# OpenCoach · 2026-12-19 · main sin revisión inicial
Hito de continuidad. Kit revisado, raíz Git local creada, referencias y exclusiones en preparación. Última comprobación del kit con py -3 -B -m unittest discover -s tests -v (14 correctas antes de ampliar). py -3 -B tools/entrega.py devuelve 1, pendientes los 31 criterios. Sin demostración de producto aún. Autorizaciones en docs/DECISIONES.md.
1. Comprobar memoria y recuperación de la revisión fijada de openGym, sin repetir el preparador si existe openGym-src.
2. Compilar la base y adaptar el recorrido independiente y Coach.
3. Probar intercambio, Android, biblioteca y demás criterios.
Siguiente comando desde la raíz
```
py -3 -B -m unittest discover -s tests -v
```
