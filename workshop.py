"""Local-only PokéPlace workshop. Uses the host's public PKHeX service."""
import argparse
import re
import unicodedata
import json
import queue
import time
from pathlib import Path
from uuid import uuid4
from pokeldn.pokemon import SERVICE, BuilderError
from pokeldn.plugins import library_folder
from pokeldn.app import bank

STATS = ("hp", "atk", "def", "spa", "spd", "spe")
ROLES = {"balanced": (None, (86, 84, 84, 86, 84, 86)),
         "physical": (3, (6,252,0,0,0,252)), "special": (15,(6,0,0,252,0,252)),
         "tank": (8,(252,6,252,0,0,0)), "wall": (23,(252,6,0,0,252,0))}
SPECIES = {"Evoli":133,"Riolu":447,"Lucario":448,"Despotar":248,"Turtok":9,"Gengar":94,
           "Togekiss":468,"Rotom":479,"Nachtara":197,"Psiana":196,"Feelinara":700,"Glaziola":471,
           "Folipurba":470,"Aquana":134,"Blitza":135,"Flamara":136,"Pikachu":25,"Raffel":819,
           "Dakuma":891,"Wulaosu":892,"Endynalos":890,"Karpador":129,"Garados":130,"Glurak":6,
           "Bisaflor":3,"Relaxo":143,"Dragoran":149,"Knakrack":445,"Brutalanda":373,"Metagross":376,
           "Katapuldra":887,"Liberlo":815,"Intelleon":818,"Gortrom":812,"Tentantel":598,"Mewtu":150,
           "Rayquaza":384,"Zacian":888,"Zamazenta":889,"Nebulak":92,"Alpollo":93,"Schiggy":7}
ITEMS = {"Meisterball":1,"Sonderbonbon":50,"Kugelblitz":236,"Expertengurt":268,"Überreste":234,
         "Fokusgurt":275,"Leben-Orb":270,"Schlohkraut":214,"Offensivweste":640,"Beulenhelm":540,
         "Rostiges Schwert":1103,"Rostiger Schild":1104,"Tsitrubeere":158}

def norm(value):
    return ''.join(c for c in unicodedata.normalize('NFKD', str(value)).casefold() if c.isalnum())

def lookup(value, rows, aliases=None):
    key=norm(value)
    if not key:
        raise ValueError('Bitte einen Namen oder eine ID angeben.')
    ids={int(r['id']) for r in rows}
    if str(value).strip().isdigit():
        result=int(value)
    else:
        candidates={int(r['id']) for r in rows if norm(r['name'])==key}
        if len(candidates)==1: return candidates.pop()
        result={norm(k):v for k,v in (aliases or {}).items()}.get(key)
    if result not in ids:
        raise ValueError(f'Nicht eindeutig oder nicht in diesem Spiel verfügbar: {value}. Nutze den englischen Namen oder die ID.')
    return result


class SearchCancelled(Exception):
    """The player explicitly cancelled an incomplete catalog selection."""


def catalog_matches(value, rows, aliases=None):
    """Return unique, sorted catalog matches; aliases never add unsupported IDs."""
    key = norm(value)
    if not key or str(value).strip().isdigit():
        return []
    by_id = {}
    alias_names = {}
    for name, ident in (aliases or {}).items():
        alias_names.setdefault(int(ident), []).append(name)
    for row in rows:
        ident = int(row['id'])
        name = str(row['name'])
        names = [name, *alias_names.get(ident, ())]
        if not any(key in norm(n) for n in names):
            continue
        label = ' / '.join(dict.fromkeys(names[:3]))
        priority = 0 if any(norm(n) == key for n in names) else 1 if any(norm(n).startswith(key) for n in names) else 2
        candidate = (priority, norm(name), ident, label)
        if ident not in by_id or candidate < by_id[ident]:
            by_id[ident] = candidate
    return [(ident, label) for _, _, ident, label in sorted(by_id.values())]


