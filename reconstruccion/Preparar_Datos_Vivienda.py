"""Reconstruye Licitaciones_Vivienda_Espana.csv a partir de las fuentes públicas normalizadas.

No consulta internet. Usa dos archivos de esta carpeta:
  - Fuentes_Publicas_Normalizadas.json: campos públicos de los 8.401 registros descargados
    de la PSCP (Cataluña) y de Open Data Euskadi el 13/12/2026.
  - Revision_Manual.json: decisiones documentales explícitas (cifras de viviendas corregidas
    con memorias y pliegos, actuaciones agrupadas y exclusiones justificadas).

Escribe los resultados en reconstruccion/salida/ y comprueba que el CSV generado es idéntico,
byte a byte, al publicado en la raíz del repositorio.

Uso:  python reconstruccion/Preparar_Datos_Vivienda.py
"""
import hashlib
import html
import json
import re
import unicodedata
from pathlib import Path

import pandas as pd

CARPETA = Path(__file__).resolve().parent
RAIZ = CARPETA.parent
SALIDA = CARPETA / "salida"
SALIDA.mkdir(exist_ok=True)

fuentes = json.loads((CARPETA / "Fuentes_Publicas_Normalizadas.json").read_text(encoding="utf-8"))
revision = json.loads((CARPETA / "Revision_Manual.json").read_text(encoding="utf-8"))


def normalizar(texto):
    """Minúsculas, sin entidades HTML y sin tildes, para buscar patrones."""
    texto = html.unescape(str(texto)).lower()
    return "".join(c for c in unicodedata.normalize("NFKD", texto) if not unicodedata.combining(c))


# Patrones del número de viviendas en catalán/castellano (PSCP) y en los títulos de Euskadi
PATRON_PSCP = r"(\d+)\s+(?:habitatges|viviendas)"
PATRON_EUSKADI = r"(\d+)\s*(?:viviendas?|v\.?p\.?o\.?a?|v\.?s\.?a?\b|v\.?p\.?p\.?a?|v\.?p\.?t\.?a?|vvss)"
OBRA_NUEVA = r"construcci|obra nova|nou edifici|edificaci|ejecucion|promocion|contrato mixto"
REFORMA_PSCP = r"enderroc|demolici|reparaci|reforma|conservacio|arranjament|escomes|moviment de terr|continuacio|finalitzacio"
REFORMA_EUSKADI = (r"reparaci|rehabilit|conservaci|parcial|terminaci|iluminaci|filtraci|excavaci|goteras|"
                   r"instalaci[oó]n|suministro|reforma de|reforma integral")


def motivo_exclusion(r, n, nums, origen, fecha, adjudicacion, presupuesto, t, decision):
    """Devuelve el motivo de descarte de un candidato, o '' si se incluye."""
    if decision.get("exclusion"):
        return decision["exclusion"]
    if not 2 <= n <= 1000:
        return "Fuera del ámbito de expedientes de 2 a 1.000 viviendas."
    if pd.isna(fecha) or not pd.Timestamp("2017-01-01") <= fecha <= pd.Timestamp("2026-12-13 23:59:59"):
        return "Sin fecha válida dentro del periodo 2017-2026 y el corte 13/12/2026."
    if r["fuente"] == "PSCP" and re.search(REFORMA_PSCP, t):
        return "Reforma, demolición, reparación o actuación parcial, no obra residencial completa."
    if r["fuente"] == "Euskadi" and re.search(REFORMA_EUSKADI, t):
        return "Reforma, reparación, instalación o actuación parcial, no obra residencial completa."
    if re.search(r"obres d.instal|obras de instal", t):
        return "Contrato independiente de instalaciones."
    if pd.isna(presupuesto) or presupuesto <= 0:
        return "Sin presupuesto positivo del expediente completo sin IVA."
    if not r.get("expediente"):
        return "Sin código de expediente: posible anuncio previo o consulta."
    if pd.notna(adjudicacion) and adjudicacion < fecha.normalize():
        return "Fecha de anuncio posterior a la adjudicación: cronología incompatible."
    if len(set(nums)) > 1 and "n_viviendas" not in decision and (r["fuente"] == "Euskadi" or origen == "objeto"):
        return "Más de una cifra de viviendas sin una suma documental revisada."
    return ""


