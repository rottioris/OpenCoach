"""Interfaz local de revisión. El único enlace procedente de registros usa un PMID validado."""
from datetime import datetime
from queue import Empty, Queue
from threading import Thread
from urllib.parse import urlencode
import sqlite3
import time
import webbrowser

if __package__:
    from . import science as s
else:
    import science as s


def link(record):
    return "https://pubmed.ncbi.nlm.nih.gov/"+s.pmid(record["pmid"])+"/"


def describe(record):
    checked = datetime.fromtimestamp(record["checked"]).strftime("%Y-%m-%d %H:%M")
    return "\n".join([
        record["title"], record["authors"]+" · "+record["year"],
        f"PMID {record['pmid'] or '—'}   DOI {record['doi'] or '—'}",
        "Metadatos · "+", ".join(record["sources"])+" · "+checked,
        "Consulta · "+", ".join(record["topics"]), record["alerts"]
    ])


def worker(path, topic, messages):
    db = None
    try:
        db = s.initialize(sqlite3.connect(path))
        issues = s.search(db,topic)
        messages.put(" ".join(issues) or "Bandeja al día. Consultas en caché durante 24 h.")
    except Exception:
        messages.put("No se pudo actualizar. Revisa espacio y conexión.")
    finally:
        if db:
            db.close()


