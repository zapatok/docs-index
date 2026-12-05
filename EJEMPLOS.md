# Ejemplos resueltos

Tres consultas de punta a punta, con la salida real de la herramienta recortada. Sirven para ver
el método: **buscar → leer el fragmento → citar → revisar vigencia**. Ninguna respuesta se escribió
de memoria.

Todos los comandos usan `web_ro` (solo lectura). `KB_VEC=0` desactiva la parte semántica, así que
lo que ves es el comportamiento de un agente que solo tiene el DSN, sin modelo de embeddings.

---

## 1. Ruido: ¿cuánto tiempo a 84 dB en jornada de 8 horas?

```bash
python3 kb.py buscar "cuánto tiempo puede estar un trabajador expuesto a 84 dB en una jornada de 8 horas" -n 4
```

```
— Protocolo de exposición ocupacional a ruido (PREXOR) (2021), p. 24   [chunk 5392]
  para la empresa un programa de vigilancia revisado y actualizado anualmente, que incorpore
  como mínimo la siguiente información: Puestos de trabajo expuestos a ruido. Tareas y
  actividades de dichos puestos de trabajo. Niveles de ruido para cada puesto de trabajo...
— Protocolo de vigilancia de plaguicidas (2018), p. 5                   [chunk 4799]
— Manual del método CEAL-SM (2022), p. 63                              [chunk 5027]
— Instructivo DS 594 — agente físico ruido (2021), p. 4                [chunk 5274]
```

El buscador flexible encuentra el protocolo correcto, pero **el dato duro está en la tabla del
artículo**, así que se pide explícito:

```bash
python3 kb.py articulo "DS 594" 75 -n 1
```

```
— DS 594, p.29, Art. 75
  Artículo 75: Niveles de presión sonora continua equivalentes, diferentes a 85 dB(A) lento,
  se permitirán siempre que el tiempo de exposición a ruido del trabajador no exceda los
  valores indicados en la siguiente tabla:
  NPSeq [dB(A)]  Tiempo por día:  80 → 24,00 h · 82 → 16,00 · 83 → 12,70 · 84 → 10,08 · 85 → 8,00
```

```bash
python3 kb.py vigencia 18      # doc 18 = DS 594
```

```
{"estado": "vigente", "detalle": "versión del corpus igual o posterior a la BCN (versión vigente 2026-01-16)",
 "fuente": "BCN/leychile", "fuente_url": "https://www.leychile.cl/Navegar?idNorma=167766",
 "consultado": "2026-12-05", "id_norma_bcn": "167766"}
```

**Respuesta citable.** A 84 dB(A) lento el máximo es **10,08 horas** de exposición diaria
(DS 594, 1999, p. 29, Art. 75). Una jornada de 8 horas a ese nivel da una dosis de
8 / 10,08 ≈ **79 %**. Por debajo del 100 % de dosis, pero sobre el criterio de acción de 82 dB(A),
así que entra en vigilancia: nivel I del PREXOR (82–85 dB) → audiometría cada 3 años (PREXOR,
2021, p. 30). El DS 594 está vigente y el PDF del corpus corresponde a la versión consolidada del
16-01-2026.

**Nota de método.** La dosis se calcula, no se cita: 8/10,08 = 0,794. Se declara como cálculo
propio. Y ojo: la tabla arranca en 80 dB porque bajo ese nivel no hay obligación de medir.

---

## 2. ¿Comité paritario con 25 trabajadores?

```bash
python3 kb.py buscar "obligación de constituir comité paritario en una empresa de 25 trabajadores" -n 4
```

```
— Ley 16.744 (1968), p. 24, Art. 66   [chunk 1271]
  Artículo 66 ter.- Las empresas de muellaje estarán obligadas a constituir un Comité Paritario
  de Higiene y Seguridad en cada puerto, terminal o frente de atraque... siempre que, sumados
  los trabajadores permanentes y eventuales, trabajen habitualmente más de 25 personas...
— Compendio Libro IV — Administración del seguro (2026), p. 12   [chunk 8649]
— Compendio Libro IV — Administración del seguro (2026), p. 188  [chunk 9327]
```

El fragmento que devuelve primero es el 66 **ter** (faena portuaria), que no es el caso general.
Se pide el artículo exacto:

```bash
python3 kb.py articulo "Ley 16.744" 66 -n 1
```

```
— Ley 16.744, p.22, Art. 66
  Artículo 66° En toda industria o faena en que trabajen más de 25 personas deberán funcionar
  uno o más Comités Paritarios de Higiene y Seguridad, que tendrán las siguientes funciones:
  1.- Asesorar e instruir a los trabajadores para la correcta utilización de los instrumentos
  de protección; 2.- Vigilar el cumplimiento...
```

**Respuesta citable.** La regla general es "**más de** 25 personas" (Ley 16.744, 1968, p. 22,
Art. 66). Con **25 exactos no nace la obligación**; con 26 sí. El 66 ter agrega una regla especial
para empresas de muellaje, que además suma permanentes y eventuales del año calendario anterior.

**Nota de método.** Aquí el buscador acertó la norma pero erró el artículo; el `articulo` lo
corrige. Traducir "más de 25" a "25 o más" es el error clásico, y el fragmento lo dice literal.

---

## 3. ¿Sigue vigente el DS 40?

```bash
python3 kb.py vigencia 15
```

```
{"estado": "derogado",
 "detalle": "BCN: norma derogada (versión vigente 1995-09-16)",
 "fuente": "BCN/leychile",
 "fuente_url": "https://www.leychile.cl/Navegar?idNorma=1041130",
 "consultado": "2026-12-05", "id_norma_bcn": "1041130"}
```

**Respuesta citable.** El DS 40/1969 está **derogado**: lo reemplazó el DS 44/2024, vigente desde
el 01-02-2025 (DS 44, 2024, p. 40, Artículo Segundo transitorio). No se cita el DS 40 como norma
aplicable; se cita el DS 44. Lo mismo pasa con el DS 54/1969.

**Nota de método.** Este es el control que evita el error caro: un agente puede citar el DS 40 con
página exacta, y sería una cita fiel a un texto muerto. Por eso `buscar` viene con `estado_vigencia`
y `VIGENCIA.md` define qué hacer con cada estado.

---

## Lo que no está

```bash
python3 kb.py buscar "dictamen dirección del trabajo sobre pausas de trabajo" -n 5
```

Devuelve normativa y guías sobre pausas, **pero ningún dictamen de la DT**: ese organismo no está
en el corpus (bloqueo de red al generarlo, ver `INICIO.md`). La respuesta honesta es decir que no
está, no rellenar con conocimiento general sin marcarlo.

Igual con las NCh marcadas `sin_verificar`: la norma está, pero no se pudo confirmar contra el
catálogo del INN si sigue vigente. Se cita con la advertencia.
