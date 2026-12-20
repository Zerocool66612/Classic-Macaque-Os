"""Local Qt WebEngine spell checking; no web requests or page injection."""
import os
from pathlib import Path

LANGUAGES = {'en_US': 'English (United States)', 'en_GB': 'English (United Kingdom)'}
DEFAULT_LANGUAGE = 'en_US'
DICTIONARY_DIR = Path('/usr/share/hunspell-bdic')


def preferences(state):
    language = state.get('web_spellcheck_language', DEFAULT_LANGUAGE)
    if not isinstance(language, str) or language not in LANGUAGES:
        language = DEFAULT_LANGUAGE
    return state.get('web_spellcheck_enabled', True) is not False, language


def dictionary_directory():
    return Path(os.environ.get('QTWEBENGINE_DICTIONARIES_PATH') or DICTIONARY_DIR)


def configure_dictionary_path():
    # Set before constructing the first WebEngine profile. Honor a user's
    # explicit alternate dictionary directory, including non-Debian installs.
    if DICTIONARY_DIR.is_dir():
        os.environ.setdefault('QTWEBENGINE_DICTIONARIES_PATH', str(DICTIONARY_DIR))


def available_languages(directory=None):
    root = Path(directory) if directory is not None else dictionary_directory()
    return tuple(code for code in LANGUAGES if (root / (code + '.bdic')).is_file())


def apply_spellcheck(profile, state, directory=None):
    enabled, language = preferences(state)
    available = language in available_languages(directory)
    profile.setSpellCheckLanguages([language] if available else [])
    profile.setSpellCheckEnabled(enabled and available)
    return enabled, language, available
