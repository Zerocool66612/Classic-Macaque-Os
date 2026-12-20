"""Verified public optional game releases. No game binaries are bundled."""
from pathlib import Path

BASE_URL='https://github.com/Zerocool66612/Classic-Macaque-Os/releases/tag/'
GAMES={
    'trail': {
        'title':'Macaque Trail','version':'1.1.1','arch':'all',
        'description':'Original frontier survival with multiple routes, secret horror expeditions, saved journeys and sandbox cheats.',
        'badge':'MT','color':'#60763d','package':'macaque-trail',
    },
    'speedway': {
        'title':'Macaque Speedway','version':'0.2.0','arch':'amd64',
        'description':'Comedy arcade racing, six circuits and vehicles, police chases, spike strips and cheats.',
        'badge':'MS','color':'#ae662e','package':'macaque-speedway',
    },
    'outbreak': {
        'title':'Macaque Outbreak','version':'0.3.1','arch':'amd64',
        'description':'Original retro first-person survival horror with exploration and action.',
        'badge':'MO','color':'#8d424b','package':'macaque-outbreak',
    },
    'street_brawl': {
        'title':'Macaque Street Brawl','version':'0.10.0','arch':'all',
        'description':'Retro comedy street fighting across six sprawling districts, with jump attacks, environmental hazards and arcade sounds.',
        'badge':'SB','color':'#754b95','package':'macaque-street-brawl',
        'launcher':'/usr/games/macaque-street-brawl',
    },
}

def release_url(key):
    data=GAMES[key]
    return BASE_URL+data['package']+'-v'+data['version']

def package_name(key):
    data=GAMES[key]
    return f"{data['package']}_{data['version']}_{data['arch']}.deb"

def launcher(key):
    data=GAMES[key]
    return Path(data.get('launcher','/usr/bin/'+data['package']))
