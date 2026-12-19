"""Interfaz privada sin servidor. Solo procesa selecciones explícitas."""
from pathlib import Path
from queue import Queue, Empty
import os
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

if __package__:
    from .library import Library, check_roots, available
    from . import platform_support as platform
else:
    from library import Library, check_roots, available
    import platform_support as platform


def summary(info):
    sizes = ', '.join(f'{ext or "sin extensión"} × {count} ({info["pesos"][ext]/2**20:.2f} MiB)'
                      for ext,count in sorted(info['extensiones'].items()))
    state = 'Pausa guardada' if info['pausa'] else 'Lote revisado'
    return (f"{state} · {info['archivos']} archivos ({info['bytes']/2**20:.2f} MiB) · "
            f"{info['duplicados']} duplicados · {info['errores']} errores u omisiones · {info['segundos']} s\n"
            f"{info['nuevas']} páginas nuevas · {info['audiovisuales']} audiovisuales · "
            f"{info['comprimidos']} comprimidos · {sizes}\n"
            f"Índice completo · {info['digitales']} PDF digitales, {info['escaneados']} escaneados, "
            f"{info['mixtos']} mixtos. {info['ocr']} páginas OCR, confianza media "
            f"{info.get('confianza','sin dato')} de 100. {info.get('vacía',0)} vacías y "
            f"{info.get('dudosa',0)} dudosas.\n"
            f"Índice y OCR {info['indice']/2**20:.2f} MiB · espacio libre inicial {info['libre']/2**30:.1f} GiB.")


def location(item):
    method=item['method']
    if method=='Audio':
        return f"Audio desde {item['label']}"
    if method in {'Bloque Word','Bloque Publisher','Diapositiva'}:
        return f"{method} {item['page']}"
    return f"PDF · página {item['page']} · {method}"


