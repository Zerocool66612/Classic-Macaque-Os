"""Pure regression checks, also run before the expensive ISO build."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch
import os
from drawer_preferences import (valid_drawer_size, preferred_drawer_size,
    fit_drawer_size, saved_drawer_entries, MAX_SAVED_DRAWERS)
from web_spellcheck import (preferences, apply_spellcheck, configure_dictionary_path,
    available_languages, dictionary_directory)

assert preferred_drawer_size(1920,1050)==(1498,756)
assert preferred_drawer_size(1024,650)==(799,468)
assert fit_drawer_size((1498,756),600,340)==(600,340)
assert fit_drawer_size((1498,756),1920,1050)==(1498,756)
assert valid_drawer_size([1420,730])==(1420,730)
for malformed in (None, [], [1], [0,800], [True,800], [300,'400'], [20000,800]):
    assert valid_drawer_size(malformed) is None
entries=[{'kind':'folder','value':str(i),'workspace':0,'drawer_size':[700,500]} for i in range(150)]
ordered=[entries[4],entries[0],dict(entries[4],drawer_size=[999,999]),*entries[1:]]
saved=saved_drawer_entries(ordered)
assert saved[:2]==[entries[4],entries[0]] and len(saved)==MAX_SAVED_DRAWERS
assert len({(i['kind'],i['value'],i['workspace']) for i in saved})==len(saved)
assert preferences({})==(True,'en_US')
assert preferences({'web_spellcheck_enabled':False,'web_spellcheck_language':'en_GB'})==(False,'en_GB')
assert preferences({'web_spellcheck_language':[]})==(True,'en_US')
with TemporaryDirectory() as tmp:
    root=Path(tmp)
    (root/'en_US.bdic').touch()
    assert available_languages(root)==('en_US',)
    profile=Mock()
    assert apply_spellcheck(profile,{},root)==(True,'en_US',True)
    profile.setSpellCheckLanguages.assert_called_with(['en_US'])
    profile.setSpellCheckEnabled.assert_called_with(True)
    apply_spellcheck(profile,{'web_spellcheck_language':'en_GB'},root)
    profile.setSpellCheckLanguages.assert_called_with([])
    profile.setSpellCheckEnabled.assert_called_with(False)
    (root/'en_GB.bdic').touch()
    state={'web_spellcheck_enabled':False,'web_spellcheck_language':'en_GB'}
    apply_spellcheck(profile,state,root)
    profile.setSpellCheckLanguages.assert_called_with(['en_GB'])
    profile.setSpellCheckEnabled.assert_called_with(False)
    with patch.dict(os.environ,{'QTWEBENGINE_DICTIONARIES_PATH':tmp}):
        configure_dictionary_path()
        assert dictionary_directory()==root
        assert available_languages()==('en_US','en_GB')
print('PASS: responsive drawer dimensions, saved order/deduplication, default dictionaries, missing dictionaries, language and disable preferences.')
