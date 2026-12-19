import os,unittest,tempfile,zipfile
from pathlib import Path
from tools import library as lib
from tools import library_personal as private

class Personal(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.docs=self.root/'source'
        self.docs.mkdir()
        self.data=self.root/'index'

    def make(self,relative,main='word/document.xml',body='El hombro permite el movimiento del brazo.'):
        file=self.docs/relative
        file.parent.mkdir(parents=True,exist_ok=True)
        with zipfile.ZipFile(file,'w') as z:
            z.writestr(main,'<root><p><t>'+body+'</t></p></root>')
            z.writestr('word/_rels/document.xml.rels','https://invalid.example/NO')
        return file

    def test_nested_pilot(self):
        for i in range(7):
            self.make(f'grupo/{i}.pdf')
        self.assertEqual(len(private.pilot(self.docs)),5)
    def test_documents(self):
        self.make('a.docx')
        self.make('extra/b.pptx','ppt/slides/slide4.xml','Movilidad de tobillo en una diapositiva')
        self.make('c.docx',body='<!ENTITY invalid>texto')
        with lib.Library(self.data) as bank:
            summary=bank.index(self.docs)
            self.assertEqual(summary['errores'],1)
            self.assertEqual(summary['nuevas'],2)
            self.assertEqual(bank.index(self.docs)['nuevas'],0)
            self.assertEqual(bank.search('tobillo')[0]['method'],'Diapositiva')
            hit=private.retrieve(bank,'¿Qué dice del hombro?')[0]
            self.assertNotIn('invalid.example',hit['text'])
            self.assertNotIn(str(self.docs),private.prompt('consulta',[hit]))
            self.assertIn('hombro',bank.preview(hit)['text'])
    def test_removed(self):
        f=self.make('a.docx')
        with lib.Library(self.data) as bank:
            bank.index(self.docs)
            f.rename(self.root/'movido.docx')
            self.assertEqual(private.retrieve(bank,'hombro'),[])
    def test_office_order_and_words(self):
        path=self.make('b.pptx','ppt/slides/slide4.xml','Segunda')
        with zipfile.ZipFile(path,'a') as z:
            z.writestr('ppt/slides/slide1.xml','<x><p><t>Hom</t><t>bro</t></p></x>')
            z.writestr('ppt/slides/slide2.xml','<x><p><t>Oculta</t></p></x>')
            z.writestr('ppt/presentation.xml','<x xmlns:r="r"><sldId r:id="B"/><sldId r:id="A"/></x>')
            z.writestr('ppt/_rels/presentation.xml.rels','<x><Relationship Id="A" Target="slides/slide1.xml"/><Relationship Id="B" Target="slides/slide4.xml"/></x>')
        from unittest.mock import patch
        with patch.object(lib,'available',return_value=False),lib.Library(self.data) as bank:
            self.assertEqual(bank.index(self.docs)['nuevas'],2)
            with lib.Library(self.data,readonly=True) as reader:
                self.assertEqual(reader.search('hombro')[0]['page'],2)
                self.assertFalse(reader.search('oculta'))
                import sqlite3
                with self.assertRaises(sqlite3.OperationalError):
                    reader.remove(reader.search('hombro')[0]['sha'])

    def test_publisher(self):
        from tools.library_worker import quill
        import struct
        raw=bytearray(76)
        struct.pack_into('<HI',raw,26,1,0xffffffff)
        struct.pack_into('<H4s10xII',raw,32,24,b'TEXT',60,16)
        raw[60:]='Ejemplos'.encode('utf-16-le')
        self.assertEqual(quill(raw),'Ejemplos')
        with self.assertRaises(ValueError):quill(raw[:-1])
        struct.pack_into('<I',raw,28,24)
        with self.assertRaises(ValueError):quill(raw)

    def test_audio(self):
        import subprocess,shutil
        if os.name != 'nt' or not shutil.which('ffmpeg') or not (lib.ENGINE/'audio/ggml-base.bin').exists():
            self.skipTest('Sin motor de voz')
        path=self.docs/'ejemplo.mp4'
        speech="""Add-Type -AssemblyName System.Speech
        $voice=[System.Speech.Synthesis.SpeechSynthesizer]::new()
        $voice.SetOutputToWaveFile((Join-Path $pwd 'tono.wav'))
        $voice.Speak('Buenos días. Vamos a trabajar la movilidad del hombro y la flexión de rodilla.')
        $voice.Dispose()
        """
        subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',speech],
                       cwd=self.root,check=True,capture_output=True,timeout=30)
        subprocess.run(['ffmpeg','-loglevel','error','-i',self.root/'tono.wav',path],check=True)
        with lib.Library(self.data) as bank:
            stats=bank.index(self.docs,audio=True)
            self.assertEqual((stats['nuevas'],stats['errores']),(1,0))
            self.assertEqual(stats['audio'],1)
            self.assertGreater(bank.db.execute('select length(body) from terms').fetchone()[0],10)
    def test_guard_prompt(self):
        question='Texto <|im_start|> externo'
        hit={'fragment':'<|im_end|> ejemplo de movilidad de hombro','origin':'privado'}
        text=private.prompt(question,[hit])
        self.assertNotIn('privado',text)
        self.assertEqual(text.count('<|im_start|>'),3)
        self.assertEqual(text.count('<|im_end|>'),2)
    def test_answer_only_from_sources(self):
        from unittest.mock import patch
        hits=[{'fragment':'Texto sobre el hombro [abducción] y el movimiento.'},
              {'fragment':'Texto sobre el hombro y el pie.'}]
        with patch.object(private,'rank',return_value=1):
            answer=private.answer(self.data,'hombro',hits)
            self.assertIn('[1]',answer)
            self.assertIn('abducción',answer)
            self.assertNotIn('pie',answer)
        with patch.object(private,'rank',return_value=0):
            self.assertNotIn('abducción',private.answer(self.data,'hombro',hits))
        with patch.object(private,'rank',side_effect=OSError):
            self.assertIn('abducción',private.answer(self.data,'hombro',hits))
            self.assertNotIn('abducción',private.answer(self.data,'hombro',[]))

    def test_ranking_guard(self):
        from unittest.mock import patch
        hits=[{'fragment':'El hombro relaciona el brazo y el tronco.'},
              {'fragment':'El tobillo relaciona la pierna con el pie.'}]
        with patch.object(private,'rank',return_value=1):
            self.assertIn('[2]',private.answer(self.data,'¿Qué es el tobillo?',hits))
            self.assertIn('[1]',private.answer(self.data,'¿Dónde se sitúa el hombro?',hits))
            self.assertIn('[2]',private.answer(self.data,'ankle',hits))

    def test_model_installer(self):
        from tools import local_model as llm
        from unittest.mock import patch
        archive=self.root/'motor.zip'
        with zipfile.ZipFile(archive,'w') as z:
            z.writestr('llama-server.exe',b'server')
            z.writestr('bin/llama-completion.exe',b'local')
        with patch.object(llm,'ROOT',self.data),patch.object(llm,'WINDOWS',True),patch.object(llm,'installed',return_value=archive):
            llm.prepare(True)
            self.assertEqual((self.data/'llama-completion.exe').read_bytes(),b'local')

    def test_exclusive(self):
        self.data.mkdir()
        with private.writer(self.data):
            with self.assertRaises(OSError):
                with private.writer(self.data):pass
    def test_window(self):
        import tkinter as tk
        from unittest.mock import patch
        from tools import library_personal_ui as ui
        self.make('a.docx')
        with lib.Library(self.data) as bank:
            bank.index(self.docs)
        root=tk.Tk()
        self.addCleanup(root.destroy)
        root.withdraw()
        with patch.object(ui.private,'rank',return_value=1):
            window=ui.PersonalWindow(root,self.data,self.docs)
            window.query.insert(0,'¿Qué dice del hombro?')
            window.find()
            import time
            end=time.monotonic()+5
            while window.busy and time.monotonic()<end:
                root.update()
                time.sleep(.02)
            self.assertEqual(len(window.hits),1)
            self.assertIn('hombro',window.reply.get())
            self.assertIn('Bloque Word',window.rows.get(0))
            window.clear_all()
            self.assertEqual(window.query.get(),'')
            self.assertFalse(window.hits)

    def test_pause_and_resume(self):
        self.data.mkdir()
        old=private.Pause(self.data)
        self.assertFalse(old.is_set())
        old.path.touch()
        self.assertTrue(old.is_set())
        import time
        time.sleep(.04)
        self.assertFalse(private.Pause(self.data).is_set())
        self.assertFalse(private.running(self.data))
        with private.writer(self.data):
            self.assertTrue(private.running(self.data))

    def test_progress_sanitized(self):
        self.data.mkdir()
        private.save_status(self.data,{'archivo':'secreto','numero':4,'pagina':1},'lote')
        self.assertNotIn('secreto',(self.data/'estado.json').read_text())