class Window:
    title='Biblioteca privada'
    ask='Términos en español o inglés'
    submit='Buscar'
    readonly=False

    def __init__(self, root, data):
        self.root, self.data = root,data
        self.events = Queue()
        self.stop = threading.Event()
        self.busy = False
        self.hits = []
        self.status = tk.StringVar(value='Elige cinco PDF para probar o una carpeta para indexar por lotes.')
        root.title('OpenCoach · '+self.title)
        root.geometry('940x720')
        root.minsize(680,540)
        root.protocol('WM_DELETE_WINDOW',self.close)
        shell = ttk.Frame(root,padding=22)
        shell.pack(fill='both',expand=True)
        ttk.Label(shell,text=self.title,font=('Segoe UI',19,'bold')).pack(anchor='w')
        ttk.Label(shell,text='Solo en este PC. Los documentos son material de consulta sin verificar. '
                  'Comprueba las cifras y tablas en la página original.',wraplength=630).pack(anchor='w',pady=8)
        controls = ttk.Frame(shell)
        controls.pack(fill='x')
        self.buttons = []
        self.controls(controls)
        self.status_box=ttk.Label(shell,textvariable=self.status,wraplength=620,foreground='#174F49')
        self.status_box.pack(anchor='w',pady=10)
        search = ttk.Frame(shell)
        search.pack(fill='x')
        ttk.Label(search,text=self.ask).pack(side='left')
        self.query = ttk.Entry(search,width=28)
        self.query.pack(side='left',fill='x',expand=True,padx=10)
        self.query.bind('<Return>',lambda _:self.find())
        self.button(search,self.submit,self.find)
        self.response(shell)
        self.rows = tk.Listbox(shell,height=6,selectmode='browse',exportselection=False,
                              font=('Segoe UI',11),activestyle='underline')
        self.rows.pack(fill='x',pady=10)
        self.rows.bind('<<ListboxSelect>>',lambda _: self.describe())
        self.details = tk.Text(shell,height=6,wrap='word',font=('Segoe UI',11),state='disabled')
        self.details.pack(fill='both',expand=True)
        actions=ttk.Frame(shell)
        actions.pack(fill='x',pady=8)
        self.button(actions,'Comprobar fuente',self.preview)
        self.actions(actions)
        root.after(100,self.tick)

    def controls(self,controls):
        self.button(controls,'Piloto de 5 PDF',lambda:self.choose(True))
        self.button(controls,'Indexar o reanudar carpeta',lambda:self.choose(False))
        self.button(controls,'Reintentar fallos',lambda:self.choose(False,True))
        ttk.Button(controls,text='Pausar',command=self.stop.set).pack(side='left')

    def actions(self,actions):
        self.button(actions,'Retirar del índice',self.remove)

    def response(self,shell):
        pass

    def button(self,parent,text,command):
        btn=ttk.Button(parent,text=text,command=command,padding=8)
        btn.pack(side='left',padx=(0,6))
        self.buttons.append(btn)

    def operate(self, action, done):
        if self.busy:
            return
        self.busy=True
        self.stop.clear()
        for button in self.buttons:
            button.state(['disabled'])
        self.status.set('Procesando en este equipo…')
        def task():
            try:
                with Library(self.data,readonly=self.readonly) as bank:
                    result=action(bank)
                self.events.put(('done',done,result))
            except Exception as error:
                text=str(error) if isinstance(error,ValueError) and not self.readonly else 'No se pudo completar. Comprueba permisos, espacio y lector.'
                self.events.put(('done',self.status.set,text))
        threading.Thread(target=task).start()

    def tick(self):
        try:
            while True:
                kind,fn,payload=self.events.get_nowait()
                if kind=='done':
                    self.busy=False
                    for button in self.buttons:
                        button.state(['!disabled'])
                fn(payload)
        except Empty:
            pass
        self.root.after(100,self.tick)

    def choose(self,pilot,retry=False):
        if not available():
            self.status.set('Instala el lector siguiendo docs/BIBLIOTECA.md.')
            return
        files=None
        if pilot:
            names=filedialog.askopenfilenames(filetypes=[('Documentos PDF','*.pdf')])
            if not names:
                return
            files=[Path(p) for p in names]
            if len(files)!=5:
                self.status.set('Selecciona exactamente cinco PDF en la misma carpeta.')
                return
            folder=files[0].parent
        else:
            name=filedialog.askdirectory(title='Carpeta local que quieres revisar, incluidas subcarpetas')
            if not name:
                return
            folder=Path(name)
        try:
            check_roots(folder,self.data)
        except (ValueError,OSError):
            self.status.set('Elige una carpeta física fuera del proyecto y separada del índice.')
            return
        if not pilot and not messagebox.askokcancel('Revisar carpeta',
                'Se leerán los archivos y subcarpetas. Se retirarán del índice las referencias a originales ausentes de esta carpeta. ¿Empezar?'):
            return
        self.clear()
        def progress(event):
            msg=event['archivo']
            if 'pagina' in event:
                msg+=f" · página {event['pagina']}/{event['total']} · {event['metodo']}"
            else:
                msg=f"Archivo {event['numero']} · {msg}"
            self.events.put(('progress',self.status.set,msg))
        def process(bank):
            if retry:
                bank.retry_errors()
            return summary(bank.index(folder,files,self.stop,progress))
        self.operate(process,self.status.set)

    def clear(self):
        self.hits=[]
        self.rows.delete(0,'end')
        self.describe()

    def find(self):
        text=self.query.get().strip()
        if not text or self.busy:
            return
        self.clear()
        def present(hits):
            self.hits=hits
            self.status.set(f'{len(hits)} coincidencias visibles · máximo cinco. Confirma la página antes de citar.')
            for item in hits:
                self.rows.insert('end',f"{Path(item['origin']).name} · {location(item)}")
            if hits:
                self.rows.selection_set(0)
                self.describe()
        self.operate(lambda bank:bank.search(text),present)

    def selected(self):
        if self.rows.curselection():
            return self.hits[self.rows.curselection()[0]]
        return None

    def describe(self):
        item=self.selected()
        self.details.configure(state='normal')
        self.details.delete('1.0','end')
        if item:
            info=f"{item['origin']} · {location(item)} · etiqueta {item['label'] or 'sin etiqueta'}\n"
            if item['method'] in ('OCR','dudosa','vacía'):
                info+=f"Confianza OCR {item['quality']}/100 · comprueba el original visualmente.\n"
            self.details.insert('end',info+item['fragment']+f"\n{item['version']}\nSHA-256 {item['sha']}")
        self.details.configure(state='disabled')

    def preview(self):
        item=self.selected()
        if not item:
            return
        def show(result):
            self.status.set('Huella del original comprobada. Revisa la fuente antes de citar.')
            popup=tk.Toplevel(self.root)
            popup.title(f"{location(item)} · Solo lectura")
            if 'img' not in result:
                view=tk.Text(popup,wrap='word')
                view.insert('1.0',result['text'])
                view.configure(state='disabled')
                view.pack(fill='both',expand=True)
                return
            canvas=tk.Canvas(popup,width=740,height=600)
            popup.image=tk.PhotoImage(data=result['img'])
            canvas.create_image(0,0,anchor='nw',image=popup.image)
            canvas.configure(scrollregion=canvas.bbox('all'))
            for axis,side,fill in [('x','bottom','x'),('y','right','y')]:
                bar=ttk.Scrollbar(popup,orient='horizontal' if axis=='x' else 'vertical',
                                  command=getattr(canvas,axis+'view'))
                bar.pack(side=side,fill=fill)
                canvas.configure(**{axis+'scrollcommand':bar.set})
            canvas.pack(fill='both',expand=True)
        self.operate(lambda bank:bank.preview(item),show)

    def remove(self):
        item=self.selected()
        if item and messagebox.askyesno('Retirar del índice',
                '¿Retirar esta versión, sus duplicados y el texto OCR del índice? El original se conserva. Una nueva indexación podrá añadirla otra vez.'):
            self.clear()
            self.operate(lambda bank:bank.remove(item['sha']),lambda _:self.status.set('Versión retirada del índice.'))

    def close(self):
        if self.busy:
            self.stop.set()
            self.status.set('Pausando. Cierra la ventana al terminar el lote actual.')
        else:
            self.root.destroy()


def run():
    root=tk.Tk()
    Window(root,platform.data_dir('OpenCoach','Indice'))
    root.mainloop()
