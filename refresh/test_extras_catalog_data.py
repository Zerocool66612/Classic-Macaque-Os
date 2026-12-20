"""Pure regression: pinned verified releases, architecture and labels."""
from pathlib import Path
import runpy
data=runpy.run_path(str(Path(__file__).parent/'macaque_extras'/'catalog_data.py'))
assert set(data['GAMES'])=={'trail','speedway','outbreak','street_brawl'}
expected={
 'trail':('macaque-trail-v1.1.1','macaque-trail_1.1.1_all.deb'),
 'speedway':('macaque-speedway-v0.2.0','macaque-speedway_0.2.0_amd64.deb'),
 'outbreak':('macaque-outbreak-v0.3.1','macaque-outbreak_0.3.1_amd64.deb'),
 'street_brawl':('macaque-street-brawl-v0.10.0','macaque-street-brawl_0.10.0_all.deb'),
}
for key,(tag,name) in expected.items():
 assert data['release_url'](key)=='https://github.com/Zerocool66612/Classic-Macaque-Os/releases/tag/'+tag
 assert data['package_name'](key)==name
 assert data['launcher'](key)==Path('/usr/games' if key=='street_brawl' else '/usr/bin')/data['GAMES'][key]['package']
print('PASS: four published standalone game release targets and package identities.')
