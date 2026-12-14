# Licitaciones de obra de vivienda pública en Cataluña y Euskadi (2017-2026)

Base de datos de **86 expedientes de licitación de obra nueva residencial pública** (53 de Cataluña y
33 de Euskadi), con su **presupuesto de licitación sin IVA** y variables sencillas conocidas en el
momento del anuncio. La preparamos para el trabajo de la asignatura *Inteligencia Artificial para la
Ingeniería Industrial* (Máster en Ingeniería Industrial), donde se usa para un problema de regresión:
estimar el presupuesto de una licitación a partir de su número de viviendas y su contexto.

- **Archivo principal:** `Licitaciones_Vivienda_Espana.csv` (CSV, separador coma, UTF-8, saltos de línea LF).
- **Unidad:** un expediente completo de licitación. Puede incluir varios edificios, garajes, locales y
  urbanización asociada.
- **Variable objetivo:** `presupuesto_sin_iva_eur`, presupuesto de licitación sin IVA del expediente
  completo, en euros nominales de la fecha del anuncio. **No** es el coste final, ni el PEM, ni el precio
  de venta de las viviendas.
- **Fecha de descarga de las fuentes:** 13/12/2026. Periodo cubierto: anuncios de 2017 a 2026.
- **Huella SHA-256 del CSV:** `ea6f45d35e3c65007c291ebf25596f8dd15d244c212d696023706e27f37a8cec`

Descarga directa del CSV: `https://github.com/yusufinformatica10-pixel/licitaciones-vivienda-publica/raw/main/Licitaciones_Vivienda_Espana.csv`

```python
import pandas as pd
datos = pd.read_csv("https://github.com/yusufinformatica10-pixel/licitaciones-vivienda-publica/raw/main/Licitaciones_Vivienda_Espana.csv", parse_dates=["fecha_licitacion"])
```

## Contenido del repositorio

| Archivo | Contenido |
|---|---|
| `Licitaciones_Vivienda_Espana.csv` | Los 86 expedientes finales (20 columnas) |
| `Auditoria_Seleccion_Expedientes.csv` | Los 159 candidatos revisados y el motivo de inclusión o descarte de cada uno |
| `Evidencias_Documentales.csv` | Cifras comprobadas en memorias y pliegos: documento, página, unidad, enlace y huella |
| `Procedencia_Datos.json` | Consultas exactas a las API, número de registros, definiciones del objetivo y licencias |
| `Resumen_Seleccion.json` | Recuentos del proceso de selección y huella del CSV |
| `reconstruccion/Preparar_Datos_Vivienda.py` | Script que reconstruye el CSV desde las fuentes normalizadas |
| `reconstruccion/Fuentes_Publicas_Normalizadas.json` | Campos públicos de los 8.401 registros descargados |
| `reconstruccion/Revision_Manual.json` | Decisiones documentales explícitas (cifras corregidas, agrupaciones y exclusiones) |

## Diccionario de variables

| Columna | Tipo | Descripción |
|---|---|---|
| `id_proyecto` | texto | Identificador en esta base (V001 a V086), en orden cronológico |
| `id_fuente` | texto | Identificador del registro en su fuente (prefijo `C_` para PSCP y `E_` para Euskadi) |
| `fuente` | texto | `PSCP` (Cataluña) o `Euskadi` (Open Data Euskadi) |
| `region` | texto | Comunidad autónoma: `Cataluña` o `Euskadi` |
| `organismo` | texto | Organismo que licita (20 distintos) |
| `expediente` | texto | Código del expediente según el organismo |
| `fecha_licitacion` | fecha (AAAA-MM-DD) | Fecha del primer anuncio de licitación |
| `ano_licitacion` | entero | Año de `fecha_licitacion` |
| `n_viviendas` | entero | Número total de viviendas del expediente. Se toma del título u objeto y, cuando hace falta, se corrige o se suma con los documentos del expediente (ver `origen_numero`) |
| `es_euskadi` | 0/1 | 1 si el expediente es de Euskadi; 0 si es de Cataluña |
| `menciona_aparcamiento` | 0/1 | 1 si el título u objeto menciona aparcamiento, garaje o parking |
| `menciona_local_equipamiento` | 0/1 | 1 si el título u objeto menciona un local o equipamiento |
| `n_aparcamientos_texto` | entero o vacío | Número de plazas de aparcamiento cuando el texto lo indica expresamente (vacío en la mayoría) |
| `presupuesto_sin_iva_eur` | decimal | **Objetivo.** Presupuesto de licitación sin IVA del expediente completo (€) |
| `actuaciones` | texto | Actuaciones físicas que cubre el expediente, separadas por `|`. Sirve para que un mismo edificio no aparezca dos veces |
| `titulo` | texto | Título del anuncio tal como se publica |
| `objeto` | texto | Objeto del contrato tal como se publica |
| `origen_numero` | texto | De dónde sale `n_viviendas`: `titulo`, `objeto` o `revision_documental` |
| `nota_revision` | texto | Explicación de la cifra o de la decisión tomada |
| `url_fuente` | texto | Enlace al anuncio oficial |

