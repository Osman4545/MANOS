import pathlib, sys, json, xml.dom.minidom as m
R = pathlib.Path(__file__).parents[1]
sys.path.insert(0, str(R/'applications'))
import os; from i18n import T
for f in (R/'themes').rglob('*.svg'): m.parse(str(f))
for f in (R/'themes').rglob('metadata.json'): json.loads(f.read_text())
os.environ['LC_ALL'] = 'en_US.UTF-8'; assert T('Ekran') == 'Display'
os.environ['LC_ALL'] = 'tr_TR.UTF-8'; assert T('Ekran') == 'Ekran'
print('OK assets')
