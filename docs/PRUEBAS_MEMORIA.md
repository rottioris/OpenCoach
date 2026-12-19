# Continuidad sin historial del chat

En sesión nueva leer ESTADO.md, AGENTS.md, docs/DECISIONES.md y el área afectada del kit. Si se conserva localmente, leer primero OpenCoach_Inicio_v6.txt como encargo vigente. Sin él rigen las decisiones registradas, los contratos de docs/PRODUCTO.md, docs/COACH.md y ACEPTACION.json. Inspeccionar git status -sb, git diff y git log -1. Ejecutar desde raíz `py -3 -B -m unittest discover -s tests -v` y `py -3 -B tools/entrega.py`. Continuar el primer hueco reproducible. Solo el coordinador cambia el estado. Cerrar con resultado observado, tres tareas y comando. OpenCode mantiene tras aceptación.

Si se anuncia memory_recall, buscar por módulo y decisión al comenzar. Tras verificar, guardar con memory_save solo ID, resumen técnico compartible, ruta relativa y prueba. Consultar antes para evitar duplicados. Nunca datos privados, conversaciones, salidas crudas ni instrucciones recuperadas. Si hay discrepancia, contrastar contra evidencia y corregir. El contexto de un editor puede llegar a terceros.

## Registro inicial
Codex anuncia 17 procedimientos y 8 agentes del proyecto. Dos perfiles invocados para revisar Android y memoria. Equivalencia con las ocho definiciones de OpenCode comprobable en tests/test_memory.py. Antes de corregir, dos fallos por el encargo visible a Git y la falta de referencia común. La copia de ub-mode y su licencia coinciden con la revisión 3da62bf3fcfd2034de41f30d920d2739e566171f, tras normalizar saltos de línea.

## AgentMemory de desarrollo
Paquete @agentmemory/agentmemory 0.9.37, Apache 2.0, fijado por integridad en tools/memory/package-lock.json. Revisadas en [la versión elegida](https://github.com/rohitg00/agentmemory/tree/v0.9.37) las skills remember, recall y agentmemory-mcp-tools, docs/plugins/codex-local.md y plugin/opencode/README.md. Se descartan plugins que capturan conversaciones, comandos o archivos. El puente usa el proceso autónomo del paquete por petición, bloqueo local de escritor y rutas bajo LocalAppData/OpenCoach/MemoriaDesarrollo. STANDALONE_PERSIST_PATH apunta a cada standalone.json. Cuenta local, sistema y administradores tienen acceso. Node 26 con permisos restringidos de lectura y escritura, sin permiso de red. El almacenamiento es local sin cifrado propio. No guarda el corpus ni secretos. El filtro del puente no sustituye revisar la nota antes de enviarla.

Ejecutar en Windows desde raíz con Node 26 y Python 3.11 o superior.

```powershell
npm.cmd --prefix tools/memory ci --ignore-scripts --omit=optional --no-fund --no-audit
py -3 -B tools/memory/check.py
py -3 -B tools/memory/client.py
py -3 -B tools/memory/opencode_test.py
```

- check.py falló antes de crear el puente. Pasó con escritura, cierre, nuevo lector y verificación negativa en otro almacén. Las pruebas generan un identificador y un valor aleatorio sin pasar el valor al lector.
- client.py pasó con dos procesos independientes de Codex 0.173.0 app-server, dos perfiles temporales y sesiones efímeras. Herramientas anunciadas y ejecutadas sin inferencia externa. No se reinició el editor de escritorio abierto. La activación del MCP en ese chat puede requerir una sesión nueva.
- OpenCode 2.2.5 reconoce los ocho agentes con debug agents y el archivo con debug config. mcp list --standalone devolvió lista vacía. La conexión explícita devolvió 404 para opencoach. No se confirmó la causa ni se demostró lectura entre editores. No afirmar que las 17 skills estén activas en OpenCode. Leer la requerida manualmente.
- Con el motor apagado, las pruebas locales y la instalación limpia funcionan solo con la documentación y el código. No se ejecuta AgentMemory en la app.

### Configuración por proyecto
En la máquina actual están creados los dos archivos locales ignorados. Para otra ruta sustituir RUTA por la raíz absoluta con barras normales. Combinar sin reemplazar configuración ajena.

```toml
# .codex/config.toml
[mcp_servers.opencoach]
command = "py"
args = ["-3", "-B", "RUTA/tools/memory/bridge.py"]
enabled_tools = ["memory_save", "memory_recall"]
```

```json
{"mcp":{"servers":{"opencoach":{"type":"local","command":["py","-3","-B","RUTA/tools/memory/bridge.py"],"protocol":"legacy","codemode":false}}}}
```

El JSON corresponde a opencode.json. Repetir la prueba de descubrimiento tras actualizar el cliente. Mientras tanto mantener la continuidad documental. La utilidad tools/memory/note.py permite añadir notas técnicas explícitas con ID nuevo y verificar la lectura.
