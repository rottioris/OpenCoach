# Intercambio OC1

Cada perfil conserva su clave privada localmente. Comparar presencialmente el identificador y la huella completa antes de confiar en el emisor. Para informes vincular también al paciente. La firma acredita el control de esa clave, sin certificar la titulación. Al perder o revocar una clave, retirar la confianza local, crear otro par y repetir el vínculo. Una copia entregada queda fuera del control del remitente.

Enviar solo los campos elegidos, por archivo, con una frase larga aleatoria y exclusiva transmitida por otro canal. El formato admite entre 12 y 512 caracteres. Conservar la frase, la huella pública y el identificador del perfil por separado para restaurar una copia. Perder la frase impide abrirla. La copia excluye claves privadas.

## Referencia técnica

- Archivo ASCII de hasta 4 MiB. Verificar el tamaño antes de leerlo. Formato `OC1.sal.nonce.cifrado`, binarios en base64url sin relleno. Versión, sal de 16 bytes y nonce de 12 bytes separados por puntos forman los datos autenticados. Cada archivo genera ambos valores aleatoriamente.
- [Web Crypto](https://www.w3.org/TR/WebCryptoAPI/) con AES-256-GCM y etiqueta final de 128 bits. Derivación PBKDF2 sobre la frase UTF-8 sin normalizar, HMAC-SHA-256 y [600 000 iteraciones](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html).
- El contenido cifrado es JSON UTF-8 con `publicKey` JWK pública, `signature` ECDSA P-256/SHA-256 en formato P1363 y `message` como cadena firmada en UTF-8. El receptor compara la huella SHA-256 [RFC 7638](https://www.rfc-editor.org/rfc/rfc7638) del emisor contra la confirmada independientemente.
- Ejemplo sintético de mensaje, serializado con JSON.stringify. Las extensiones sugeridas son .ocplan, .ocreport y .ocbackup para los tipos plan, report y backup.

```json
{"version":1,"type":"plan","payload":{"id":"p1","recipient":"b1","revision":1,"expires":"2099-01-01","dosis":{"kg":5}}}
```

El módulo valida la envoltura, fecha inclusiva UTC, identificadores y revisión positiva. Antes de aplicar, la aplicación debe comprobar permisos, paciente, estructura de cada tipo y hashes de recursos. Mantener historiales separados por perfil, remitente y tipo. La función merge conserva revisiones, ignora duplicados exactos de la última y rechaza conflictos. Persistir solo tras confirmar la vista previa, en una sola transacción. Comprobar vigencia también al reabrir.

## Comprobación del módulo el 19 de diciembre de 2026

Desde la raíz, `node --test frontend/tests/exchange.test.mjs`. Fallo inicial por módulo ausente. Tras implementar y refactorizar pasaron 7 pruebas en Node 26.13. Incluyen la clave pública [RFC 7515 A.3](https://www.rfc-editor.org/rfc/rfc7515#appendix-A.3), dos identidades sintéticas, apertura de los tres tipos y una dosis editada y vuelta a cifrar mediante la API clásica de Node. Pendiente verificar interoperabilidad en dispositivos físicos y revisar privacidad en la aplicación integrada.
