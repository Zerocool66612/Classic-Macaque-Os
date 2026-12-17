"""Persistent Control Strip favorites using the existing installed-app launcher."""
import json
from PySide6.QtCore import Qt,QSettings
from PySide6.QtWidgets import QWidget,QVBoxLayout,QLabel,QLineEdit,QListWidget,QListWidgetItem,QPushButton
from model import APP_NAMES
from visuals import icon
import linux_apps

# Preserve the IDs used by the existing native quick menu.
LEGACY={'Macaque Files':'files','Macaque Text':'text','Macaque Notes':'notes',
        'Calculator':'calc','Macaque Search':'search','Macaque Tiles':'tiles',
        'Macaque Clips':'clips','Appearance':'appearance','Network':'network',
        'Sound':'sound','Display':'display','System Monitor':'monitor',
        'Storage':'storage','Date & Time':'calendar','Help Center':'help'}

def settings():
    return QSettings('MacaqueOS','ClassicControlStripDesktop')

def favorite_ids(s):
    value=s.value('appViewerFavorites',[])
    if isinstance(value,str):value=[value]
    return list(dict.fromkeys(x for x in (value or []) if isinstance(x,str) and x))

def catalog(s):
    try:
        data=json.loads(s.value('appViewerCatalog','{}'))
        return data if isinstance(data,dict) else {}
    except (TypeError,ValueError):return {}

def choices():
    items={}
    for name in dict.fromkeys(APP_NAMES):
        key='macaque:'+LEGACY.get(name,name)
        items[key]={'name':name,'kind':'builtin','target':name,'icon':'applications-other'}
    for key,item in linux_apps.entries().items():
        items['linux:'+key]={'name':item['name'],'kind':'linux','target':key,'icon':item.get('icon','')}
    return items

def add_favorite(s,key,items):
    if key not in items:return False
    saved=favorite_ids(s)
    if key in saved:return False
    data=catalog(s);data[key]=items[key]
    s.setValue('appViewerCatalog',json.dumps(data,ensure_ascii=False))
    s.setValue('appViewerFavorites',saved+[key]);s.sync()
    return s.status()==QSettings.NoError

class FavoritePicker(QWidget):
    def __init__(self,d):
        super().__init__();self.d=d;self.settings=settings();self.items=choices()
        layout=QVBoxLayout(self)
        layout.addWidget(QLabel('Select an application to add to Control Strip Favorites.'))
        self.search=QLineEdit();self.search.setPlaceholderText('Search applications…');self.search.setClearButtonEnabled(True);layout.addWidget(self.search)
        self.list=QListWidget();layout.addWidget(self.list,1)
        self.message=QLabel();layout.addWidget(self.message)
        self.add=QPushButton('Add Favorite');layout.addWidget(self.add)
        self.search.textChanged.connect(self.refresh)
        self.list.currentItemChanged.connect(lambda *_:self.add.setEnabled(self.list.currentItem() is not None))
        self.list.itemDoubleClicked.connect(lambda _:self.save())
        self.add.clicked.connect(self.save)
        self.refresh()
    def refresh(self,*_):
        self.list.clear()
        saved=set(favorite_ids(self.settings));query=self.search.text().casefold().strip()
        for key,item in sorted(self.items.items(),key=lambda kv:kv[1]['name'].casefold()):
            if key in saved or query not in item['name'].casefold():continue
            label=item['name']+('  (Linux)' if item['kind']=='linux' else '')
            image=linux_apps.app_icon(item) if item['kind']=='linux' else icon('apps')
            row=QListWidgetItem(image,label);row.setData(Qt.UserRole,key);self.list.addItem(row)
        if self.list.count():self.list.setCurrentRow(0)
        self.add.setEnabled(self.list.currentItem() is not None)
    def save(self):
        row=self.list.currentItem()
        if row is None:return
        key=row.data(Qt.UserRole)
        if add_favorite(self.settings,key,self.items):
            self.message.setText('Added '+self.items[key]['name']+'.')
            self.refresh()
        else:self.message.setText('Could not save this favorite.')

def open_picker(d):
    return d.window('Add Control Strip Favorite',FavoritePicker(d),(520,460))