def choose_page(title, message, options):
    """Use only the documented popup surface; never alter app files or settings."""
    from pokeldn import popup
    if not popup.available():
        raise ValueError('Auswahldialog nicht verfügbar. Bitte einen exakten Namen oder eine ID eingeben.')
    answers = queue.Queue()
    requested = popup.choose(title, message, options,
                             on_choice=answers.put, on_dismiss=lambda: answers.put(None))
    deadline = time.monotonic() + 180
    answered = False
    try:
        while time.monotonic() < deadline:
            try:
                result = answers.get(timeout=0.25)
                answered = True
                return result
            except queue.Empty:
                continue
        raise SearchCancelled('Auswahlzeit abgelaufen. Kein Pokémon erzeugt.')
    finally:
        if not answered:
            popup.cancel(requested)


def choose_catalog(value, rows, aliases=None, *, mode='search', title='Pokédex', chooser=None):
    # Preserve the exact-name/ID path, including existing German aliases.
    try:
        return lookup(value, rows, aliases)
    except ValueError:
        if mode == 'exact' or not norm(value) or str(value).strip().isdigit():
            raise
    matches = catalog_matches(value, rows, aliases)
    if not matches:
        raise ValueError(f'Keine Treffer für {value!r} in Schwert/Schild. Bitte Suchbegriff ändern.')
    chooser = chooser or choose_page
    page_size = 5
    page = 0
    pages = (len(matches) + page_size - 1) // page_size
    while True:
        visible = matches[page * page_size:(page + 1) * page_size]
        options = [f'{label} (#{ident})' for ident, label in visible]
        actions = [('pick', ident) for ident, _ in visible]
        if page:
            options.append('‹ Zurück')
            actions.append(('page', page - 1))
        if page + 1 < pages:
            options.append('Weiter ›')
            actions.append(('page', page + 1))
        options.append('Abbrechen')
        actions.append(('cancel', None))
        selected = chooser(title, f'Suche: {value} · {len(matches)} Treffer · Seite {page + 1}/{pages}', tuple(options))
        if selected is None or not isinstance(selected, int) or not 0 <= selected < len(actions):
            raise SearchCancelled('Auswahl abgebrochen. Kein Pokémon erzeugt.')
        action, ident = actions[selected]
        if action == 'pick':
            return ident
        if action == 'cancel':
            raise SearchCancelled('Auswahl abgebrochen. Kein Pokémon erzeugt.')
        page = ident


def stat_values(text, cap, total=None):
    try: vals=[int(v.strip()) for v in re.split(r'[/,]',text)]
    except ValueError: raise ValueError('Bitte sechs ganze Zahlen mit / trennen.') from None
    if len(vals)!=6 or any(v<0 or v>cap for v in vals) or (total is not None and sum(vals)>total):
        raise ValueError(f'Sechs Werte von 0 bis {cap}'+(f', zusammen höchstens {total}.' if total is not None else '.'))
    return dict(zip(STATS,vals))

def build_parser():
    p=argparse.ArgumentParser(description='PokéPlace Wunschwerkstatt')
    p.add_argument('--species',default='Lucario'); p.add_argument('--level',type=int,default=100)
    p.add_argument('--input-mode', choices=('manual','list'), default='manual')
    p.add_argument('--species-choice', default='448')
    p.add_argument('--item-choice', default='none')
    p.add_argument('--refresh-catalog', action='store_true')
    p.add_argument('--catalog-mode', choices=('search','exact'), default='search')
    p.add_argument('--role',choices=('auto',*ROLES),default='balanced'); p.add_argument('--count',type=int,default=1)
    for flag in ('shiny','perfect','gmax','bank','trade'): p.add_argument('--'+flag,action='store_true')
    for flag in ('nickname','item','moves','evs','ivs'): p.add_argument('--'+flag,default='')
    for flag in ('ability','form','ball'): p.add_argument('--'+flag,type=int)
    p.add_argument('--nature',default='auto'); p.add_argument('--friendship',type=int,default=255)
    p.add_argument('--dynamax',type=int,default=10); p.add_argument('--version',choices=('SW','SH','auto'),default='SW')
    p.add_argument('--ot',required=True); p.add_argument('--tid',type=int,required=True); p.add_argument('--sid',type=int,required=True)
    p.add_argument('--language',type=int,required=True); p.add_argument('--gender',type=int,required=True)
    p.add_argument('--stats-mode', choices=('standard','custom'), default='standard')
    p.add_argument('--extras-mode', choices=('standard','custom'), default='standard')
    p.add_argument('--trainer-mode', choices=('settings','custom'), default='settings')
    p.add_argument('--custom-ot', default='')
    p.add_argument('--custom-tid', type=int)
    p.add_argument('--custom-sid', type=int)
    p.add_argument('--custom-gender', type=int, default=0)
    p.add_argument('--custom-language', type=int, default=5)
    return p