Un 0 en las columnas `menciona_*` significa que el título no lo menciona, no que la obra no lo tenga.

## Fuentes oficiales

1. **Generalitat de Catalunya, Departament d'Economia i Finances.** *Contractació pública a Catalunya:
   publicacions a la Plataforma de serveis de contractació pública*, conjunto `ybgg-dgi6` del portal
   de transparencia ([ficha del conjunto](https://analisi.transparenciacatalunya.cat/Economia/Contractaci-p-blica-a-Catalunya-publicacions-a-la-/ybgg-dgi6/about_data)).
   Campo usado como objetivo: `pressupost_licitacio_sense_1` (presupuesto de licitación sin IVA del
   expediente completo, incluida la suma de lotes).
2. **Gobierno Vasco, Open Data Euskadi.** API REST de contrataciones públicas
   ([documentación](https://opendata.euskadi.eus/webopd00-apicontract/es/?api=procurements)),
   anuncios de obras de cinco organismos de vivienda (identificadores 42, 82, 287, 358 y 380: VISESA,
   BIDEBI Basauri, Donostiako Etxegintza, Viviendas Municipales de Bilbao e Irunvi). Campo usado:
   `budgetWithoutVAT` (presupuesto sin IVA del anuncio; nunca importes de adjudicación).
3. **Memorias y pliegos** publicados en la PSCP para comprobar cifras concretas, citados con documento,
   página y enlace en `Evidencias_Documentales.csv`.

Las consultas exactas y el número de registros de cada una están en `Procedencia_Datos.json`.

## Licencias y atribución

Esta base es una **obra derivada** de datos abiertos publicados por las administraciones citadas.

- **Datos de Cataluña.** Los metadatos del conjunto `ybgg-dgi6` remiten a las condiciones de uso de la
  Generalitat ([licencias de datos abiertos](https://administraciodigital.gencat.cat/ca/dades/dades-obertes/informacio-practica/llicencies/)),
  que establecen la *Llicència oberta d'ús d'informació – Catalunya*. Exige citar la fuente e indicar la
  fecha de la última actualización.
  Atribución: *Generalitat de Catalunya. Departament d'Economia i Finances.* Datos descargados el 13/12/2026.
- **Datos de Euskadi.** Según la [información legal de Open Data Euskadi](https://opendata.euskadi.eus/general/-/informacion-legal-opendata/),
  la reutilización exige citar la fuente y la fecha de la última actualización, y cada conjunto indica su
  licencia (reconocimiento basado en Creative Commons BY 4.0 o licencia libre de reutilización de la
  información pública).
  Atribución: *Gobierno Vasco. Open Data Euskadi – API de contrataciones públicas.* Datos descargados el 13/12/2026.

Las cifras de los anuncios no se han modificado. Lo que añadimos nosotros es la selección de
expedientes, las cifras de viviendas comprobadas con documentos y la agrupación de actuaciones, todo
documentado en la auditoría y en `Revision_Manual.json`.

## Proceso de selección

De **8.401 registros únicos** descargados (8.105 de la PSCP y 296 de Euskadi) se identificaron **159
candidatos** de obra nueva residencial con un número de viviendas reconocible. Tras revisarlos quedaron
**86 expedientes**. Motivos de descarte:

| Motivo | Expedientes |
|---|---|
| Repetición, lote o nueva licitación de una actuación ya incluida (se conserva el primer expediente admisible) | 26 |
| Sin fecha válida dentro del periodo 2017-2026 y el corte del 13/12/2026 | 19 |
| Sin presupuesto positivo del expediente completo sin IVA | 11 |
| Reforma, demolición, reparación o actuación parcial (PSCP) | 7 |
| Reforma, reparación, instalación o actuación parcial (Euskadi) | 5 |
| Contrato independiente de instalaciones | 1 |
| Fecha de anuncio posterior a la adjudicación | 1 |
| Obra parcial: el pliego excluye movimiento de tierras y cimentación | 1 |
| Centro de día con seis viviendas, alcance no comparable | 1 |
| Viviendas en una rectoría existente, no es promoción nueva comparable | 1 |

Criterios principales:

- Una observación por expediente completo, con su presupuesto global (sin repetirlo por lote).
- Cuando una misma actuación se licita varias veces, se conserva la primera convocatoria admisible y
  las posteriores se descartan, para que un mismo edificio no aparezca dos veces.
- Las cifras de viviendas escritas en letra, repartidas en varios regímenes o ambiguas se comprobaron
  con los documentos del expediente (21 casos con `origen_numero = revision_documental`).
- **No se descartó ningún expediente por su importe** ni por cómo lo predice ningún modelo.
- Las superficies no se incluyen: los documentos usan definiciones distintas (construida, útil,
  ponderada, edificabilidad) y su cobertura es insuficiente.

## Reconstrucción

El CSV se puede regenerar sin conexión a internet a partir de las fuentes normalizadas:

```bash
python -m pip install pandas
python reconstruccion/Preparar_Datos_Vivienda.py
```

El script escribe el CSV y la auditoría en `reconstruccion/salida/` y comprueba que el CSV generado es
idéntico, byte a byte, al publicado (misma huella SHA-256).

## Base complementaria: precios de partidas de obra en Cataluña

Para el trabajo futuro (pasar de estimar el presupuesto total a estimarlo por partidas) hemos revisado
la base pública *Construction Prices from Catalan Public Tenders* (Seked, 2026), publicada en
[Kaggle](https://www.kaggle.com/datasets/sekedai/construction-prices-from-catalan-public-tenders),
[GitHub](https://github.com/Seked-AI/precios-partidas-licitaciones-cataluna) y
[Zenodo](https://doi.org/10.5281/zenodo.24783278) con licencia CC BY 4.0. Contiene 1.183 precios unitarios
de ejecución material de 221 partidas BEDEC, sacados de presupuestos de licitaciones de la misma
plataforma (PSCP).

No la unimos a esta base porque la unidad es distinta (una partida, no un expediente completo) y porque,
al cruzar los enlaces de las licitaciones, **no comparte ningún expediente** con los 86 de esta base: sus
presupuestos son sobre todo reformas y obras municipales de 2026. Sería la fuente natural para un modelo
que estime el coste de una promoción a partir de sus partidas.

## Limitaciones

- Muestra de dos comunidades y de organismos concretos: no representa toda España ni la promoción privada.
- Importes en euros nominales, sin deflactar.
- Instantánea del 13/12/2026: los portales pueden corregir registros históricos después de esa fecha.
- Presupuesto de licitación, no coste final ni plazo real de ejecución.

## Cómo citar

Hantouti Lahsen, Y., Hernández Catalá, P. y Corella Tortajada, Á. (2026). *Licitaciones de obra de
vivienda pública en Cataluña y Euskadi (2017-2026)* [conjunto de datos]. https://github.com/yusufinformatica10-pixel/licitaciones-vivienda-publica.
Elaborado a partir de datos de la Generalitat de Catalunya (PSCP) y de Open Data Euskadi.
