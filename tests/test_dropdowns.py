"""Verify actual registered dropdowns and catalog refresh with offline mocks."""
import importlib.util
import json
import sys
import tempfile
import types
import unittest
from dataclasses import dataclass
from pathlib import Path
from unittest.mock import patch
from test_catalog import w

@dataclass
class Field:
    flag: str
    label: str
    kind: str = 'text'
    default: object = ''
    choices: tuple = ()
    when: object = None
    help: str = ''
    required: bool = False
    hidden: bool = False
    bounds: object = None
    group: str = ''

@dataclass
class Tool:
    key: str
    name: str
    script: str
    summary: str
    steps: tuple
    radio: bool = False
    fixed: tuple = ()
    fields: tuple = ()

def load_plugin():
    package = types.ModuleType('pokeldn')
    package.__path__ = []
    plugins = types.ModuleType('pokeldn.plugins')
    plugins.Field, plugins.Tool = Field, Tool
    with patch.dict(sys.modules, {'pokeldn':package,'pokeldn.plugins':plugins}):
        spec = importlib.util.spec_from_file_location('pokeplace_plugin_test', Path(__file__).resolve().parents[1] / 'plugin.py')
        plugin = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(plugin)
    return plugin

plugin = load_plugin()

class DropdownTests(unittest.TestCase):
    def register(self, folder):
        tools = []
        api = types.SimpleNamespace(data=folder, add_tool=lambda game, tool: tools.append(tool))
        plugin.register(api)
        return tools

    def test_native_dropdowns_default(self):
        with tempfile.TemporaryDirectory() as d:
            tool, refresh = self.register(d)
        fields = {f.flag:f for f in tool.fields}
        self.assertEqual(fields['--input-mode'].default, 'list')
        for flag in ('--species-choice','--item-choice'):
            self.assertEqual(fields[flag].kind, 'choice')
            self.assertTrue(fields[flag].choices)
            self.assertEqual(fields[flag].when, ('--input-mode','list'))
        self.assertEqual(fields['--species'].when, ('--input-mode','manual'))
        self.assertEqual(fields['--item'].when, ('--input-mode','manual'))
        self.assertIn('--refresh-catalog', refresh.fixed)

    def test_refresh_and_reopen(self):
        with tempfile.TemporaryDirectory() as d:
            package = types.ModuleType('pokeldn')
            plugins = types.ModuleType('pokeldn.plugins')
            plugins.data_folder = lambda _: d
            service = types.SimpleNamespace(species=lambda game:[{'id':448,'name':'Lucario'},{'id':25,'name':'Pikachu'}],
                                            names=lambda game, kind:[{'id':268,'name':'Expert Belt'}])
            with patch.dict(sys.modules, {'pokeldn':package,'pokeldn.plugins':plugins}), patch.object(w,'SERVICE',service):
                self.assertEqual(w.refresh_catalog(), 0)
            fields = {f.flag:f for f in self.register(d)[0].fields}
            self.assertEqual(len(fields['--species-choice'].choices), 2)
            self.assertEqual(len(fields['--item-choice'].choices), 2)
            self.assertIn(('268','Expertengurt / Expert Belt · #268'),fields['--item-choice'].choices)

    def test_invalid_cache_fallback(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d)/'catalog-swsh-v1.json').write_text('{}')
            fields = {f.flag:f for f in self.register(d)[0].fields}
            self.assertGreater(len(fields['--species-choice'].choices), 10)

    def test_list_overrides_hidden_text(self):
        a = w.build_parser().parse_args(['--input-mode','list','--species-choice','25','--item-choice','none','--species','Mewtwo','--item','Master Ball','--ot','Test','--tid','1','--sid','2','--language','5','--gender','0'])
        w.apply_catalog_input(a)
        self.assertEqual((a.species,a.item,a.catalog_mode),('25','','exact'))

    def test_manual_unchanged(self):
        a = w.build_parser().parse_args(['--species','Lucario, Riolu','--item','Expert Belt','--ot','Test','--tid','1','--sid','2','--language','5','--gender','0'])
        w.apply_catalog_input(a)
        self.assertEqual((a.species,a.item),('Lucario, Riolu','Expert Belt'))

    def test_refresh_cli(self):
        a = w.build_parser().parse_args(['--refresh-catalog','--ot','Catalog','--tid','0','--sid','0','--language','5','--gender','0'])
        self.assertTrue(a.refresh_catalog)