parser = build_parser

def trainer_profiles(a):
    """Use Pokeldn's raw ID halves for the host, convert displayed IDs for custom OT."""
    host = {'ot':a.ot,'tid':a.tid,'sid':a.sid,'language':a.language,'gender':a.gender}
    if not (0 <= a.tid <= 65535 and 0 <= a.sid <= 65535 and a.gender in (0,1)):
        raise ValueError('Trainerdaten in Pokeldn überprüfen.')
    if a.trainer_mode == 'settings':
        return host, dict(host)
    name = a.custom_ot.strip()
    if not name or len(name.encode('utf-16-le')) // 2 > 12 or any(ord(c)<32 for c in name):
        raise ValueError('Eigener Trainer: Bitte einen gültigen Trainernamen mit 1–12 Zeichen angeben.')
    if a.custom_tid is None or a.custom_sid is None:
        raise ValueError('Eigener Trainer: Trainer-ID und Secret-ID vollständig eingeben (auch wenn 0).')
    if not (0 <= a.custom_tid <= 999999 and 0 <= a.custom_sid <= 4294):
        raise ValueError('Trainer-ID: 0–999999; Secret-ID: 0–4294.')
    id32 = a.custom_sid * 1000000 + a.custom_tid
    if id32 > 0xffffffff:
        raise ValueError('Trainer-ID und Secret-ID ergeben zusammen eine ungültige 32-Bit-ID.')
    if a.custom_gender not in (0,1) or a.custom_language not in (1,2,3,4,5,7,8,9,10):
        raise ValueError('Ungültiges Trainergeschlecht oder ungültige Sprache.')
    return host, {'ot':name,'tid':id32 & 0xffff,'sid':id32 >> 16,
                  'language':a.custom_language,'gender':a.custom_gender}


def apply_section_defaults(a):
    # Closed menus are explicit standard modes, not just visually hidden overrides.
    if a.stats_mode == 'standard':
        a.nature, a.evs, a.ivs = 'auto', '', ''
    if a.extras_mode == 'standard':
        a.ability = a.form = a.ball = None
        a.moves, a.friendship, a.dynamax, a.version = '', 255, 10, 'SW'


def apply_catalog_input(a):
    if a.input_mode == 'list':
        if not a.species_choice.isascii() or not a.species_choice.isdecimal():
            raise ValueError('Bitte ein Pokémon aus der Liste auswählen.')
        if a.item_choice != 'none' and (not a.item_choice.isascii() or not a.item_choice.isdecimal()):
            raise ValueError('Bitte ein Item aus der Liste auswählen.')
        a.species = a.species_choice
        a.item = '' if a.item_choice == 'none' else a.item_choice
        a.catalog_mode = 'exact'


def clean_catalog(rows, aliases):
    by_id = {}
    translated = {v: k for k, v in aliases.items()}
    for row in rows:
        ident = int(row['id'])
        name = str(row['name']).strip()
        if not 1 <= ident <= 65535 or not name or len(name) > 120 or any(ord(c) < 32 for c in name):
            continue
        de = translated.get(ident)
        label = f'{de} / {name}' if de and norm(de) != norm(name) else name
        if len(label) <= 160:
            by_id.setdefault(ident, label)
    if not by_id or len(by_id) > 5000:
        raise ValueError('Der lokale PKHeX-Katalog ist leer oder ungültig.')
    return [{'id': ident, 'name': label} for ident, label in sorted(by_id.items())]