registros = []
for r in fuentes:
    decision = revision.get(r["id_fuente"], {})
    titulo = html.unescape(r.get("titulo", ""))
    objeto = html.unescape(r.get("objeto", ""))
    t, o = normalizar(titulo), normalizar(objeto)
    patron = PATRON_PSCP if r["fuente"] == "PSCP" else PATRON_EUSKADI
    # Número de viviendas: primero en el título y, si no aparece, en el objeto
    nums = re.findall(patron, t)
    origen = "titulo"
    if not nums:
        nums = re.findall(patron, o)
        origen = "objeto"
    if not nums and "n_viviendas" not in decision:
        continue
    # Solo obra nueva residencial
    if not re.search(OBRA_NUEVA, t + " " + o):
        continue
    n = decision.get("n_viviendas", int(nums[0]) if nums else None)
    fecha = pd.to_datetime(r.get("fecha_licitacion"), errors="coerce")
    adjudicacion = pd.to_datetime(r.get("fecha_adjudicacion"), errors="coerce")
    presupuesto = pd.to_numeric(r.get("presupuesto_total_sin_iva_eur"), errors="coerce")
    plazas = re.findall(r"(\d+)\s+(?:places d.aparcament|plazas de aparcamiento|aparcaments)", t + " " + o)
    registros.append({
        "id_fuente": r["id_fuente"], "fuente": r["fuente"], "region": r["region"], "organismo": r["organismo"],
        "expediente": r["expediente"], "fecha_licitacion": fecha,
        "ano_licitacion": fecha.year if pd.notna(fecha) else None,
        "n_viviendas": n, "es_euskadi": int(r["region"] == "Euskadi"),
        "menciona_aparcamiento": int(bool(re.search(r"aparcament|aparcamiento|garatg|garaje|parking", t + " " + o))),
        "menciona_local_equipamiento": int(bool(re.search(r"local|equipament|equipamiento|centre de dia|mercat|\bcap\b", t + " " + o))),
        "n_aparcamientos_texto": int(plazas[0]) if len(set(plazas)) == 1 else None,
        "presupuesto_sin_iva_eur": float(presupuesto) if pd.notna(presupuesto) else None,
        "actuaciones": "|".join(decision.get("actuaciones", [r["fuente"] + "_" + r["organismo_id"] + "_" + r["expediente"]])),
        "titulo": titulo, "objeto": objeto,
        "origen_numero": "revision_documental" if "n_viviendas" in decision else origen,
        "nota_revision": decision.get("nota", "Primera cifra de viviendas del " + origen + "."),
        "url_fuente": r["url_fuente"],
        "exclusion": motivo_exclusion(r, n, nums, origen, fecha, adjudicacion, presupuesto, t, decision),
    })

# Orden cronológico y eliminación de repeticiones: se conserva el primer expediente de cada actuación
auditoria = pd.DataFrame(registros).sort_values(["fecha_licitacion", "id_fuente"], na_position="last").reset_index(drop=True)
vistas = set()
for i, fila in auditoria.iterrows():
    if fila["exclusion"]:
        continue
    actuaciones = set(fila["actuaciones"].split("|"))
    if actuaciones & vistas:
        auditoria.loc[i, "exclusion"] = ("Repetición, lote o expediente con una actuación ya incluida. "
                                         "Se conserva el primer expediente admisible.")
    else:
        vistas.update(actuaciones)

datos = auditoria[auditoria["exclusion"].eq("")].copy().reset_index(drop=True)
datos.insert(0, "id_proyecto", ["V" + str(i + 1).zfill(3) for i in range(len(datos))])
datos["ano_licitacion"] = datos["ano_licitacion"].astype(int)

# Comprobaciones de calidad
componentes = [a for celda in datos["actuaciones"] for a in celda.split("|")]
assert len(componentes) == len(set(componentes)), "Una actuación física aparece en más de un expediente."
assert datos["presupuesto_sin_iva_eur"].gt(0).all()
assert datos["fecha_licitacion"].notna().all()

# Escritura con saltos de línea LF para que la huella no dependa del sistema operativo
ruta_csv = SALIDA / "Licitaciones_Vivienda_Espana.csv"
datos.drop(columns="exclusion").to_csv(ruta_csv, index=False, date_format="%Y-%m-%d", lineterminator="\n")
auditoria.to_csv(SALIDA / "Auditoria_Seleccion_Expedientes.csv", index=False, date_format="%Y-%m-%d", lineterminator="\n")

huella = hashlib.sha256(ruta_csv.read_bytes()).hexdigest()
publicada = hashlib.sha256((RAIZ / "Licitaciones_Vivienda_Espana.csv").read_bytes()).hexdigest()
print("Registros de las fuentes:", len(fuentes))
print("Candidatos auditados:", len(auditoria))
print("Expedientes finales:", len(datos), datos["region"].value_counts().to_dict())
print("SHA-256 reconstruido:", huella)
print("Idéntico al CSV publicado:", huella == publicada)
