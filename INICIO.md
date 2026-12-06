# Empieza aquí

Esta carpeta te deja consultar normativa chilena de prevención de riesgos con cita verificable:
5.937 documentos oficiales (1.254 normas y guías + 4.683 dictámenes DT), 29.585 páginas, 83.438 fragmentos, cada uno con norma, página y artículo,
y con el estado de vigencia de cada documento. Es solo lectura.

No necesitas saber de prevención para usarla. Necesitas saber tres cosas: qué te preguntaron,
qué norma lo respalda, y si esa norma sigue vigente.

## Antes de la primera consulta: cuatro preguntas

Respóndelas cortas. Si no sabes alguna, escríbelo — el agente empieza a servir igual y ajusta
después. Guarda el resultado como `PERFIL.md` (o en la memoria de tu agente).

1. **¿Qué rubro y qué tamaño?** Ej: "constructora, 40 trabajadores", "faena minera, 300",
   "colegio, 25". Cambia qué normas aplican: DS 44/2024 tiene reglas distintas según
   número de trabajadores y giro.
2. **¿Cuál es tu rol?** Experto en prevención, jefe de obra, encargado de RRHH, dueño de la
   empresa, abogado, o "no tengo claro". Cambia el registro de la respuesta y el nivel de detalle.
3. **¿Qué agentes de riesgo o temas te preocupan?** Ruido, sílice, altura, psicosocial, ergonomía,
   sustancias peligrosas, accidentes, comités, seguro laboral… o "no sé": en ese caso pide un
   diagnóstico por rubro y el agente propone los cinco riesgos típicos.
4. **¿Para qué lo vas a usar?** Entender una obligación, preparar una fiscalización, redactar un
   procedimiento, resolver una duda de un trabajador, armar una matriz de riesgos.

## Lista en 60 segundos

```bash
# 1) descarga la herramienta (no necesita dependencias para buscar por texto)
curl -O https://raw.githubusercontent.com/zapatok/docs-index/main/tools/kb.py

# 2) apunta a la base (la cadena viene en mcp.json / el correo de entrega)
export KB_DSN="postgresql://web_ro:...@...neon.tech/neondb?sslmode=require"

# 3) pregunta
python3 kb.py buscar "plazo para denunciar un accidente del trabajo" -n 5
python3 kb.py documento 12          # ficha del documento + estado de vigencia
python3 kb.py vigencia 15           # derogado por Decreto 44 (2025-02-01), con fuente
```

Si prefieres MCP: `mcp.json` ya apunta a `tools/kb_mcp.py` (9 herramientas). Si tu cliente no
tiene MCP, usa `kb.py` por CLI o pega la URL de Pages y el DSN como texto plano en el prompt.

## Cómo se pregunta bien

- **Pregunta completa, no palabras sueltas.** "¿Cuánto tiempo puede estar un trabajador expuesto a
  84 dB en una jornada de 8 horas?" funciona. Si consultas SQL directo, usa `buscar_flex` para
  preguntas y `buscar` para palabras clave (ver `API.md`).
- **Una pregunta, un tema.** Si necesitas dos cosas, haz dos consultas.
- **Pide la cita.** Siempre: norma, año, página, artículo.
- **Pide el hueco.** "¿Esto está en el corpus?" es una pregunta válida y a veces la respuesta
  correcta es "no".

## Reglas que no se negocian

1. **Nunca respondas de memoria.** Busca, lee el fragmento, cita. Si no está en el corpus, dilo.
2. **La vigencia manda.** Cada documento trae estado (`vigente`, `derogado`, `reemplazada`,
   `desactualizada`, `no_vigente`, `sin_verificar`). Antes de citar una norma antigua, revisa:
   el DS 40 y el DS 54 están derogados por el DS 44/2024, y hay dos normas legales desactualizadas
   respecto de la BCN. Tabla completa en `VIGENCIA.md`.
3. **Distingue lo exigible de lo recomendado.** Un DS obliga; una guía MINSAL orienta; una NCh es
   voluntaria salvo que una norma o un contrato la hagan exigible.
4. **Marca los supuestos.** Si el usuario no dijo si tiene 40 o 300 trabajadores, dilo y responde
   para los dos casos en vez de elegir por él.
5. **Nunca inventes páginas ni artículos.** Si el fragmento no trae número de artículo, cita la
   página y di que el artículo no está identificado en ese trozo.

## Archivos de esta carpeta

| Archivo | Para qué |
|---|---|
| `INICIO.md` | este documento: perfil, arranque y reglas |
| `API.md` | funciones SQL, permisos, telemetría y cómo consultar sin MCP |
| `AGENTS.md` | instrucciones para un agente IA (flujo de 4 pasos) |
| `GLOSARIO.md` | 92 siglas y formas de jerga chilena, con a qué se traducen |
| `VIGENCIA.md` | cómo se determinó el estado de cada norma y cómo refrescarlo |
| `EJEMPLOS.md` | consultas resueltas de punta a punta |
| `ENTREGA.md` | qué se entregó, cómo se generó y cómo se regenera |
| `llms.txt` | índice compacto para agentes que leen un solo archivo |

## Lo que esta biblioteca no tiene

- **Dictámenes de la Dirección del Trabajo.** Están bloqueados por red desde el entorno donde se
  generó esto (el sitio corta el handshake TLS a IPs no chilenas). Son la interpretación
  administrativa que la DT aplica al fiscalizar, así que su ausencia es una limitación real, no un
  detalle. Si los consigues, se ingieren con el comando de `ENTREGA.md`.
- **Normas NCh completas certificadas.** Hay 232 NCh, pero 38 no se pudieron verificar en el
  catálogo del INN: figuran como `sin_verificar`.
- **Texto vigente artículo por artículo de la BCN.** Se decidió no duplicar el corpus: la cita es
  por página del PDF oficial, y el PDF se reimprime cuando la BCN cambia la versión.
- **Interpretación jurídica.** Cita la norma y explica qué dice; para decidir un caso litigioso,
  el abogado.