def refresh_catalog():
    from pokeldn.plugins import data_folder
    species = clean_catalog(SERVICE.species('swsh'), SPECIES)
    items = clean_catalog(SERVICE.names('swsh', 'held'), ITEMS)
    folder = Path(data_folder('pokeplace'))
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / 'catalog-swsh-v1.json'
    temp = folder / f'catalog-{uuid4().hex}.part'
    payload = json.dumps({'schema': 1, 'game': 'swsh', 'species': species, 'items': items}, ensure_ascii=False)
    if len(payload.encode('utf-8')) > 2_000_000:
        raise ValueError('Katalog zu groß.')
    temp.write_text(payload, encoding='utf-8')
    temp.replace(target)
    print(f'[PokéPlace] Katalog gespeichert: {len(species)} Pokémon, {len(items)} Items.', flush=True)
    print('[PokéPlace] Pokeldn vollständig schließen und neu öffnen, um die Listen zu laden.', flush=True)
    return 0


def wishes(a):
    apply_catalog_input(a)
    if not 1<=a.level<=100 or not 1<=a.count<=6 or not 0<=a.friendship<=255 or not 0<=a.dynamax<=10:
        raise ValueError('Level, Anzahl, Freundschaft oder Dynamax-Level außerhalb des gültigen Bereichs.')
    names=[v.strip() for v in a.species.split(',') if v.strip()]
    if not names or len(names)*a.count>6: raise ValueError('Pro Durchlauf sind 1 bis 6 Pokémon möglich.')
    if len(names)>1 and a.nickname: raise ValueError('Spitznamen bitte nur für eine Art zugleich verwenden.')
    species_rows=SERVICE.species('swsh')
    ids=[choose_catalog(v,species_rows,SPECIES,mode=a.catalog_mode,title='PokéPlace · Pokédex') for v in names]
    options={'friendship':a.friendship,'dynamax_level':a.dynamax}
    if a.role!='auto':
        nature,evs=ROLES[a.role]; options['effort']=dict(zip(STATS,evs))
        if nature is not None: options['nature']=nature
    if a.nature!='auto':
        n=int(a.nature)
        if not 0<=n<=24: raise ValueError('Ungültiges Wesen.')
        options['nature']=n
    if a.perfect: options['ivs']=dict.fromkeys(STATS,31)
    if a.evs: options['effort']=stat_values(a.evs,252,510)
    if a.ivs: options['ivs']=stat_values(a.ivs,31)
    if a.gmax: options['gigantamax']=True
    for flag in ('ability','form','ball'):
        v=getattr(a,flag)
        if v is not None:
            if v<0: raise ValueError('IDs dürfen nicht negativ sein.')
            options[flag]=v
    if a.item.strip():
        options['held_item']=choose_catalog(a.item,SERVICE.names('swsh','held'),ITEMS,mode=a.catalog_mode,title='PokéPlace · Item-Shop')
    if a.moves:
        moves=[lookup(v.strip(),SERVICE.names('swsh','moves')) for v in a.moves.split(',') if v.strip()]
        if not 1<=len(moves)<=4 or len(set(moves))!=len(moves): raise ValueError('1 bis 4 verschiedene Attacken auswählen.')
        options['moves']=moves
    return ids,options

def trade_wishes(offers, trainer, folder):
    """Use the documented launcher interface; never modify Pokeldn's queue files."""
    from pokeldn.plugins import run_launcher
    if not 1 <= len(offers) <= 6:
        raise ValueError('Für den Direkttausch sind 1 bis 6 geprüfte Pokémon nötig.')
    # Keep incoming records in our own permitted library, separately from offers.
    incoming = folder / 'Empfangen'
    incoming.mkdir(exist_ok=True)
    received = incoming / f'Tausch-{uuid4().hex}.pk8'
    args = ['--lan', '--player-name', trainer['ot'], '--trainer-name', trainer['ot'],
            '--trainer-tid', str(trainer['tid']), '--trainer-sid', str(trainer['sid']),
            '--seconds', '900', '--hold-after-trade', '20', '--received', str(received)]
    for offer in offers:
        args.extend(('--offer-file', str(offer)))
    print(f'[PokéPlace] {len(offers)} geprüfte Pokémon in der Tauschwarteschlange.', flush=True)
    print('[PokéPlace] Jetzt auf der Switch im LAN-Modus den Link-Tausch starten. Jeden Tausch auf der Konsole bestätigen.', flush=True)
    print(f'[PokéPlace] Empfangene Pokémon: {incoming}', flush=True)
    status = run_launcher('bin/swsh_host.py', args)
    print(f'[PokéPlace] Tauschserver beendet (Code {status}). Die PK8-Dateien bleiben erhalten. Bestätigte Tausche stehen im Log.', flush=True)
    return status


