"""Interfaz local. Solo el lote separado abre SQLite con permiso de escritura."""
from pathlib import Path
import json
import tkinter as tk
from tkinter import ttk

if __package__:
    from . import library_personal as private
    from .library_ui import Window,location
else:
    import library_personal as private
    from library_ui import Window,location


class PersonalWindow(Window):
    title='Mi Coach privado'
    ask='Pregunta a mi biblioteca'
    submit='Consultar'
    readonly=True

    def __init__(self,root,data,folder):
        self.folder=folder
        self.reply=tk.StringVar(root)
        self.progress=tk.StringVar(root)
        super().__init__(root,data)
        self.status.set('Escribe una pregunta o términos concretos. Pulsa Intro para buscar.')
        self.query.focus_set()
        self.refresh()

    def controls(self,controls):
        self.button(controls,'Pausar lote',self.pause)
        self.button(controls,'Reanudar o actualizar',lambda:self.resume(False))
        self.button(controls,'Reintentar fallos',lambda:self.resume(True))
        ttk.Label(controls.master,textvariable=self.progress,wraplength=650).pack(anchor='w',pady=(8,0))

    def actions(self,actions):
        self.button(actions,'Limpiar consulta',self.clear_all)
        ttk.Label(actions,text='Sin nube · Cerrar la ventana deja el lote en marcha.',wraplength=290).pack(side='right')

    def response(self,shell):
        ttk.Label(shell,textvariable=self.reply,wraplength=630,justify='left',
                  font=('Segoe UI',11)).pack(anchor='w',pady=(8,0))

    def refresh(self):
        try:
            state=json.loads((self.data/'estado.json').read_text('ascii'))
            phase=state['fase']
            active=private.running(self.data)
            if not active and phase in {'piloto','lote'}:
                phase='interrumpido, puedes reanudar'
            position=state.get('numero',state.get('archivos',0))
            detail=f" · parte {state['pagina']}/{state['total']}" if 'pagina' in state else ''
            if 'errores' in state:
                detail+=f" · {state['errores']} errores"
            self.progress.set(f'Estado del índice · {phase} · archivo {position}{detail}')
        except (ValueError,OSError,KeyError):
            self.progress.set('Esperando al índice local.')
        self.root.after(2500,self.refresh)

    def pause(self):
        if private.running(self.data):
            (self.data/'pausa').touch()
            self.status.set('Pausa solicitada. Puede tardar hasta terminar el fragmento en curso.')
        else:
            self.status.set('El lote ya está detenido.')

    def resume(self,retry):
        if private.running(self.data):
            self.status.set('Hay un lote activo. Puedes seguir consultando.')
            return
        private.start(retry)
        self.status.set('Iniciando lote. Se conservan las páginas procesadas.')

    def clear_all(self):
        self.query.delete(0,'end')
        self.clear()
        self.reply.set('')
        self.status.set('Consulta limpia.')
        for window in self.root.winfo_children():
            if isinstance(window,tk.Toplevel):
                window.destroy()

    def find(self):
        text=self.query.get().strip()
        if self.busy or not text:
            return
        self.clear()
        self.reply.set('')
        def ask(bank):
            hits=private.retrieve(bank,text,self.folder)
            return hits,private.answer(self.data,text,hits)
        def present(result):
            self.hits,message=result
            self.reply.set(message)
            self.status.set(f'{len(self.hits)} coincidencias · Selecciona una para comprobarla. '
                            'Los extractos pueden contener errores. Sin diagnóstico ni prescripción.')
            for i,item in enumerate(self.hits,1):
                self.rows.insert('end',f"[{i}] {location(item)} · {Path(item['origin']).name}")
            if self.hits:
                self.rows.selection_set(0)
                self.describe()
        self.operate(ask,present)

    def close(self):
        if self.busy:
            self.status.set('Espera a que termine la consulta y vuelve a cerrar.')
        else:
            self.root.destroy()


def show(data,folder):
    root=tk.Tk()
    PersonalWindow(root,data,folder)
    root.mainloop()
