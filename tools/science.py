"""Bandeja científica independiente. Ningún acceso a perfiles, planes o libros."""
import json
import os
import re
import sqlite3
import time
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, build_opener
from xml.etree import ElementTree as ET

TOPICS = {
    "Fuerza y movilidad en adultos": "resistance training AND mobility AND adults",
    "Codo y estimación angular": "elbow flexion AND motion analysis",
    "Rodilla · manejo conservador": "patellofemoral pain AND exercise therapy",
    "Rodilla · posoperatorio": "anterior cruciate ligament reconstruction AND rehabilitation",
    "Hombro · tratamiento no quirúrgico": "rotator cuff tendinopathy AND exercise therapy",
    "Fisiología del ejercicio": "exercise physiology AND resistance training",
}
FIELDS = ("Población", "Contexto", "Intervención", "Comparación", "Resultados",
          "Limitaciones", "Contraindicaciones", "Aplicabilidad", "Decisión")
NCBI = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
EPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest/search?"
DAY = 86400
LIMIT = 10


def initialize(db):
    db.row_factory = sqlite3.Row
    db.executescript("""
        CREATE TABLE IF NOT EXISTS articles(
          id INTEGER PRIMARY KEY, pmid TEXT, doi TEXT, title_key TEXT,
          data TEXT NOT NULL, review TEXT NOT NULL DEFAULT '{}');
        CREATE UNIQUE INDEX IF NOT EXISTS pid ON articles(pmid) WHERE pmid!='';
        CREATE UNIQUE INDEX IF NOT EXISTS doi ON articles(doi) WHERE doi!='';
        CREATE TABLE IF NOT EXISTS queries(
          source TEXT, topic TEXT, last INTEGER, PRIMARY KEY(source,topic));
        CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT);
    """)
    return db


def setting(db, key, value=None):
    if value is not None:
        db.execute("INSERT OR REPLACE INTO settings VALUES (?,?)", (key, str(value)))
    row = db.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
    return row[0] if row else ""


def schedule(db, topic):
    if topic and topic not in TOPICS:
        raise ValueError("Selecciona un tema disponible.")
    with db:
        setting(db, "weekly", topic)


def due(db, now):
    topic = setting(db, "weekly")
    if topic in TOPICS:
        last = db.execute("SELECT max(last) FROM queries WHERE topic=?", (topic,)).fetchone()[0]
        if last is None or now-last >= 7*DAY:
            return topic


def clean(value, maximum=512):
    if not value:
        return ""
    if not isinstance(value, str):
        raise ValueError("Campo inválido")
    return " ".join(value.split())[:maximum]


def pmid(value):
    if value and not re.fullmatch(r"[1-9][0-9]{0,11}", str(value)):
        raise ValueError("PMID inválido")
    return str(value or "")


def alerts(kind):
    kind = kind.casefold()
    if "retract" in kind:
        return "Retracción o aviso de retracción"
    if "erratum" in kind or "correct" in kind:
        return "Corrección o aviso de corrección"
    if "concern" in kind:
        return "Expresión de preocupación"
    return ""


def article(source, title, year, authors, uid, doi, kinds):
    title = clean(title, 1000)
    year = clean(year, 4)
    uid = pmid(uid)
    doi = clean(doi).casefold().removeprefix("https://doi.org/")
    if not re.fullmatch(r"10\.[0-9]{4,9}/\S+", doi):
        doi = ""
    if not title or not (uid or doi or re.fullmatch(r"[0-9]{4}", year)):
        raise ValueError("Referencia incompleta")
    notes = set()
    for kind, ref in kinds:
        label = alerts(clean(kind))
        if label:
            notes.add(label + (" · PMID "+pmid(ref) if ref else ""))
    return dict(title=title, year=year, authors=clean(authors), pmid=uid, doi=doi,
                sources=[source], alerts=sorted(notes))


def europe(record):
    kinds = [(kind, "") for kind in record.get("pubTypeList", {}).get("pubType", [])]
    for correction in record.get("commentCorrectionList", {}).get("commentCorrection", []):
        kinds.append((correction.get("type", ""), ""))
    return article("Europe PMC", record.get("title"), record.get("pubYear"),
                   record.get("authorString"), record.get("pmid"), record.get("doi"), kinds)


def pubmed(raw):
    # Se acepta la cabecera DTD externa habitual. ElementTree no la descarga.
    xml = raw.decode("utf8")
    if "<!ENTITY" in xml.upper() or "\0" in xml:
        raise ValueError("XML no permitido")
    root = ET.fromstring(xml)
    if root.tag != "PubmedArticleSet":
        raise ValueError("Respuesta inesperada")
    rows = []
    for item in root.findall("PubmedArticle"):
        title = item.find(".//ArticleTitle")
        if title is None:
            continue
        kinds = [(x.text, "") for x in item.findall(".//PublicationType")]
        kinds.extend((x.get("RefType", ""), x.findtext("PMID"))
                     for x in item.findall(".//CommentsCorrections"))
        authors = ", ".join(clean(a.text) for a in item.findall(".//Author/LastName")[:6])
        year = item.findtext(".//PubDate/Year") or item.findtext(".//PubDate/MedlineDate")
        rows.append(article("PubMed", "".join(title.itertext()), year, authors,
                            item.findtext("MedlineCitation/PMID"),
                            item.findtext(".//ArticleId[@IdType='doi']"), kinds))
    return rows