def panel(root, path):
    import tkinter as tk
    from tkinter import ttk
    from tkinter.scrolledtext import ScrolledText

    path.parent.mkdir(parents=True,exist_ok=True)
    db = s.initialize(sqlite3.connect(path))
    root.title("OpenCoach · Revisión científica")
    root.geometry("1060x760")
    root.columnconfigure(0, weight=1)
    root.rowconfigure(4, weight=1)
    result = Queue()
    weekly = s.setting(db,"weekly")
    topic = tk.StringVar(root,weekly or next(iter(s.TOPICS)))
    query = tk.StringVar(root)
    status = tk.StringVar(root,"Consulta manual. La bandeja no modifica planes.")
    auto = tk.BooleanVar(root,bool(weekly))
    rows = {}
    selected = None
    bar = ttk.Frame(root,padding=10)
    bar.grid(row=0,column=0,sticky="ew")
    choice = ttk.Combobox(bar,textvariable=topic,values=list(s.TOPICS),state="readonly",width=38)
    choice.pack(side="left")

    def update(*args):
        query.set("Se enviará solo el tema público a PubMed y Europe PMC · "+s.TOPICS[topic.get()])
        auto.set(s.setting(db,"weekly")==topic.get())

    def schedule():
        s.schedule(db,topic.get() if auto.get() else "")
        status.set("Revisión semanal al abrir para "+topic.get() if auto.get() else "Revisión semanal desactivada.")
        show_schedule()

    def show_schedule():
        title=s.setting(db,"weekly") or "desactivada"
        reminder.configure(text="Revisión semanal al abrir · "+title)

    def reload():
        rows.clear()
        rows.update({str(row["id"]):row for row in s.inbox(db)})
        for key, row in rows.items():
            values=(row["year"],row["title"])
            if tree.exists(key):
                tree.item(key,values=values)
            else:
                tree.insert("","end",iid=key,values=values)
        if selected:
            details(rows[selected])
        count.configure(text=f"{len(rows)} referencias · selecciona una para evaluar sus límites")

    def receive():
        try:
            status.set(result.get_nowait())
        except Empty:
            root.after(100,receive)
            return
        reload()
        search.configure(state="normal")
        choice.configure(state="readonly")

    def request():
        status.set("Buscando en los dos índices. Puedes revisar los resultados anteriores.")
        search.configure(state="disabled")
        choice.configure(state="disabled")
        Thread(target=worker,args=(path,topic.get(),result),daemon=True).start()
        root.after(100,receive)

    def details(row):
        info.configure(state="normal")
        info.delete("1.0","end")
        info.insert("1.0",describe(row))
        info.configure(state="disabled")

    def select(event):
        nonlocal selected
        if not tree.selection():
            return
        selected=tree.selection()[0]
        row=rows[selected]
        details(row)
        for field,value in fields.items():
            value.set(row["review"].get(field,""))
        save.configure(state="normal")
        open_paper.configure(state="normal" if row["pmid"] else "disabled")

    def save_review():
        values={field:value.get() for field,value in fields.items()}
        if any(len(v)>1000 for v in values.values()):
            status.set("Máximo de 1000 caracteres por campo.")
            return
        try:
            s.review(db,int(selected),values)
            reload()
            status.set("Ficha guardada en este equipo. No cambia prescripciones.")
        except sqlite3.Error:
            status.set("No se guardó. Comprueba que haya espacio.")

    choice.bind("<<ComboboxSelected>>",update)
    search=ttk.Button(bar,text="Consultar ahora",command=request)
    search.pack(side="left",padx=8)
    ttk.Checkbutton(bar,text="Actualizar este tema cada semana al abrir",
                    variable=auto,command=schedule).pack(side="left")
    ttk.Label(root,textvariable=query,padding=5).grid(row=1,column=0,sticky="w")
    reminder=ttk.Label(root,padding=5)
    reminder.grid(row=2,column=0,sticky="w")
    count=ttk.Label(root,padding=5)
    count.grid(row=3,column=0,sticky="w")
    body=ttk.PanedWindow(root,orient="horizontal")
    body.grid(row=4,column=0,sticky="nsew",padx=10)
    left=ttk.Frame(body)
    right=ttk.Frame(body)
    body.add(left,weight=2)
    body.add(right,weight=3)
    tree=ttk.Treeview(left,columns=("year","title"),show="headings",selectmode="browse")
    tree.heading("year",text="Año")
    tree.column("year",width=55,stretch=False)
    tree.heading("title",text="Título")
    tree.column("title",width=290)
    scroll=ttk.Scrollbar(left,orient="vertical",command=tree.yview)
    scroll.pack(side="right",fill="y")
    tree.configure(yscrollcommand=scroll.set)
    tree.pack(fill="both",expand=True)
    tree.bind("<<TreeviewSelect>>",select)
    right.columnconfigure(1,weight=1)
    right.rowconfigure(0,weight=1)
    info=ScrolledText(right,height=6,width=46,wrap="word",state="disabled")
    info.grid(column=0,row=0,columnspan=2,sticky="nsew")
    ttk.Label(right,text="Anota solo evidencia pública. Guarda antes de cambiar la selección.",
              padding=5).grid(row=1,column=0,columnspan=2,sticky="w")
    fields={key:tk.StringVar(root) for key in s.FIELDS}
    for i,(field,value) in enumerate(fields.items(),2):
        ttk.Label(right,text=field,padding=4).grid(row=i,column=0,sticky="w")
        ttk.Entry(right,textvariable=value).grid(row=i,column=1,sticky="ew")
    open_paper=ttk.Button(right,text="Abrir en PubMed",state="disabled",
                          command=lambda:webbrowser.open(link(rows[selected])))
    open_paper.grid(row=12,column=0,pady=8)
    save=ttk.Button(right,text="Guardar revisión local",state="disabled",command=save_review)
    save.grid(row=12,column=1,pady=8)
    ttk.Label(root,textvariable=status,padding=6,wraplength=950).grid(row=5,column=0,sticky="w")
    links=ttk.Frame(root,padding=8)
    links.grid(row=6,column=0,sticky="ew")
    ttk.Button(links,text="Aviso y derechos de NCBI",
               command=lambda:webbrowser.open("https://www.ncbi.nlm.nih.gov/About/disclaimer.html")).pack(side="left")
    ttk.Button(links,text="PEDro · búsqueda manual",
               command=lambda:webbrowser.open("https://pedro.org.au/spanish/")).pack(side="left",padx=8)
    ttk.Button(links,text="Buscar tema en Google Scholar",command=lambda:webbrowser.open(
        "https://scholar.google.com/scholar?"+urlencode({"q":s.TOPICS[topic.get()]}))).pack(side="left")
    update()
    show_schedule()
    reload()
    if s.due(db,int(time.time())):
        request()
    return db


def main(path):
    import tkinter as tk
    root=tk.Tk()
    db=panel(root,path)
    try:
        root.mainloop()
    finally:
        db.close()