def main(argv=None):
    a=build_parser().parse_args(argv)
    try:
        if a.refresh_catalog:
            return refresh_catalog()
        host, trainer = trainer_profiles(a)
        apply_section_defaults(a)
        ids,options=wishes(a)
        print('[PokéPlace] Originaltrainer: ' + ('Pokeldn-Einstellungen' if a.trainer_mode=='settings' else 'Eigene Angaben (nur für diese Pokémon)'), flush=True)
        version='' if a.version=='auto' else a.version
        folder=Path(library_folder('pokeplace'))
        total=len(ids)*a.count; successes=0; failures=[]; offers=[]
        print(f'[PokéPlace] Wunschwerkstatt: {total} Pokémon geplant.', flush=True)
        for species in ids:
            for i in range(a.count):
                try:
                    result=SERVICE.make('swsh',species,trainer,level=a.level,shiny=a.shiny,nickname=a.nickname,version=version,options=dict(options))
                    source=Path(result['file'])
                    checked=SERVICE.check('swsh',str(source))
                    if checked.get('legal') is not True:
                        raise ValueError(str(checked.get('problems') or checked.get('report') or 'PKHeX hat das Pokémon nicht akzeptiert.'))
                    # Reject synthetic/missing HOME trackers if the service reports them.
                    if checked.get('home_tracker') in ('empty','made'):
                        raise ValueError('Dieses Pokémon benötigt einen echten HOME-Tracker. Bitte andere Herkunft wählen.')
                    label=str(checked.get('species') or species)
                    safe=re.sub(r'[^A-Za-z0-9_-]+','-',label).strip('-') or str(species)
                    target=folder/f'{safe}-{uuid4().hex[:12]}.pk8'
                    with target.open('xb') as f: f.write(source.read_bytes())
                    successes+=1
                    offers.append(target)
                    print(f'[PokéPlace] {label}: PKHeX akzeptiert. Gespeichert: {target.name}',flush=True)
                    if a.bank:
                        try: bank.deposit('swsh',str(target),checked)
                        except (OSError,ValueError,BuilderError) as exc:
                            print(f'[PokéPlace] Hinweis: {label}: Bankimport fehlgeschlagen: {exc}. PK8 bleibt in PokePlace; bitte manuell in die Bank importieren.', flush=True)
                except (BuilderError,ValueError,OSError) as exc:
                    failures.append(f'Pokédex #{species}: {exc}')
                    print(f'[PokéPlace] {failures[-1]}',flush=True)
        print(f'[PokéPlace] Raphaels Prüfung: {successes}/{total} Pokémon erfolgreich erstellt.', flush=True)
        if failures:
            if a.trade:
                print('[PokéPlace] Kein automatischer Tausch: Nicht alle Wünsche waren legal oder konnten gespeichert werden. Erfolgreiche PK8 bleiben erhalten.', flush=True)
            return 1
        if a.trade:
            return trade_wishes(offers, host, folder)
        return 0
    except SearchCancelled as exc:
        print(f'[PokéPlace] {exc}', flush=True)
        return 0
    except KeyboardInterrupt:
        print("[PokéPlace] Abgebrochen. Gespeicherte PK8 bleiben erhalten.", flush=True)
        return 130
    except (ValueError,BuilderError,OSError,ImportError,RuntimeError) as exc:
        print(f'[PokéPlace] {exc}',flush=True)
        return 1

if __name__=='__main__':
    raise SystemExit(main())
