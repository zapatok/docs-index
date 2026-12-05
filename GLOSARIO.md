# Glosario de jerga chilena de prevención

Los prevencionistas chilenos no escriben "exposición ocupacional a ruido": escriben
**PREXOR**. Esta biblioteca traduce 92 siglas y formas coloquiales a los términos que
realmente aparecen en los documentos, así que puedes preguntar con la jerga tal cual.

La expansión la hace la función `qexpand(q)`; `buscar` la aplica sola. La tercera columna
muestra las raíces a las que se traduce cada término (raíces del stemmer español:
`accident` es *accidente*, `trabaj` es *trabajo*).

## Los que más se preguntan

- **PREXOR** — Protocolo de Exposición Ocupacional a Ruido: vigilancia auditiva, dosis y periodicidad de audiometrías.
- **CPHS** — Comité Paritario de Higiene y Seguridad: obligación, constitución, reuniones y quórum.
- **TMERT** — Trastornos Musculoesqueléticos de Extremidades Superiores: evaluación de puestos y medidas.
- **PLANESI** — Plan Nacional de Erradicación de la Silicosis: exposición a sílice y neumoconiosis.
- **OAL** — Organismo Administrador de la Ley 16.744 (mutualidad o IST): prestaciones y obligaciones del empleador.
- **IUSC** — Informe Único de Sustancias y Condiciones: lo que se declara al OAL.
- **EPP** — Elemento de Protección Personal: obligación de proporcionar, capacitar y reponer.
- **AMIANT** — Asbesto / amianto: prohibición, manejo y enfermedades asociadas.
- **ANDAMI** — Andamios y trabajo en altura física: NCh 2509, 1258, 1466.

## Tabla completa

| Término | Se expande a |
|---|---|
| `16744` | accident, ley, segur |
| `acc` | accident, trabaj |
| `accident` | acc, siniestr |
| `acos` | hostig, psicosocial, violenci |
| `amiant` | asbest |
| `andami` | altur, andami, caid |
| `asbest` | amiant, asbestosis, fibr |
| `burnout` | estres, psicosocial |
| `caid` | altur, andami, proteccion |
| `calor` | estres, temperatur, termic |
| `capacitacion` | entren, formacion, induccion |
| `citostat` | citostat, oncolog, quimioterapi |
| `comit` | cphs, paritari |
| `conduccion` | fatig, transport, vehicul |
| `confin` | atmosfer, espaci, ventilacion |
| `construccion` | andami, faen, obra |
| `cotizacion` | iusc, segur, tas |
| `cphs` | comit, higien, paritari, segur |
| `denunci` | accident, avis, notificacion |
| `derram` | peligr, quimic, sustanci |
| `discapac` | invalidez, rehabilitacion, secuel |
| `ds40` | 40, decret |
| `ds44` | 44, decret, gestion, prevent |
| `ds54` | 54, decret, peligr, sustanci |
| `ds594` | 594, ambient, condicion, decret, sanitari |
| `electr` | arco, contact, electr, energi |
| `embaraz` | lactanci, maternal, muj |
| `emergent` | auxili, evacuacion, incendi, primer |
| `ep` | enfermed, profesional |
| `epp` | casc, equip, guant, personal, proteccion, respir |
| `epps` | equip, personal, proteccion |
| `ergonomi` | musculoesquelet, postur, tmert |
| `espaci` | confin, ventilacion |
| `estres` | burnout, mental, psicosocial |
| `evacuacion` | emergent, incendi, simulacr |
| `exam` | medic, ocupacional, preocupacional, vigil |
| `excavacion` | soterrament, talud, zanj |
| `faen` | construccion, mandant, obra |
| `fatig` | conduccion, somnolent, turn |
| `fiscalizacion` | inspeccion, mult, suses |
| `fri` | temperatur, termic |
| `hds` | dat, hoj, segur, sustanci |
| `hiperbari` | buce, cam, presion |
| `hipobari` | altitud, altur, oxigen |
| `incendi` | amag, evacuacion, extintor, fueg |
| `incident` | accident, casi, investigacion |
| `indemnizacion` | compensacion, pension |
| `induccion` | capacitacion, formacion |
| `invalidez` | discapac, pension |
| `investigacion` | accident, caus, incident |
| `iper` | matriz, peligr, riesg |
| `iusc` | adicional, cotizacion, siniestral |
| `laboral` | profesional, trabaj |
| `ley16744` | 16744, accident, segur |
| `mandant` | contrat, faen, subcontratacion |
| `matriz` | evaluacion, iper, peligr, riesg |
| `menor` | adolescent, niñ, trabaj |
| `muj` | embaraz, lactanci, maternal |
| `mult` | fiscalizacion, infraccion, sancion |
| `musculoesquelet` | ergonomi, tme, tmert |
| `mutual` | administr, mutual, oal, organ |
| `notificacion` | avis, comunicacion, denunci |
| `oal` | administr, mutual, organ |
| `obra` | construccion, faen |
| `paritari` | comit, cphs |
| `peligr` | matriz, riesg |
| `pension` | indemnizacion, invalidez, rent |
| `plaguic` | agroquim, insectic, pestic |
| `planesi` | neumoconiosis, polv, silic |
| `preocupacional` | exam, ingres, medic |
| `prexor` | audiometri, audit, ruid, son |
| `primer` | auxili, botiquin, reanimacion |
| `profesional` | enfermed, laboral |
| `psicosocial` | acos, burnout, carg, estres, mental, violenci |
| `pyme` | empres, micr, pequeñ |
| `quimic` | derram, hds, peligr, sustanci |
| `radiacion` | radiacion, sol, ultraviolet, uv |
| `riesg` | evaluacion, matriz, peligr |
| `ruid` | audiometri, decibel, prexor, son |
| `sancion` | infraccion, mult |
| `silic` | neumoconiosis, planesi, polv, respir |
| `siniestral` | accident, iusc, tas |
| `subcontratacion` | contrat, faen, mandant |
| `suses` | segur, social, superintendent |
| `teletrabaj` | distanci, domicili, remot |
| `tme` | ergonomi, musculoesquelet, tmert |
| `tmert` | carg, ergonomi, levant, musculoesquelet, postur |
| `transport` | carg, conduccion, vehicul |
| `turn` | fatig, jorn, nocturn |
| `uv` | radiacion, sol, ultraviolet |
| `vibracion` | braz, cuerp, vibracion |
| `vigil` | exam, medic, ocupacional, salud |

## Cómo agregar jerga

La tabla se edita con SQL, sin tocar código:

```sql
insert into syn values ('mi jerga', array['raiz1','raiz2'])
on conflict (term) do update set exps = excluded.exps;
```

Para encontrar candidatos no adivines: `consultas_resumen(30)` devuelve las consultas
que **no devolvieron nada** en el último mes. Cada una es un sinónimo que falta.
