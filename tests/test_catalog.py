"""Offline tests with the public Pokeldn interfaces mocked."""
import importlib.util
import sys
import types
import unittest
from unittest.mock import patch
from pathlib import Path
from dataclasses import dataclass

def load_workshop():
    package = types.ModuleType('pokeldn')
    package.__path__ = []
    pokemon = types.ModuleType('pokeldn.pokemon')
    pokemon.SERVICE = types.SimpleNamespace()
    pokemon.BuilderError = type('BuilderError', (Exception,), {})
    plugins = types.ModuleType('pokeldn.plugins')
    plugins.library_folder = lambda _: None
    app = types.ModuleType('pokeldn.app')
    app.bank = types.SimpleNamespace()
    modules = {'pokeldn':package,'pokeldn.pokemon':pokemon,
               'pokeldn.plugins':plugins,'pokeldn.app':app}
    with patch.dict(sys.modules, modules):
        spec = importlib.util.spec_from_file_location('workshop_test', Path(__file__).resolve().parents[1] / 'workshop.py')
        workshop = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(workshop)
    return workshop

w = load_workshop()

class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.rows = [{'id':448,'name':'Lucario'}, {'id':447,'name':'Riolu'},
                     {'id':133,'name':'Eevee'}, {'id':196,'name':'Espeon'}]

    def test_exact_name(self):
        self.assertEqual(w.choose_catalog('lucario',self.rows, chooser=lambda *a: self.fail('unexpected popup')),448)

    def test_german_alias(self):
        self.assertEqual(w.choose_catalog('Evoli',self.rows,w.SPECIES),133)

    def test_id(self):
        self.assertEqual(w.choose_catalog('447',self.rows),447)

    def test_invalid_id(self):
        with self.assertRaises(ValueError):
            w.choose_catalog('999',self.rows)

    def test_fragment_requires_choice(self):
        def choose(title, text, options):
            self.assertIn('1 Treffer',text)
            self.assertEqual(len(options),2)
            return 0
        self.assertEqual(w.choose_catalog('luc',self.rows,chooser=choose),448)

    def test_alias_fragment(self):
        self.assertEqual(w.choose_catalog('evol',self.rows,w.SPECIES,chooser=lambda *a:0),133)

    def test_only_supported_ids(self):
        self.assertEqual(w.catalog_matches('Zac',self.rows,w.SPECIES),[])

    def test_no_match(self):
        with self.assertRaises(ValueError):
            w.choose_catalog('missing',self.rows)

    def test_exact_mode(self):
        with self.assertRaises(ValueError):
            w.choose_catalog('luc',self.rows,mode='exact')

    def test_cancel(self):
        with self.assertRaises(w.SearchCancelled):
            w.choose_catalog('luc',self.rows,chooser=lambda *a:1)

    def test_dismiss(self):
        with self.assertRaises(w.SearchCancelled):
            w.choose_catalog('luc',self.rows,chooser=lambda *a:None)

    def test_pagination(self):
        rows=[{'id':i,'name':f'Item {i:02}'} for i in range(1,14)]
        replies=iter((5,5,0))
        def choose(title,text,options):
            self.assertTrue(2<=len(options)<=8)
            return next(replies)
        # Page 1 next -> page 2 previous -> page 1 first.
        self.assertEqual(w.choose_catalog('Item',rows,chooser=choose),1)

    def test_duplicate_rows(self):
        rows=self.rows+[{'id':448,'name':'Lucario'}]
        self.assertEqual(len(w.catalog_matches('luc',rows)),1)

    def test_item_catalog(self):
        rows=[{'id':268,'name':'Expert Belt'},{'id':234,'name':'Leftovers'}]
        self.assertEqual(w.choose_catalog('expert',rows,w.ITEMS,chooser=lambda *a:0),268)

    def test_parser(self):
        a=w.build_parser().parse_args(['--species','luc','--ot','Test','--tid','1','--sid','2','--language','5','--gender','0'])
        self.assertEqual(a.catalog_mode,'search')

    def test_all_searches_before_make(self):
        service=types.SimpleNamespace(species=lambda game:self.rows,names=lambda game,kind:[{'id':268,'name':'Expert Belt'}])
        with patch.object(w,'SERVICE',service),patch.object(w,'choose_page',return_value=0):
            a=w.build_parser().parse_args(['--species','luc,riolu','--item','expert','--ot','Test','--tid','1','--sid','2','--language','5','--gender','0'])
            ids,opts=w.wishes(a)
        self.assertEqual(ids,[448,447])
        self.assertEqual(opts['held_item'],268)

    def test_popup_callback(self):
        popup=types.SimpleNamespace(available=lambda:True,choose=lambda *args,**kwargs: kwargs['on_choice'](0) or 'id',cancel=lambda i: self.fail('unexpected cancel'))
        package=types.ModuleType('pokeldn');package.popup=popup
        with patch.dict(sys.modules,{'pokeldn':package}):
            self.assertEqual(w.choose_page('test','message',('one','cancel')),0)

    def test_popup_unavailable(self):
        package=types.ModuleType('pokeldn');package.popup=types.SimpleNamespace(available=lambda:False)
        with patch.dict(sys.modules,{'pokeldn':package}):
            with self.assertRaises(ValueError):
                w.choose_page('test','message',('one','cancel'))

if __name__ == '__main__':
    unittest.main()