def store(db, data, topic, now):
    key = re.sub(r"\W", "", data["title"].casefold())+"|"+data["year"]
    hits = db.execute("""SELECT * FROM articles WHERE
        (pmid!='' AND pmid=?) OR (doi!='' AND doi=?) OR
        (title_key=? AND (?='' OR pmid='') AND (?='' OR doi=''))""",
        (data["pmid"],data["doi"],key,data["pmid"],data["doi"])).fetchall()
    if len(hits)>1:
        raise ValueError("Coincidencia ambigua")
    old = json.loads(hits[0]["data"]) if hits else {}
    for field in ("pmid","doi"):
        if old.get(field) and data[field] and old[field] != data[field]:
            raise ValueError("Conflicto bibliográfico")
    merged = {**old, **{k:v for k,v in data.items() if v or k not in old}}
    merged["topics"] = sorted(set(old.get("topics", [])) | {topic})
    merged["checked"] = now
    for field in ("sources","alerts"):
        merged[field] = sorted(set(old.get(field, [])) | set(data[field]))
    args = merged["pmid"],merged["doi"],json.dumps(merged)
    if hits:
        db.execute("UPDATE articles SET pmid=?, doi=?, data=? WHERE id=?", (*args,hits[0]["id"]))
    else:
        db.execute("INSERT INTO articles (pmid,doi,data,title_key) VALUES (?,?,?,?)", (*args,key))


def inbox(db):
    items = db.execute("SELECT * FROM articles ORDER BY id DESC")
    result = []
    for x in items:
        data = json.loads(x["data"])
        data["alerts"] = " · ".join(data["alerts"]) or "Estado de correcciones y retractaciones sin confirmar"
        result.append(dict(data, id=x["id"], review=json.loads(x["review"])))
    return result


def review(db, row_id, values):
    fields = {k:clean(v,1000) for k,v in values.items() if k in FIELDS}
    with db:
        db.execute("UPDATE articles SET review=? WHERE id=?", (json.dumps(fields),row_id))


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def fetch(url):
    time.sleep(.5)
    with build_opener(NoRedirect).open(url, timeout=15) as response:
        body = response.read(2_000_001)
    if len(body)>2_000_000:
        raise ValueError("Respuesta demasiado grande")
    return body


def ncbi_query(query, get):
    params = dict(db="pubmed", retmode="json", term=query, retmax=LIMIT, tool="OpenCoach")
    found = json.loads(get(NCBI+"esearch.fcgi?"+urlencode(params)))
    ids = [pmid(v) for v in found["esearchresult"]["idlist"][:LIMIT]]
    if not ids:
        return []
    params = dict(db="pubmed", retmode="xml", id=",".join(ids), tool="OpenCoach")
    return [r for r in pubmed(get(NCBI+"efetch.fcgi?"+urlencode(params))) if r["pmid"] in ids]


def europe_query(query, get):
    params = dict(query=f"SRC:MED AND ({query})", format="json", resultType="core", pageSize=LIMIT)
    result = json.loads(get(EPMC+urlencode(params)))["resultList"]
    return [europe(item) for item in result["result"][:LIMIT]]


def retry_time(header, now):
    try:
        return now+max(60,int(header))
    except ValueError:
        try:
            return max(now+60,int(parsedate_to_datetime(header).timestamp()))
        except (ValueError,TypeError,OverflowError):
            return now+300


def search(db, topic, get=fetch, now=None):
    if topic not in TOPICS:
        raise ValueError("Elige una consulta pública")
    now = int(time.time()) if now is None else now
    messages = []
    for name, query in [("PubMed", ncbi_query), ("Europe PMC", europe_query)]:
        if int(setting(db,name) or 0)>now:
            messages.append(f"{name} en espera tras límite de solicitudes.")
            continue
        if db.execute("SELECT 1 FROM queries WHERE source=? AND topic=? AND last>?",
                      (name,topic,now-DAY)).fetchone():
            continue
        try:
            rows = query(TOPICS[topic], get)
            with db:
                for row in rows:
                    store(db,row,topic,now)
                db.execute("INSERT OR REPLACE INTO queries VALUES (?,?,?)",(name,topic,now))
        except HTTPError as error:
            error.close()
            messages.append(f"{name} HTTP {error.code}. Conservamos la bandeja.")
            if error.code == 429:
                with db:
                    setting(db,name,retry_time((error.headers or {}).get("Retry-After",""),now))
        except (ValueError, OSError, ET.ParseError, KeyError, TypeError, AttributeError, RecursionError):
            messages.append(f"{name} no disponible o respuesta inválida. Reintenta más tarde.")
    return messages


if __name__=="__main__":
    if __package__:
        from .science_ui import main
        from . import platform_support as platform
    else:
        from science_ui import main
        import platform_support as platform
    main(platform.data_dir("OpenCoach", "Evidencia", "publica.sqlite"))
