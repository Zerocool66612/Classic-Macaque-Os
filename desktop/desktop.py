#!/usr/bin/env python3
import os,sys,json,shutil,platform,subprocess,time,random
from pathlib import Path
from PySide6.QtCore import Qt,QTimer,QDateTime,QStandardPaths,QSize,QPoint,Signal,QSettings,QUrl,QProcess
from PySide6.QtGui import QColor,QPalette,QPainter,QPixmap,QBrush,QPen,QFont,QAction,QKeySequence,QDesktopServices
from PySide6.QtWidgets import *
from model import Disk,APP_NAMES,CONTROL_PANELS
from visuals import STYLE,icon,app_kind
from theme import colors as theme_colors,stylesheet as theme_stylesheet
from applications import Finder,SimpleText,Sticky,Calculator,Sherlock,Puzzle,Trash,Scrapbook,HELP
from native_strip import NativeStrip
from sound_theme import SoundTheme,SoundPreferences
from classic_search import ClassicSearch
from app_support import AppSupport,FlatpakApps,ClassicMacApps
from downloads import Downloads
from workspaces import WorkspaceFeatures,WorkspaceOverview
from welcome import Welcome
from creative_apps import CreativeApps,CREATIVE_APPS
from extras import Tasks,Clockwork,Paint,ArchiveViewer,Characters,MediaPlayer
from wallpapers import Wallpapers,render as render_wallpaper,NAMES as WALLPAPERS
from mouse_tools import DesktopIcon,MousePreferences,paths_from
from system_apps import AppHub,Sound,Network,Storage,Monitor,Display,ImageViewer,EmbeddedDialog
VERSION='0.52.10'

from menu_compat import Menu as QMenu

class TitleBar(QWidget):
    def __init__(self,window,title):
        super().__init__();self.w=window;self.drag=None;self.setFixedHeight(30);layout=QHBoxLayout(self);layout.setContentsMargins(9,0,7,0);layout.setSpacing(6)
        from window_controls import WindowButton
        self.control_layout=layout;self.control_buttons={}
        for name,callback in [('Close',window.close),('Minimize',window.showMinimized),('Zoom',window.zoom)]:
            button=WindowButton(window.d,name,callback,self);self.control_buttons[name]=button;layout.addWidget(button)
        layout.addStretch();self.label=QLabel(title);self.label.setTextFormat(Qt.PlainText);self.label.setObjectName('titleCaption');layout.addWidget(self.label);layout.addStretch()
        self.shade_button=QPushButton('▱');self.shade_button.setFixedSize(22,18);self.shade_button.setAccessibleName('Roll up window');self.shade_button.setToolTip('Roll up / unroll window');self.shade_button.clicked.connect(window.shade);layout.addWidget(self.shade_button)
        self.apply_controls()
    def apply_controls(self):
        from decoration_settings import controls
        layout=self.control_layout
        for button in [*self.control_buttons.values(),self.shade_button]:layout.removeWidget(button)
        for button in self.control_buttons.values():button.apply_theme()
        if controls(self.w.d.state)['window_button_side']=='Left':
            for i,button in enumerate([self.control_buttons['Close'],self.control_buttons['Minimize'],self.control_buttons['Zoom'],self.shade_button]):layout.insertWidget(i,button)
        else:
            for button in [self.control_buttons['Minimize'],self.control_buttons['Zoom'],self.shade_button,self.control_buttons['Close']]:layout.addWidget(button)
        self.update()
    def contextMenuEvent(self,event):
        menu=QMenu(self);menu.addAction('Minimize',self.w.showMinimized);menu.addAction('Restore' if self.w.isMaximized() else 'Zoom',self.w.zoom);menu.addAction('Unshade' if self.w.shaded else 'Shade',self.w.shade);menu.addAction('Detach Desktop Tab' if self.w.property('desktop_tabbed') else 'Tab to Desktop',lambda:self.w.d.desktop_tabs.detach(self.w) if self.w.property('desktop_tabbed') else self.w.d.desktop_tabs.attach(self.w))
        spaces=menu.addMenu('Move to Workspace')
        for i,name in enumerate(self.w.d.workspace_names()):spaces.addAction(name,lambda checked=False,n=i:self.w.d.move_to_workspace(self.w,n))
        menu.addSeparator();menu.addAction('Close',self.w.close);menu.exec(event.globalPos())
    def paintEvent(self,event):
        p=QPainter(self);p.fillRect(self.rect(),QColor(self.w.d.colors()['title']));p.setPen(QColor(self.w.d.colors()['stripe']))
        if self.w.d.area.activeSubWindow()==self.w or (self.w.isWindow() and self.w.isActiveWindow()):
            for y in range(5,27,3):p.drawLine(77,y,self.width()-7,y)
    def mousePressEvent(self,e):
        if e.button()==Qt.LeftButton and self.w.isWindow() and self.w.windowType()==Qt.Window:
            self.drag=None
            handle=self.w.windowHandle()
            if self.w.d.state.get('desktop_tabs_enabled',True) and self.w.d.state.get('tab_gesture','Shift-click title bar')=='Shift-click title bar' and e.modifiers()&Qt.ShiftModifier:
                self.w.d.desktop_tabs.attach(self.w);return
            if handle and not self.w.isMaximized():handle.startSystemMove()
            return
        if e.button()==Qt.LeftButton:self.press_geometry=self.w.geometry();self.tab_dragged=False;self.drag=e.globalPosition().toPoint()-self.w.pos()
    def mouseMoveEvent(self,e):
        if self.drag is not None and e.buttons()&Qt.LeftButton and not self.w.isMaximized():
            if self.w.property('desktop_tabbed'):self.w.d.desktop_tabs.detach(self.w,keep_geometry=True)
            self.tab_dragged=True;pos=e.globalPosition().toPoint()-self.drag;pos.setY(max(0,pos.y()));pos.setX(max(20-self.w.width(),min(self.w.d.area.viewport().width()-30,pos.x())));self.w.move(pos)
    def mouseReleaseEvent(self,e):
        if self.drag is not None and getattr(self,'tab_dragged',False) and hasattr(self.w.d,'secondary_displays'):
            target=QApplication.screenAt(e.globalPosition().toPoint())
            primary=self.w.d.windowHandle().screen()
            if target is not None and target != primary:
                self.drag=None
                self.w.d.secondary_displays.transfer(self.w,target)
                return
        if self.w.d.state.get('tab_gesture','Shift-click title bar')=='Drag to bottom (embedded mode)' and self.drag is not None and getattr(self,'tab_dragged',False) and self.w.d.area.viewport().mapFromGlobal(e.globalPosition().toPoint()).y()>=self.w.d.area.viewport().height()-28:self.w.d.desktop_tabs.attach(self.w,self.press_geometry)
        self.drag=None
    def mouseDoubleClickEvent(self,e):
        if self.w.d.state.get('desktop_tabs_enabled',True) and self.w.d.state.get('tab_gesture')=='Double-click title bar':
            self.w.d.desktop_tabs.attach(self.w);return
        self.w.zoom() if self.w.d.state.get('title_double')=='Zoom' else self.w.shade()

class Window(QMdiSubWindow):
    def __init__(self,d,title,content,size):
        super().__init__();self.d=d;self.content=content;self.shaded=False;self.saved_size=None
        self.setProperty('workspace',d.workspace);self.setWindowFlags(Qt.SubWindow|Qt.FramelessWindowHint);self.setAttribute(Qt.WA_DeleteOnClose);self.setWindowTitle(title)
        panel=QWidget();panel.setObjectName('classicWindowFrame');layout=QVBoxLayout(panel);layout.setContentsMargins(2,2,2,2);layout.setSpacing(0)
        self.bar=TitleBar(self,title);layout.addWidget(self.bar);layout.addWidget(content,1);self.grip=QSizeGrip(panel);foot=QHBoxLayout();foot.setContentsMargins(0,0,0,0);foot.addStretch();foot.addWidget(self.grip);layout.addLayout(foot);self.setWidget(panel)
        self.setMinimumSize(280,200);d.area.addSubWindow(self);self.resize(*size);self.show();d.area.setActiveSubWindow(self)
        if hasattr(content,'attach'):content.attach(self)
    def start_open_animation(self):
        from shiboken6 import isValid
        if isValid(self):animate(self,True)
    def rename(self,title):self.setWindowTitle(title);self.bar.label.setText(title)
    def zoom(self):
        if self.property('desktop_tabbed'):self.d.desktop_tabs.detach(self,keep_geometry=True)
        if self.shaded:self.shade()
        self.showNormal() if self.isMaximized() else self.showMaximized()
    def shade(self):
        if self.property('desktop_tabbed'):self.d.desktop_tabs.detach(self,keep_geometry=True)
        if self.isMaximized():self.showNormal()
        if self.shaded:
            self.setMaximumSize(self.saved_constraints[1]);self.setMinimumSize(self.saved_constraints[0]);self.content.show();self.grip.show();self.resize(self.saved_size);self.shaded=False;self.bar.shade_button.setAccessibleName('Roll up window')
        else:
            self.saved_size=self.size();self.saved_constraints=(self.minimumSize(),self.maximumSize());self.content.hide();self.grip.hide();self.setMinimumHeight(34);self.setMaximumHeight(34);self.resize(self.width(),34);self.shaded=True;self.bar.shade_button.setAccessibleName('Unroll window')
    def closeEvent(self,e):
        if hasattr(self.content,'can_close') and not self.content.can_close():e.ignore();return
        if hasattr(self.d,'desktop_tabs') and self in self.d.desktop_tabs.records:self.d.desktop_tabs.remove_deleted(self)
        if not self.d.area.native:animate(self,False)
        self.d.play_sound('close');super().closeEvent(e)

from window_motion import animate
from chrome import TopBar,CommandPalette
from modern_desktop import ModernFeatures,Settings,NotificationCenter

class ScreenSaver(QWidget):
    def __init__(self,parent):
        super().__init__(parent);self.setGeometry(parent.rect());self.setFocusPolicy(Qt.StrongFocus);self.stars=[[random.random(),random.random(),random.uniform(.002,.008)] for _ in range(100)];self.timer=QTimer(self);self.timer.timeout.connect(self.tick);self.timer.start(40);self.show();self.raise_();self.setFocus();self.setToolTip('Click or press a key to return. This does not lock the computer.')
    def tick(self):
        for star in self.stars:star[1]=(star[1]+star[2])%1
        self.update()
    def paintEvent(self,e):
        p=QPainter(self);p.fillRect(self.rect(),Qt.black)
        for x,y,speed in self.stars:p.setPen(QPen(QColor('#ddddff'),1+int(speed*250)));p.drawPoint(int(x*self.width()),int(y*self.height()))
        p.setPen(Qt.white);p.drawText(20,self.height()-25,'Macaque Classic · click or press a key to return')
    def keyPressEvent(self,e):self.deleteLater()
    def mousePressEvent(self,e):self.deleteLater()

from installer_support import InstallerSupport,installer_available
from context_actions import ContextActions

class Desktop(InstallerSupport,ContextActions,WorkspaceFeatures,ModernFeatures,QMainWindow):
    disk_changed=Signal()
    preferences_changed=Signal(str,object)
    def __init__(self,base=None):
        super().__init__();self.setWindowTitle(f'Macaque Classic {VERSION} — Macaque Desktop');self.resize(1360,880)
        self.base=Path(base or os.environ.get('MACAQUE_DATA_DIR') or QStandardPaths.writableLocation(QStandardPaths.AppDataLocation));self.base.mkdir(parents=True,exist_ok=True);self.disk=Disk(self.base);self.state_path=self.base/'desktop-state.json'
        if self.disk.migrations and self.state_path.exists() and not (self.base/'desktop-state.before-0.6.json').exists():shutil.copy2(self.state_path,self.base/'desktop-state.before-0.6.json')
        try:self.state=json.loads(self.state_path.read_text())
        except (OSError,ValueError):self.state={}
        self.workspace=max(0,min(3,int(self.state.get('workspace',0))));self.app_support=AppSupport(self);self.state.setdefault('wallpaper','Lagoon');self.sound_theme=SoundTheme(self);self.apply_mouse()
        self.stickies=self.state.get('stickies',{'welcome':'Welcome to Macaque Classic!\n\nDouble-click desktop icons to explore.\nTry the Macaque menu for desktop apps.\n\nYour notes save automatically.'} if not self.state_path.exists() else {});self.scraps=self.state.get('scraps',[]);self.recent=[self.disk.migrated_path(path) for path in self.state.get('recent',[])]
        self.container=QWidget();self.layout=QVBoxLayout(self.container);self.layout.setContentsMargins(0,0,0,0);self.layout.setSpacing(0);from native_windows import DesktopArea
        self.area=DesktopArea();self.area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff);self.area.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff);self.setCentralWidget(self.container)
        self.area.viewport().setAcceptDrops(True);self.area.viewport().installEventFilter(self);self.selection_band=QRubberBand(QRubberBand.Rectangle,self.area.viewport());self.selection_origin=None
        self.top_bar=TopBar(self);self.layout.addWidget(self.top_bar);self.layout.addWidget(self.area,1);self.icons=[];self.desktop_extras=[];self.file_clipboard=None;self.native_strip=None;self.strip=None;self.quitting=False;self.saver=None
        self.apply_appearance();self.make_icons();self.refresh_desktop();self.area.viewport().setContextMenuPolicy(Qt.CustomContextMenu);self.area.viewport().customContextMenuRequested.connect(self.desktop_context);self.area.subWindowActivated.connect(self.active_changed);self.disk_changed.connect(self.refresh_desktop)
        self.shortcuts();self.clock_timer=QTimer(self);self.clock_timer.timeout.connect(self.clock);self.clock_timer.start(1000);self.clock()
        try:self.native_strip=NativeStrip(self);self.strip=self.native_strip.widget;self.sync_strip_theme()
        except Exception as ex:
            self.strip=QLabel('Control Strip could not load — Help → Diagnostics',self.area.viewport());self.strip.setStyleSheet('background:#ffebbd;color:#111;padding:6px;');self.strip.resize(410,35);self.strip.move(10,600);self.strip.show();self.strip_error=str(ex)
        from laptop_controls import HardwareKeys
        self.hardware_keys=HardwareKeys(self)
        from removable_drives import RemovableMonitor
        self.removable=RemovableMonitor(self)
        from desktop_tabs import DesktopTabs
        self.desktop_tabs=DesktopTabs(self)
        self.top_bar.help.addAction('Diagnostics',self.diagnostics);QTimer.singleShot(0,self.initial)
    def initial(self):
        if os.environ.get('MACAQUE_SAFE_SESSION')=='1':
            self.arrange_icons();self.update_icon_visibility();self.sound_theme.suspended=False
            self.launch('Recovery & Diagnostics');return
        if not getattr(self,'_welcome_checked',False):
            self._welcome_checked=True
            from first_run import start_welcome
            if start_welcome(self):return
        self.arrange_icons();self.update_icon_visibility()
        if self.state.get('startup_welcome',False):self.launch('Welcome Center')
        if self.state.get('startup_files',True):self.open_finder(self.disk.root)
        if self.state.get('startup_about',False):self.launch('About This Computer').move(max(30,min(720,self.area.viewport().width()-570)),55)
        for i,key in enumerate(list(self.stickies)[:4] if self.state.get('startup_notes',True) else []):self.launch('Macaque Notes',key=key).move(370+i*25,max(100,self.area.viewport().height()-330+i*15))
        for name in self.state.get('startup_apps',[]):
            if name in APP_NAMES and name not in CREATIVE_APPS and name not in ('Settings','Notifications'):self.launch(name)
        self.desktop_tabs.restore()
        if self.strip:self.strip.raise_()
        self.sound_theme.suspended=False
        if not getattr(self,'welcome_intro',None) and os.environ.get('MACAQUE_SILENT')!='1':
            QTimer.singleShot(1800,lambda:self.startup_audio(0))
    def startup_audio(self,attempt):
        """Wait for the user's audio sink to appear before playing the startup chime."""
        if self.sound_theme.suspended or not self.state.get('sounds_enabled',True):return
        if not self.sound_theme.available:
            self.sound_theme=SoundTheme(self)
        if self.sound_theme.available:
            self.play_sound('startup')
        elif attempt<8:
            QTimer.singleShot(1000,lambda:self.startup_audio(attempt+1))
    def colors(self):return theme_colors(self.state.get('mode','classic'))
    def apply_ui_theme(self):
        c=self.colors();app=QApplication.instance();app.setStyleSheet(self.desktop_stylesheet())
        palette=app.palette()
        for role,key in [(QPalette.Window,'window'),(QPalette.WindowText,'text'),(QPalette.Base,'base'),(QPalette.AlternateBase,'panel'),(QPalette.Text,'text'),(QPalette.Button,'panel'),(QPalette.ButtonText,'text'),(QPalette.ToolTipBase,'panel'),(QPalette.ToolTipText,'text')]:palette.setColor(role,QColor(c[key]))
        palette.setColor(QPalette.Highlight,QColor(self.state.get('accent','#a9d7ff')));palette.setColor(QPalette.HighlightedText,
            Qt.black if palette.color(QPalette.Highlight).lightness()>150
            else Qt.white);app.setPalette(palette)
        if hasattr(self,'top_bar'):self.top_bar.apply_theme()
        if hasattr(self,'area'):
            for window in self.area.subWindowList():window.bar.apply_controls()
        self.sync_strip_theme()
        from decoration_settings import sync
        try:sync(self.state);self.decoration_error=''
        except (OSError,ValueError,subprocess.SubprocessError) as ex:self.decoration_error=str(ex)
    def sync_strip_theme(self):
        if getattr(self,'native_strip',None):
            mode=self.state.get('mode','classic') if self.state.get('sync_strip',True) else self.state.get('strip_theme')
            if mode in ('classic','light','dark'):
                self.native_strip.apply_theme(mode)

    def set_strip_theme(self,mode):
        if not getattr(self,'native_strip',None):
            return
        self.native_strip.apply_theme(mode)
        if self.state.get('sync_strip',True):
            self.set_mode(mode)
        else:
            self.state['strip_theme']=mode
            self.persist()
            self.preferences_changed.emit('strip_theme',mode)

    def set_mode(self,mode):
        if mode not in ('classic','light','dark'):
            raise ValueError('Unknown desktop mode')
        self.state['mode']=mode
        self.apply_appearance()
        self.persist()
        self.preferences_changed.emit('mode',mode)

    def toggle_dark(self):self.set_mode('light' if self.state.get('mode','classic')=='dark' else 'dark')
    def set_preference(self,key,value):
        if self.state.get(key)==value:return
        self.state[key]=value;self.persist();self.clock();self.top_bar.update_layout();self.sync_strip_theme();self.preferences_changed.emit(key,value)
        if key in ('window_buttons','window_button_side'):self.apply_ui_theme()
    def launch_palette(self):return self.launch('Macaque Search')
    def play_sound(self,key):
        if os.environ.get('MACAQUE_SILENT')!='1':return self.sound_theme.play(key)
    def quick_settings(self,menu):
        menu.clear();menu.addAction('Battery & Power…',lambda:self.launch('Battery & Power'));menu.addAction('USB Drives…',lambda:self.launch('USB Drives'));menu.addAction('Software Update…',lambda:self.launch('Software Update'));menu.addSeparator();menu.addAction('Screenshot…',lambda:self.launch('Screenshot'));menu.addAction('Laptop Controls…',lambda:self.launch('Laptop Controls'));menu.addAction('Terminal…',self.launch_terminal);menu.addAction('Setup Assistant…',lambda:self.launch('Setup Assistant'));menu.addAction('Accessibility…',lambda:self.launch('Accessibility'));menu.addAction('Software Center…',lambda:self.launch('Software Center'));menu.addAction('Lock & Sleep…',lambda:self.launch('Lock & Sleep'));menu.addAction('Settings…',self.settings);menu.addAction('Web Browser…',lambda:self.launch('Macaque Web'));workspace=menu.addMenu('Workspaces');self.workspace_menu(workspace);menu.addAction('Downloads…',lambda:self.launch('Downloads'));menu.addAction('App Compatibility…',lambda:self.launch('Classic Mac Apps'));menu.addAction('Flatpak Apps…',lambda:self.launch('Flatpak Apps'));menu.addAction('Classic Sounds…',lambda:self.launch('Classic Sounds'));menu.addSeparator()
        mode=menu.addAction('Dark Mode');mode.setCheckable(True);mode.setChecked(self.state.get('mode','classic')=='dark');mode.triggered.connect(self.toggle_dark)
        quiet=menu.addAction('Do Not Disturb');quiet.setCheckable(True);quiet.setChecked(self.state.get('do_not_disturb',False));quiet.toggled.connect(lambda v:self.set_preference('do_not_disturb',v))
        muted=menu.addAction('Mute Desktop Sounds');muted.setCheckable(True);muted.setChecked(not self.state.get('sounds_enabled',True));muted.toggled.connect(lambda v:(self.set_preference('sounds_enabled',not v),self.sound_theme.stop() if v else None))
        menu.addSeparator();menu.addAction('Search Classic…',self.launch_palette);menu.addAction('Notifications…',self.notifications);menu.addAction('Sound Output…',lambda:self.launch('Sound'));menu.addAction('Wi-Fi & Network…',lambda:self.launch('Network'))
        menu.addAction('Show / Restore Desktop',self.show_desktop);menu.addAction('Save Screenshot',self.capture_desktop)
        more=menu.addMenu('More Options')
        more.addAction('Appearance Manager…',self.appearance);more.addAction('Mouse…',lambda:self.launch('Mouse'));more.addAction('Wallpapers…',lambda:self.launch('Wallpapers'));more.addAction('Show Control Strip',lambda:self.native_strip.show() if self.native_strip else self.diagnostics());more.addAction('Full Screen',self.fullscreen)
        self.window_menu(self.top_bar.switch_menu);more.addMenu(self.top_bar.switch_menu).setText('Windows')
        self.special_menu();more.addMenu(self.top_bar.special).setText('Desktop Actions')
        clock=more.addMenu('Clock')
        for title,key,default in [('24-hour Clock','clock_24',False),('Show Day in Clock','clock_date',True),('Show Seconds','clock_seconds',False)]:
            a=clock.addAction(title);a.setCheckable(True);a.setChecked(self.state.get(key,default));a.toggled.connect(lambda v,k=key:self.set_preference(k,v))
    def network_menu(self,menu):
        from PySide6.QtNetwork import QNetworkInterface
        menu.clear();menu.addAction('Wi-Fi & Network…',lambda:self.launch('Network'));menu.addSeparator();menu.addAction('Network interfaces').setEnabled(False);menu.addSeparator();found=False
        for interface in QNetworkInterface.allInterfaces():
            flags=interface.flags()
            if flags & QNetworkInterface.IsLoopBack:continue
            addresses=[entry.ip().toString() for entry in interface.addressEntries()]
            up=bool(flags & QNetworkInterface.IsUp);item=menu.addMenu(interface.humanReadableName()+(' · enabled' if up else ' · disabled'))
            for address in addresses[:5]:item.addAction(address).setEnabled(False)
            if not addresses:item.addAction('No address assigned').setEnabled(False)
            found=True
        if not found:menu.addAction('No interfaces found').setEnabled(False)
        menu.addSeparator();menu.addAction('Link status does not verify Internet access').setEnabled(False)
    def handle_strip_request(self,program,args):
        if not isinstance(program,str) or not isinstance(args,list) or any(not isinstance(a,str) for a in args):return
        if program=='macaque-dialog':
            from shiboken6 import wrapInstance
            dialog=wrapInstance(int(args[0]),QDialog);dialog.setProperty('macaqueEmbedded',True)
            host=EmbeddedDialog(dialog);size=dialog.sizeHint();frame=self.window(dialog.windowTitle() or 'Control Strip',host,(min(1000,max(420,size.width()+20)),min(740,max(300,size.height()+55))))
            def finished(result):
                host.finish();frame.hide();frame.deleteLater()
            dialog.finished.connect(finished);return frame
        if program=='macaque-app':return self.launch(args[0]) if args else None
        if program in ('macaque-folder','xdg-open'):
            target=args[0] if args else str(self.disk.root)
            if target=='applications:/':return self.launch('Applications')
            if target=='trash:/':return self.window('Trash',Trash(self),(530,340))
            path=Path(target).expanduser()
            if path.exists():return self.open_item(path)
            return self.text_window('Folder unavailable','This location does not exist:\n'+str(path))
        if program=='systemsettings':
            module=args[0] if args else ''
            if module in ('kcm_pulseaudio',):return self.launch('Sound')
            if module in ('kcm_kscreen','kcm_brightness'):return self.launch('Display')
            if module in ('kcm_networkmanagement','kcm_bluetooth'):return self.launch('Network')
            if module=='kcm_clock':return self.calendar()
            return self.appearance()
        if program in ('filelight','partitionmanager'):return self.launch('Storage')
        if program in ('plasma-systemmonitor','ksysguard'):return self.launch('System Monitor')
        if program=='nmcli':return self.launch('Network')
        if program=='brightnessctl':return self.launch('Display')
        if program in ('wpctl','pactl'):
            allowed = (program=='wpctl' and len(args)==3 and args[0]=='set-mute' and args[1] in ('@DEFAULT_AUDIO_SINK@','@DEFAULT_AUDIO_SOURCE@') and args[2]=='toggle') or (program=='pactl' and len(args)==3 and args[0] in ('set-sink-mute','set-source-mute') and args[1] in ('@DEFAULT_SINK@','@DEFAULT_SOURCE@') and args[2]=='toggle')
            if allowed:
                try:
                    result=subprocess.run([program,*args],capture_output=True,text=True,timeout=2)
                    if result.returncode:return self.text_window('Sound unavailable',result.stderr or 'The host audio service rejected the request.')
                except (OSError,subprocess.TimeoutExpired) as ex:return self.text_window('Sound unavailable',str(ex))
                return None
        if program=='loginctl':return self.launch('Battery & Power').content.lock()
        return self.text_window('Not available inside Macaque',program+' is not an included Macaque application.\n\nNo host program was launched.')
    def persist(self):
        try:
            theme=self.state.get('lock_theme','Match desktop')
            resolved=self.state.get('mode','classic') if theme=='Match desktop' else theme.lower()
            target=Path(os.environ.get('XDG_CONFIG_HOME',str(Path.home()/'.config')))/'macaque'/'lock-theme'
            target.parent.mkdir(parents=True,exist_ok=True)
            tmp=target.with_suffix('.tmp');tmp.write_text(('dark' if resolved=='dark' else 'light')+'\n');tmp.replace(target)
        except OSError:pass
        self.state.update({'stickies':self.stickies,'scraps':self.scraps,'recent':self.recent});Disk.write_json(self.state_path,self.state)
    def apply_mouse(self):
        QApplication.instance().setDoubleClickInterval(self.state.get('double_click_ms',400))
        QApplication.instance().setStartDragDistance(self.state.get('drag_distance',10))
        from mouse_tools import mouse_cursor
        self.setCursor(mouse_cursor(self.state.get('mouse_style','System Default')))
        if self.state.get('mouse_style') in ('Rainbow Wheel','Mac OS X Beachball (Busy)') and not hasattr(self,'beachball_animator'):
            from mouse_tools import BeachballAnimator
            self.beachball_animator=BeachballAnimator(QApplication.instance())
    def transfer_paths(self,paths,target,copy=False):
        # Validate the whole batch before changing any item.
        try:
            target=self.disk.inside(target)
            if target!=self.disk.root:self.disk.editable(target)
            for path in paths:
                path=self.disk.editable(path)
                if path.is_dir() and (target==path or target.is_relative_to(path)):raise ValueError('A folder cannot be placed inside itself.')
            resolved=[Path(p).resolve() for p in paths]
            if any(a!=b and a.is_relative_to(b) for a in resolved for b in resolved):raise ValueError('Select a folder or its contents, rather than both in one drag.')
            for path in paths:(self.disk.copy_to if copy else self.disk.move_to)(path,target)
            self.disk_changed.emit();self.notify('Files copied' if copy else 'Files moved',f'{len(paths)} item(s) → {target.name}',sound=False);self.play_sound('move');return True
        except (OSError,ValueError) as ex:self.error(ex)
    def trash_paths(self,paths):
        try:
            for path in paths:self.disk.editable(path)
            for path in paths:self.disk.trash_item(path)
            self.disk_changed.emit();self.notify('Moved to Trash',f'{len(paths)} item(s). Open Trash to restore them.',sound=False);self.play_sound('trash')
        except (OSError,ValueError) as ex:self.error(ex)
    def new_sticky(self):
        import uuid
        key=uuid.uuid4().hex;self.stickies[key]='';self.persist();return key
    def add_recent(self,path):
        p=str(path);self.recent=[p]+[x for x in self.recent if x!=p];self.recent=self.recent[:12];self.persist()
    def clear_recent_documents(self):
        if not self.recent:return
        answer=QMessageBox.question(self,'Clear Recent Documents',
                 'Remove the list of recently opened documents?\n\nNo files will be deleted.',
                 QMessageBox.Yes|QMessageBox.No,QMessageBox.No)
        if answer==QMessageBox.Yes:
            self.recent=[]
            self.persist()

    def apply_appearance(self):
        self.apply_ui_theme();color=self.state.get('color','#7385b8');color=QColor(color).darker(230).name() if self.state.get('mode','classic')=='dark' else color;pattern=self.state.get('pattern','Solid');pm=QPixmap(8,8);pm.fill(QColor(color));p=QPainter(pm);p.setPen(QColor(color).darker(115))
        if pattern=='Pinstripes':
            for y in (0,4):p.drawLine(0,y,7,y)
        elif pattern=='Dither':
            for x,y in [(0,0),(4,2),(2,4),(6,6)]:p.drawPoint(x,y)
        elif pattern=='Grid':p.drawLine(0,0,7,0);p.drawLine(0,0,0,7)
        p.end();self.area.setBackground(QBrush(pm));self.update_wallpaper();self.persist()
    def update_wallpaper(self):
        name=self.state.get('wallpaper')
        if name not in WALLPAPERS:return
        size=self.area.viewport().size()
        if size.width()<1 or size.height()<1:return
        if getattr(self,'_wallpaper_name',None)!=name:
            self._wallpaper=QPixmap.fromImage(render_wallpaper(name));self._wallpaper_name=name
        pm=self._wallpaper.scaled(size,Qt.KeepAspectRatioByExpanding,Qt.SmoothTransformation)
        pm=pm.copy((pm.width()-size.width())//2,(pm.height()-size.height())//2,size.width(),size.height())
        self.area.setBackground(QBrush(pm))
    def shortcuts(self):
        for shortcut,callback in [('Print',lambda:self.launch('Screenshot')),('Ctrl+Alt+1',lambda:self.switch_workspace(0)),('Ctrl+Alt+2',lambda:self.switch_workspace(1)),('Ctrl+Alt+3',lambda:self.switch_workspace(2)),('Ctrl+Alt+4',lambda:self.switch_workspace(3)),('Ctrl+Alt+L',lambda:self.launch('Battery & Power').content.lock()),('Ctrl+,',self.settings),('Ctrl+Shift+D',self.show_desktop),('Ctrl+Shift+P',self.capture_desktop),('Ctrl+Shift+Left',lambda:self.snap_window('left')),('Ctrl+Shift+Right',lambda:self.snap_window('right')),('F6',self.launch_palette),('Ctrl+Shift+Space',self.launch_palette),('Ctrl+N',lambda:self.launch('Macaque Text')),('Ctrl+O',self.open_dialog),('Ctrl+S',self.save_active),('Ctrl+Shift+S',lambda:self.save_active(True)),('Ctrl+W',self.close_active),('Ctrl+Q',self.close),('Ctrl+F',self.find),('F11',self.fullscreen),('Ctrl+I',self.info_active)]:
            action=QAction(self);action.setShortcut(QKeySequence(shortcut));action.triggered.connect(callback);self.addAction(action)
    def clock(self):
        seconds=self.state.get('clock_seconds',False)
        fmt=('HH:mm:ss' if seconds else 'HH:mm') if self.state.get('clock_24',False) else ('h:mm:ss AP' if seconds else 'h:mm AP')
        self.top_bar.clock.setText(QDateTime.currentDateTime().toString(('ddd ' if self.state.get('clock_date',True) else '')+fmt));self.top_bar.refresh_status()
    @staticmethod
    def format_bytes(size):
        for unit in ['bytes','KB','MB','GB','TB']:
            if size<1024:return f'{size:.0f} {unit}' if unit=='bytes' else f'{size:.1f} {unit}'
            size/=1024
    @staticmethod
    def file_date(value):return time.strftime('%b %d, %Y',time.localtime(value))
    def free_space(self):return shutil.disk_usage(self.base).free
    def launch_terminal(self):
        from terminal_app import Terminal
        w=self.window('Terminal',Terminal(self),(900,560));w.content.view.setFocus();return w
    def make_icons(self):
        entries=[('Macaque HD','disk',lambda:self.open_finder(self.disk.root)),('Documents','documents',lambda:self.open_finder(self.disk.root/'Documents')),('Applications','apps',lambda:self.open_finder(self.disk.root/'Applications')),('System Folder','system',lambda:self.open_finder(self.disk.root/'System Folder')),('Trash','trash',lambda:self.window('Trash',Trash(self),(530,340)))]
        entries.insert(-1,('Terminal','terminal',self.launch_terminal))
        if installer_available():entries.insert(-1,('Install Macaque Classic','disk',self.launch_installer))
        for title,kind,callback in entries:
            b=DesktopIcon(self,self.area.viewport());b.setProperty('iconKey',title);b.setProperty('dropTarget','trash' if title=='Trash' else str(self.disk.root/('Documents' if title=='Documents' else 'Desktop')) if title=='Documents' else str(self.disk.root) if title=='Macaque HD' else None);b.setText(title);b.setIcon(icon(kind));b.setToolButtonStyle(Qt.ToolButtonTextUnderIcon);b.setIconSize(QSize(48,48));b.setFixedSize(128,86);b.setStyleSheet('QToolButton {background:transparent;color:white;border:0;font-weight:bold;padding:3px;} QToolButton:hover {background:#ffffff20;border:1px dotted #eee;} QToolButton:checked,QToolButton:pressed {background:palette(highlight);color:palette(highlighted-text);border:1px solid palette(highlight);} QToolButton:focus {outline:none;border:1px dotted palette(highlight);}');b.setToolTip('Double-click to open');b.installEventFilter(self);b.setProperty('desktopCallback',callback);b.setContextMenuPolicy(Qt.CustomContextMenu);b.customContextMenuRequested.connect(lambda pos,button=b,t=title,fn=callback:self.fixed_icon_menu(button,t,fn,pos));self.icons.append(b);b.show()
    def eventFilter(self,watched,event):
        from PySide6.QtCore import QEvent,QRect
        from shiboken6 import isValid
        if not hasattr(self,'icons') or not isValid(self.area):return False
        surfaces=[self.area.viewport()]+list(getattr(getattr(self,'secondary_displays',None),'surfaces',{}).values())
        if watched in surfaces:
            if event.type() in (QEvent.DragEnter,QEvent.DragMove,QEvent.Drop) and event.mimeData().hasFormat('application/x-macaque-desktop-icon'):
                manager=getattr(self,'secondary_displays',None)
                if manager:
                    if event.type()!=QEvent.Drop or manager.drop_icon(bytes(event.mimeData().data('application/x-macaque-desktop-icon')).decode(),watched,event.position().toPoint()):
                        event.acceptProposedAction();return True
                event.ignore();return True
            if event.type()==QEvent.MouseButtonRelease and event.button()==Qt.RightButton:
                self.clear_desktop_selection_band()
                self.desktop_context(event.position().toPoint(),surface=watched);event.accept();return True
            if event.type()==QEvent.ContextMenu:
                from PySide6.QtGui import QContextMenuEvent
                if event.reason()!=QContextMenuEvent.Mouse:self.desktop_context(event.pos(),surface=watched)
                event.accept();return True
            if event.type() in (QEvent.DragEnter,QEvent.DragMove) and paths_from(event.mimeData()):event.acceptProposedAction();return True
            if event.type()==QEvent.Drop and paths_from(event.mimeData()):
                self.transfer_paths(paths_from(event.mimeData()),self.disk.root/'Desktop',bool(event.modifiers()&Qt.ControlModifier));event.acceptProposedAction();return True
            if event.type()==QEvent.MouseButtonPress and event.button()==Qt.LeftButton:
                self.clear_desktop_selection_band()
                self.selection_surface=watched
                # Screen geometry plus local pointer coordinates avoids relying on
                # Wayland's unsupported global top-level window positions.
                self.selection_origin=self.desktop_pointer(watched,event.position().toPoint())
                self.selection_bands={}
                self.selection_initial={b for b in self.icons+self.desktop_extras if b.isChecked()} if event.modifiers()&(Qt.ControlModifier|Qt.ShiftModifier) else set()
                for b in self.icons+self.desktop_extras:b.setChecked(b in self.selection_initial)
                for surface in surfaces:
                    band=QRubberBand(QRubberBand.Rectangle,surface);self.selection_bands[surface]=band
                return True
            if event.type()==QEvent.MouseMove and self.selection_origin is not None and getattr(self,'selection_surface',None) is watched:
                rect=QRect(self.selection_origin,self.desktop_pointer(watched,event.position().toPoint())).normalized()
                for surface,band in self.selection_bands.items():
                    origin=self.desktop_pointer(surface,QPoint())
                    local=rect.translated(-origin).intersected(surface.rect())
                    band.setGeometry(local);band.setVisible(not local.isEmpty())
                origin=self.desktop_pointer(self.area.viewport(),QPoint())
                for b in self.icons+self.desktop_extras:b.setChecked(b in self.selection_initial or rect.intersects(b.geometry().translated(self.desktop_pointer(b.parentWidget(),QPoint()))))
                return True
            if event.type()==QEvent.MouseButtonRelease and self.selection_origin is not None:
                self.clear_desktop_selection_band();return True
            if event.type() in (QEvent.UngrabMouse,QEvent.Hide) and getattr(self,'selection_surface',None) is watched:
                self.clear_desktop_selection_band()
        if watched in self.icons+self.desktop_extras and event.type()==QEvent.MouseButtonDblClick:
            
            if not self.state.get('single_click',False):watched.property('desktopCallback')()
            else:watched.setProperty('suppressSingle',True)
            return True
        if watched in self.icons+self.desktop_extras and event.type()==QEvent.KeyPress and event.key() in (Qt.Key_Return,Qt.Key_Enter):watched.property('desktopCallback')();return True
        return super().eventFilter(watched,event)
    def desktop_pointer(self,surface,pos):
        handle=surface.window().windowHandle()
        screen=handle.screen() if handle else QApplication.primaryScreen()
        offset=surface.mapTo(surface.window(),QPoint())
        return screen.geometry().topLeft()+offset+pos
    def clear_desktop_selection_band(self):
        self.selection_band.hide()
        for band in getattr(self,'selection_bands',{}).values():
            from shiboken6 import isValid
            if isValid(band):band.hide();band.deleteLater()
        self.selection_bands={};self.selection_origin=None;self.selection_surface=None
    def arrange_icons(self):
        viewport=self.area.viewport()
        for i,b in enumerate(self.icons):b.move(max(0,viewport.width()-140),max(10,viewport.height()-98) if i==len(self.icons)-1 else 15+i*98)
        for i,b in enumerate(self.desktop_extras):b.move(15+(i//6)*130,15+(i%6)*98)
        manager=getattr(self,'secondary_displays',None)
        if manager:manager.restore_icons()
        positions=self.state.get('icon_positions',{})
        for b in self.icons+self.desktop_extras:
            pos=positions.get(b.property('iconKey'))
            if pos:b.move(max(0,min(b.parentWidget().width()-b.width(),pos[0])),max(0,min(b.parentWidget().height()-b.height(),pos[1])))
    def resizeEvent(self,e):
        super().resizeEvent(e)
        if hasattr(self,'area'):QTimer.singleShot(0,self.arrange_icons);QTimer.singleShot(0,self.update_wallpaper)
        if self.saver:self.saver.setGeometry(self.area.viewport().rect())
    def refresh_desktop(self):
        count=len(self.disk.trash_items());self.icons[-1].setText(f'Trash ({count})' if count else 'Trash');self.icons[-1].setIcon(icon('trash-full' if count else 'trash'))
        for button in self.desktop_extras:button.removeEventFilter(self);button.hide();button.deleteLater()
        self.desktop_extras=[]
        for path in sorted((self.disk.root/'Desktop').iterdir())[:36]:
            b=DesktopIcon(self,self.area.viewport());b.setProperty('iconKey',str(path.relative_to(self.disk.root)));b.setProperty('filePath',str(path));b.setProperty('dropTarget',str(path) if path.is_dir() else None);b.setText(path.name);b.setIcon(icon('folder' if path.is_dir() else 'note'));b.setIconSize(QSize(48,48));b.setToolButtonStyle(Qt.ToolButtonTextUnderIcon);b.setFixedSize(125,86);b.setStyleSheet('QToolButton {background:transparent;color:white;border:0;font-weight:bold;} QToolButton:hover {background:#ffffff20;border:1px dotted white;} QToolButton:checked,QToolButton:pressed {background:palette(highlight);color:palette(highlighted-text);border:1px solid palette(highlight);} QToolButton:focus {outline:none;border:1px dotted palette(highlight);}');b.setProperty('desktopCallback',lambda p=path:self.open_item(p));b.installEventFilter(self);b.setContextMenuPolicy(Qt.CustomContextMenu);b.customContextMenuRequested.connect(lambda pos,p=path,button=b:self.desktop_item_menu(button,p,pos));self.desktop_extras.append(b);b.show()
        from classic_files import metadata,is_alias,LABELS
        for button in self.desktop_extras:
            path=Path(button.property('filePath'));data=metadata(self,path)
            from linux_apps import SUFFIX,shortcut_entry,app_icon
            if path.suffix==SUFFIX:
                entry=shortcut_entry(path)
                button.setText('↗ '+(entry['name'] if entry else path.stem))
                if entry:button.setIcon(app_icon(entry))
            if is_alias(path):button.setText('↗ '+path.stem)
            if data.get('icon'):
                from PySide6.QtGui import QIcon
                button.setIcon(QIcon(data['icon']))
            color=LABELS.get(data.get('label'))
            if color:button.setStyleSheet(button.styleSheet()+' QToolButton {color:'+color+';}')
        if hasattr(self,'removable'):
            for drive in self.removable.disks:
                for volume in drive['volumes']:
                    b=DesktopIcon(self,self.area.viewport());b.setProperty('iconKey','usb:'+volume['device']);b.setText(volume['name']);b.setIcon(icon('disk'));b.setIconSize(QSize(48,48));b.setToolButtonStyle(Qt.ToolButtonTextUnderIcon);b.setFixedSize(125,86);b.setStyleSheet('QToolButton {background:transparent;color:white;border:0;font-weight:bold;} QToolButton:hover {background:#ffffff20;border:1px dotted white;}');b.setToolTip('Removable drive · double-click for mount/eject controls');b.setProperty('desktopCallback',lambda v=volume:self.open_finder(v['mounts'][0]) if v['mounts'] else self.launch('USB Drives'));b.setContextMenuPolicy(Qt.CustomContextMenu);b.customContextMenuRequested.connect(lambda pos,v=volume,button=b:self.volume_menu(v,button,pos));b.installEventFilter(self);self.desktop_extras.append(b);b.show()
        self.arrange_icons()
        self.update_icon_visibility()
        if self.strip:self.strip.raise_()
    def volume_menu(self,volume,button,pos):
        menu=QMenu(self)
        menu.addAction('Open',lambda:self.open_finder(volume['mounts'][0]) if volume['mounts'] else self.launch('USB Drives'))
        def eject():
            panel=self.launch('USB Drives').content;panel.eject_volume(volume)
        menu.addAction('Safely Eject…',eject);menu.addAction('Drive Controls…',lambda:self.launch('USB Drives'));menu.exec(button.mapToGlobal(pos))
    def desktop_context(self,pos,surface=None):
        menu=self.file_context_menu([],self.disk.root/'Desktop');menu.addSeparator();menu.addAction('New Sticky',lambda:self.launch('Macaque Notes'));menu.addAction('Clean Up Desktop',self.clean_up_icons);menu.addAction('Refresh',self.refresh_desktop);menu.addSeparator();menu.addAction('Wallpapers…',lambda:self.launch('Wallpapers'));menu.addAction('Appearance…',self.appearance);menu.addAction('Mouse…',lambda:self.launch('Mouse'));menu.addAction('Setup Assistant…',lambda:self.launch('Setup Assistant'));menu.addAction('Accessibility…',lambda:self.launch('Accessibility'));menu.addAction('Software Center…',lambda:self.launch('Software Center'));menu.addAction('Lock & Sleep…',lambda:self.launch('Lock & Sleep'));menu.addAction('Settings…',self.settings);menu.exec((surface if surface is not None else self.area.viewport()).mapToGlobal(pos))
    def clean_up_icons(self):self.state['icon_positions']={};self.state['icon_monitors']={};manager=getattr(self,'secondary_displays',None);manager.restore_icons() if manager else None;self.persist();self.arrange_icons()
    def new_desktop_folder(self):
        name,ok=QInputDialog.getText(self,'New Desktop Folder','Name:',text='untitled folder')
        if ok:self.operation(lambda:self.disk.new_folder(self.disk.root/'Desktop',name))
    def desktop_item_menu(self,button,path,pos):
        if not button.isChecked():
            for icon_button in self.desktop_extras:icon_button.setChecked(False)
            button.setChecked(True)
        paths=[Path(b.property('filePath')) for b in self.desktop_extras if b.isChecked()]
        menu=self.file_context_menu(paths or [path],self.disk.root/'Desktop');menu.exec(button.mapToGlobal(pos))
    def active(self):
        w=self.area.activeSubWindow();return w.content if w else None
    def active_changed(self,w):
        name=getattr(w.content,'app_name','Macaque Files') if w else 'Macaque Files';self.top_bar.buttons[1].setText(name);self.top_bar.buttons[1].setIcon(icon(app_kind(name)));self.top_bar.buttons[1].setToolTip((w.windowTitle()+' · ' if w else '')+name);self.top_bar.update_layout()
        for win in self.area.subWindowList():win.bar.update()
    def window(self,title,content,size=(620,420)):
        window=Window(self,title,content,size);count=len(self.area.subWindowList());window.move(35+((count-1)%8)*27,35+((count-1)%7)*27)
        if self.state.get('center_windows',False):window.move(max(0,(self.area.viewport().width()-window.width())//2),max(0,(self.area.viewport().height()-window.height())//2))
        if not self.area.native:QTimer.singleShot(0,window.start_open_animation)
        self.top_bar.refresh_status();self.play_sound('open')
        if self.strip:self.strip.raise_()
        return window
    def open_finder(self,path):
        path=Path(path)
        for w in self.area.subWindowList():
            if isinstance(w.content,Finder) and w.content.path.resolve()==path.resolve():
                self.activate_window(w);return w
        view=Finder(self,path);w=self.window('Macaque Files',view,(940,540))
        from classic_files import restore
        restore(view);return w
    def open_item(self,path):
        path=Path(path)
        from linux_apps import SUFFIX,open_shortcut
        if path.suffix==SUFFIX:return open_shortcut(self,path)
        from classic_files import is_alias,resolve_alias
        if is_alias(path):
            try:
                target=resolve_alias(self,path)
                return self.open_item(target) if target else None
            except (OSError,ValueError,KeyError) as ex:return self.error(ex)
        if path.name.endswith('.app') and path.stem in APP_NAMES+CONTROL_PANELS:return self.launch(path.stem)
        if path.is_dir():return self.open_finder(path)
        return self.open_document(path)
    def open_document(self,path):
        try:
            path=Path(path)
            from linux_apps import SUFFIX,open_shortcut
            if path.suffix==SUFFIX:return open_shortcut(self,path)
            from classic_files import is_alias,metadata
            if is_alias(path):return self.open_item(path)
            if metadata(self,path).get('stationery'):
                path=self.disk.duplicate(path)
                self.disk_changed.emit()
            if path.suffix.lower() in ('.flatpakref','.flatpak'):
                return self.launch('Flatpak Apps')
            if path.suffix.lower()=='.zip':
                view=ArchiveViewer(self);view.load(path);return self.window(path.name,view,(680,450))
            if path.suffix.lower() in ('.wav','.mp3','.ogg','.flac','.mp4','.webm','.mkv'):
                view=MediaPlayer(self);view.load(path);return self.window(path.name,view,(700,500))
            if path.suffix.lower() in ('.png','.jpg','.jpeg','.webp','.bmp','.gif','.svg'):
                if path.stat().st_size>25*1024*1024:raise ValueError('The image is larger than the 25 MB viewer limit.')
                return self.window(path.name,ImageViewer(self,path),(760,540))
            if path.stat().st_size>3*1024*1024:raise ValueError('Macaque Text opens documents up to 3 MB.')
            view=SimpleText(self,path);self.add_recent(path);return self.window(path.name,view,(660,480))
        except (OSError,UnicodeError,ValueError) as ex:self.error(ex)
    def open_dialog(self):
        path,_=QFileDialog.getOpenFileName(self,'Open Text Document',str(self.disk.root/'Documents'),'Text (*.txt *.md *.log);;All files (*)')
        if path:self.open_document(path)
    def error(self,ex):self.play_sound('error');QMessageBox.warning(self,'Macaque Classic',str(ex))
    def operation(self,fn,sound='save'):
        try:result=fn();self.disk_changed.emit();self.play_sound(sound);return result
        except (OSError,ValueError,KeyError) as ex:self.error(ex)
    def launch(self,name,key=None):
        if name=='Macaque Sherlock':name='Macaque Search'
        if name in ('System Profiler','Extensions Manager','Disk Utility'):
            from classic_utilities import SystemProfiler,ExtensionsManager,DiskUtility
            cls={'System Profiler':SystemProfiler,'Extensions Manager':ExtensionsManager,'Disk Utility':DiskUtility}[name]
            for w in self.area.subWindowList():
                if isinstance(w.content,cls):self.activate_window(w);return w
            return self.window(name,cls(self),(760,560))

        if name in ('Chess','Teapot Studio'):
            if name=='Chess':from chess_app import Chess as cls
            else:from teapot import Teapot as cls
            if name=='Chess':
                for w in self.area.subWindowList():
                    if isinstance(w.content,cls):self.activate_window(w);return w
            return self.window(name,cls(self),(610,660) if name=='Chess' else (690,540))
        if name in ('Setup Assistant','Accessibility','Software Center','Lock & Sleep'):
            from finish_panels import SetupAssistant,Accessibility,SoftwareCenter,LockSleep
            cls={'Setup Assistant':SetupAssistant,'Accessibility':Accessibility,'Software Center':SoftwareCenter,'Lock & Sleep':LockSleep}[name]
            for w in self.area.subWindowList():
                if isinstance(w.content,cls):self.activate_window(w);return w
            return self.window(name,cls(self),(820,640))

        if name in ('Touchpad','Displays','Power Profiles','Bluetooth','Audio Devices','Recovery & Diagnostics','Installer Status'):
            from reliability_panels import Touchpad,Displays,PowerProfiles,Bluetooth,AudioDevices,Diagnostics,InstallerStatus
            cls={'Touchpad':Touchpad,'Displays':Displays,'Power Profiles':PowerProfiles,'Bluetooth':Bluetooth,'Audio Devices':AudioDevices,'Recovery & Diagnostics':Diagnostics,'Installer Status':InstallerStatus}[name]
            for window in self.area.subWindowList():
                if isinstance(window.content,cls):self.activate_window(window);return window
            return self.window(name,cls(self),(780,650))
        if name in ('Screenshot','Laptop Controls'):
            from screenshots import Screenshots
            from laptop_controls import LaptopControls
            cls=Screenshots if name=='Screenshot' else LaptopControls
            target=self.area.activeSubWindow()
            for window in self.area.subWindowList():
                if isinstance(window.content,cls):
                    if name=='Screenshot' and target is not window:window.content.target=target
                    self.activate_window(window);return window
            panel=Screenshots(self,target) if name=='Screenshot' else LaptopControls(self)
            return self.window(name,panel,(690,510))
        if name in ('Macaque Web','Workspaces','Welcome Center'):
            if name=='Macaque Web':
                from browser_app import Browser
                cls,size=Browser,(1050,690)
            else:cls,size={'Workspaces':(WorkspaceOverview,(1060,440)),'Welcome Center':(Welcome,(690,560))}[name]
            for w in self.area.subWindowList():
                if isinstance(w.content,cls):self.activate_window(w);return w
            return self.window(name,cls(self),size)
        if name=='Downloads':
            for w in self.area.subWindowList():
                if isinstance(w.content,Downloads):self.activate_window(w);return w
            return self.window('Downloads',Downloads(self),(750,370))
        if name in ('Flatpak Apps','Classic Mac Apps'):
            size=(720,560) if name=='Flatpak Apps' else (650,600)
            cls=FlatpakApps if name=='Flatpak Apps' else ClassicMacApps
            for w in self.area.subWindowList():
                if isinstance(w.content,cls):self.activate_window(w);return w
            return self.window(name,cls(self),size)
        if name in ('Macaque Search','Backup & Recovery'):
            if name=='Backup & Recovery':
                from backup import Backups
                cls,size=Backups,(600,400)
            else:cls,size=ClassicSearch,(660,510)
            for w in self.area.subWindowList():
                if isinstance(w.content,cls):
                    self.activate_window(w)
                    if name=='Macaque Search':w.content.input.setFocus()
                    return w
            w=self.window(name,cls(self),size)
            if name=='Macaque Search':w.content.input.setFocus()
            return w
        if name=='Classic Sounds':return self.window('Classic Sounds',SoundPreferences(self),(560,570))
        if name=='Settings':return self.settings()
        if name=='Notifications':return self.notifications()
        extra={'Macaque Paint':(Paint,(850,610)),'Tasks':(Tasks,(460,480)),'Clockwork':(Clockwork,(480,440)),'Media Player':(MediaPlayer,(700,500)),'Archive Viewer':(ArchiveViewer,(650,440)),'Character Map':(Characters,(600,400)),'Wallpapers':(Wallpapers,(740,540)),'Mouse':(MousePreferences,(550,540))}
        if name in extra:
            cls,size=extra[name]
            # One saved Tasks instance avoids competing autosaves.
            if name=='Tasks':
                for w in self.area.subWindowList():
                    if isinstance(w.content,cls):self.activate_window(w);return w
            return self.window(name,cls(self),size)
        if name in CREATIVE_APPS:
            if not hasattr(self,'creative_apps'):self.creative_apps=CreativeApps(self)
            return self.creative_apps.launch(name)
        if name in ('Battery & Power','USB Drives','Software Update'):
            from power_panel import PowerPanel
            from removable_drives import RemovableDrives
            from update_panel import Updates
            cls={'Battery & Power':PowerPanel,'USB Drives':RemovableDrives,'Software Update':Updates}[name]
            for w in self.area.subWindowList():
                if isinstance(w.content,cls):self.activate_window(w);return w
            return self.window(name,cls(self),(820,590))
        if name=='Terminal':return self.launch_terminal()
        if name=='Applications':return self.window('Macaque Applications',AppHub(self),(730,500))
        if name=='Macaque Files':return self.open_finder(self.disk.root)
        for title,cls in [('Sound',Sound),('Network',Network),('Storage',Storage),('System Monitor',Monitor),('Display',Display)]:
            if name==title:return self.window(title,cls(self),(780,500) if title=='Network' else (590,390))
        if name=='Macaque Text':return self.window('Untitled',SimpleText(self),(650,460))
        if name=='Macaque Notes':
            if key:
                for win in self.area.subWindowList():
                    if isinstance(win.content,Sticky) and win.content.key==key:self.activate_window(win);return win
            return self.window('Macaque Notes',Sticky(self,key),(330,270))
        if name=='Calculator':return self.window(name,Calculator(self),(310,360))
        if name=='Macaque Search':return self.window(name,Sherlock(self),(600,400))
        if name=='Macaque Tiles':return self.window(name,Puzzle(self),(330,350))
        if name=='Macaque Clips':return self.window(name,Scrapbook(self),(530,430))
        if name=='Memory':return self.memory()
        if name=='Desktop Disk':return self.text_window('Desktop Disk',f'Macaque HD lives at:\n{self.disk.root}\n\nAvailable: {self.format_bytes(self.free_space())}')
        if name=='Sound & Devices':return self.launch('Sound')
        if name=='Screen Saver':return self.screensaver()
        if name=='Appearance':return self.appearance()
        if name=='Date & Time':return self.calendar()
        if name=='Help Center':
            browser=QTextBrowser();browser.setHtml(HELP);return self.window('Macaque Help',browser,(720,540))
        if name=='About This Computer':return self.about()
    def replay_welcome(self):
        from welcome_animation import WelcomeAnimation
        if getattr(self,'welcome_intro',None) and self.welcome_intro.isVisible():return self.welcome_intro.raise_()
        self.welcome_intro=WelcomeAnimation(self,replay=True);self.welcome_intro.showFullScreen();return self.welcome_intro
    def system_menu(self):
        menu=self.top_bar.system;menu.clear();menu.addAction('About This Computer',self.about);menu.addAction('Welcome Center…',lambda:self.launch('Welcome Center'));menu.addAction('Replay Welcome…',self.replay_welcome);menu.addSeparator()
        apps=menu.addMenu('Applications')
        for name in APP_NAMES:apps.addAction(icon(app_kind(name)),name,lambda checked=False,n=name:self.launch(n))
        from linux_apps import populate_menu
        populate_menu(self,apps)
        menu.addAction('Setup Assistant…',lambda:self.launch('Setup Assistant'));menu.addAction('Accessibility…',lambda:self.launch('Accessibility'));menu.addAction('Software Center…',lambda:self.launch('Software Center'));menu.addAction('Lock & Sleep…',lambda:self.launch('Lock & Sleep'));menu.addAction('Settings…',self.settings);menu.addAction('Backup & Recovery…',lambda:self.launch('Backup & Recovery'));menu.addAction('Notifications…',self.notifications);menu.addAction('Control Panels…',self.control_panels)
        recent=menu.addMenu('Recent Documents')
        for path in self.recent:
            action=recent.addAction(Path(path).name,lambda checked=False,p=path:self.open_document(p));action.setEnabled(Path(path).exists())
        if not self.recent:recent.addAction('No recent documents').setEnabled(False)
        else:
            recent.addSeparator()
            recent.addAction('Clear Recent Documents…',self.clear_recent_documents)
        sticky=menu.addMenu('Macaque Notes');sticky.addAction('New Sticky',lambda:self.launch('Macaque Notes'))
        for key,text in self.stickies.items():sticky.addAction(text[:30].replace('\n',' ') or 'Untitled sticky',lambda checked=False,k=key:self.launch('Macaque Notes',key=k))
        menu.addSeparator();self.add_power_actions(menu)
        if os.environ.get('MACAQUE_NATIVE_SESSION')!='1' or os.environ.get('MACAQUE_PREVIEW_SESSION')=='1':menu.addSeparator();menu.addAction('Quit Desktop Preview',self.close)
    def add_power_actions(self,menu):
        for label,action in [('Shut Down…','poweroff'),('Restart…','reboot'),('Log Out…','logout')]:menu.addAction(label,lambda checked=False,a=action:self.session_action(a))
    def session_action(self,action):
        from session_actions import request
        return request(self,action)
    def application_menu(self):
        menu=self.top_bar.appmenu;menu.clear();current=self.active();name=getattr(current,'app_name','Macaque Files');menu.addAction('About '+name,lambda:self.text_window('About '+name,f'{name}\nPart of Macaque Classic {VERSION}\n\nSee Help for keyboard shortcuts and usage.'))
        menu.addAction('Hide Window',lambda:self.area.activeSubWindow().showMinimized() if self.area.activeSubWindow() else None);menu.addAction('Close Window',self.close_active)
    def file_menu(self):
        m=self.top_bar.file;m.clear();content=self.active();m.addAction('New Text Document',lambda:self.launch('Macaque Text'));m.addAction('Open…',self.open_dialog)
        if isinstance(content,Finder):m.addAction('New Folder…',content.new_folder);m.addAction('Get Info',content.info);m.addSeparator();m.addAction('Rename…',content.rename_selected);m.addAction('Duplicate',content.duplicate_selected);m.addAction('Move to Trash',content.trash_selected)
        if isinstance(content,SimpleText):m.addSeparator();m.addAction('Save',content.save);m.addAction('Save As…',lambda:content.save(True))
        if isinstance(content,Finder) and not content.managed:
            for action in m.actions():
                if action.text() in ('New Folder…','Rename…','Duplicate','Move to Trash'):action.setEnabled(False)
        m.addSeparator();m.addAction('Close Window',self.close_active)
    def edit_menu(self):
        m=self.top_bar.edit;m.clear();current=self.active();editor=getattr(current,'editor',None)
        if isinstance(current,Finder):
            copy=m.addAction('Copy Items',lambda:self.copy_items(current.selected_paths()));copy.setEnabled(bool(current.selected_paths()));m.addAction('Select All Items',lambda:(current.icons if current.mode=='icons' else current.list).selectAll())
            paste=m.addAction('Paste Item',lambda:self.paste_items(current.path));paste.setEnabled(self.can_paste(current.path))
            m.addSeparator()
        for label,method in [('Undo','undo'),('Redo','redo'),('Cut','cut'),('Copy','copy'),('Paste','paste'),('Select All','selectAll')]:
            action=m.addAction(label,lambda checked=False,name=method,e=editor:getattr(e,name)() if e else None);action.setEnabled(editor is not None)
        m.addSeparator();m.addAction('Find…',self.find)
    def view_menu(self):
        m=self.top_bar.view;m.clear();current=self.active()
        if isinstance(current,Finder):
            from classic_files import clean_up
            m.addAction('Switch Icon / List View',current.toggle_view);m.addAction('Enclosing Folder',current.go_up);m.addAction('Clean Up Folder Icons',lambda:clean_up(current))
            spatial=m.addAction('Spatial Folders');spatial.setCheckable(True);spatial.setChecked(self.state.get('spatial_folders',True));spatial.toggled.connect(lambda value:self.set_preference('spatial_folders',value))
        m.addAction('Dark Mode' if self.state.get('mode','classic')!='dark' else 'Light Mode',self.toggle_dark);m.addAction('Search & Launch…',self.launch_palette);m.addAction('Clean Up Desktop',self.clean_up_icons);m.addAction('Appearance…',self.appearance);m.addSeparator();m.addAction('Show Control Strip',lambda:self.native_strip.show() if self.native_strip else self.diagnostics());m.addAction('Full Screen',self.fullscreen)
    def special_menu(self):
        m=self.top_bar.special;m.clear();m.addAction('Empty Trash…',self.empty_trash);m.addAction('Manage Macaque Notes…',self.manage_stickies);m.addSeparator();m.addAction('Screen Saver Preview',self.screensaver);m.addAction('Restart Desktop…',self.restart);m.addAction('Quit Desktop',self.close)
    def window_menu(self,target=None):
        m=target or self.top_bar.windows;m.clear();active=self.area.activeSubWindow();shade=m.addAction('Unroll Active Window' if active and active.shaded else 'Roll Up Active Window',lambda: self.area.activeSubWindow().shade() if self.area.activeSubWindow() else None);shade.setEnabled(active is not None);m.addAction('Cascade Windows',self.area.cascadeSubWindows);m.addAction('Tile Windows',self.area.tileSubWindows);spaces=m.addMenu('Workspaces');self.workspace_menu(spaces);m.addAction('Snap Active Left',lambda:self.snap_window('left'));m.addAction('Snap Active Right',lambda:self.snap_window('right'));m.addAction('Show / Restore Desktop',self.show_desktop);m.addAction('Tab Active Window to Desktop',lambda:self.desktop_tabs.attach(self.area.activeSubWindow()) if self.area.activeSubWindow() else None);m.addSeparator()
        for window in self.area.subWindowList():
            action=m.addAction(self.workspace_names()[window.property('workspace') or 0]+' / '+window.windowTitle(),lambda checked=False,w=window:self.activate_window(w));action.setCheckable(True);action.setChecked(window==self.area.activeSubWindow());action.setData(window)
    def save_active(self,save_as=False):
        content=self.active()
        if isinstance(content,SimpleText):content.save(save_as)
    def close_active(self):
        w=self.area.activeSubWindow()
        if w:w.close()
    def info_active(self):
        content=self.active()
        if isinstance(content,Finder):content.info()
    def find(self):
        content=self.active()
        if isinstance(content,SimpleText):content.find()
        else:self.launch('Macaque Search')
    def fullscreen(self):
        if os.environ.get('MACAQUE_NATIVE_SESSION')=='1':return self.text_window('Creative Session display','Wayland manages display sizing. Use Alt+Tab to switch native apps; the Classic desktop stays behind them.')
        self.showNormal() if self.isFullScreen() else self.showFullScreen()
    def get_info(self,path):
        from classic_files import info_panel
        try:return self.window('Get Info — '+Path(path).name,info_panel(self,path),(480,480))
        except (OSError,ValueError) as ex:self.error(ex)
    def text_window(self,title,text,size=(490,340)):
        box=QTextEdit();box.setReadOnly(True);box.setPlainText(text);return self.window(title,box,size)
    def about(self):
        from html import escape
        from classic_utilities import local_hardware
        info=local_hardware()
        panel=QWidget();layout=QHBoxLayout(panel)
        picture=QLabel();picture.setPixmap(icon('macaque-round',100).pixmap(100,100));layout.addWidget(picture)
        body=QLabel(
            f'<h2>Macaque Classic {escape(VERSION)}</h2><b>Macaque Desktop</b>'
            '<p>Classic Control Strip 2.0.6<br>Created by Drew Owen</p>'
            f'<p><b>Processor:</b> {escape(info["processor"])}<br>'
            f'<b>Graphics:</b> {escape(info["graphics"])}<br>'
            f'<b>Memory:</b> {escape(info["memory"])}<br>'
            f'<b>Architecture:</b> {escape(info["architecture"])}<br>'
            f'<b>System:</b> {escape(info["system"])}</p>')
        body.setWordWrap(True);body.setTextInteractionFlags(Qt.TextSelectableByMouse)
        layout.addWidget(body,1)
        return self.window('About This Computer',panel,(690,350))
    def control_panels(self):
        panel=QWidget();layout=QVBoxLayout(panel);grid=QGridLayout();layout.addLayout(grid)
        actions=[('Appearance','appearance',self.appearance),('Date & Time','clock',self.calendar),('Sound','computer',lambda:self.launch('Sound')),('Memory','computer',self.memory),('Desktop Disk','disk',lambda:self.text_window('Desktop Disk',f'Macaque HD is stored at:\n{self.disk.root}\n\nAvailable on host filesystem: {self.format_bytes(self.free_space())}')),('Screen Saver','computer',self.screensaver)]
        for i,(name,kind,fn) in enumerate(actions):
            b=QToolButton();b.setText(name);b.setIcon(icon(kind));b.setIconSize(QSize(48,48));b.setToolButtonStyle(Qt.ToolButtonTextUnderIcon);b.setMinimumSize(140,95);b.clicked.connect(fn);grid.addWidget(b,i//3,i%3)
        return self.window('Control Panels',panel,(500,300))
    def appearance(self):
        tabs=QTabWidget();desktop=QWidget();layout=QVBoxLayout(desktop);layout.addWidget(QLabel('Desktop mode'))
        themes={'Classic Platinum':'classic','Light':'light','Dark':'dark'}
        labels={v:k for k,v in themes.items()}

        mode=QComboBox()
        mode.addItems(list(themes))
        mode.setCurrentText(labels.get(self.state.get('mode','classic'),'Classic Platinum'))
        mode.currentTextChanged.connect(lambda value:self.set_mode(themes[value]))
        layout.addWidget(mode)

        layout.addWidget(QLabel('Control Strip theme'))
        strip_mode=QComboBox()
        strip_mode.addItems(list(themes))
        current=self.native_strip.theme_id() if self.native_strip else 0
        strip_mode.setCurrentIndex(current)
        strip_mode.currentTextChanged.connect(lambda value:self.set_strip_theme(themes[value]))
        layout.addWidget(strip_mode)

        sync=QCheckBox('Synchronize desktop and Control Strip themes')
        sync.setChecked(self.state.get('sync_strip',True))
        sync.toggled.connect(lambda value:self.set_preference('sync_strip',value))
        layout.addWidget(sync)

        def refresh_themes(*args):
            mode.blockSignals(True)
            strip_mode.blockSignals(True)
            mode.setCurrentText(labels.get(self.state.get('mode','classic'),'Classic Platinum'))
            if self.native_strip:
                strip_mode.setCurrentIndex(self.native_strip.theme_id())
            mode.blockSignals(False)
            strip_mode.blockSignals(False)

        refresh_timer=QTimer(desktop)
        refresh_timer.timeout.connect(refresh_themes)
        refresh_timer.start(300)

        from window_controls import add_control_preferences
        add_control_preferences(layout,self)
        compact=QCheckBox('Compact top bar');compact.setChecked(self.state.get('compact_bar',True));compact.toggled.connect(lambda value:self.set_preference('compact_bar',value));layout.addWidget(compact)
        layout.addWidget(QLabel('Accent color'));accents=QHBoxLayout();layout.addLayout(accents)
        for name,accent in [('Light Blue','#a9d7ff'),('Macaque Teal','#287f70'),('Ocean','#356cbd'),('Violet','#8657ba'),('Amber','#a36c15')]:
            button=QPushButton(name);button.clicked.connect(lambda checked=False,a=accent:self.change_appearance('accent',a));accents.addWidget(button)

        custom_accent=QPushButton('Custom Accent Color…')
        custom_accent.clicked.connect(self.choose_custom_accent)
        layout.addWidget(custom_accent)

        reset_appearance=QPushButton('Reset Appearance to Defaults')
        reset_appearance.clicked.connect(self.reset_appearance_defaults)
        layout.addWidget(reset_appearance)

        layout.addWidget(QLabel('Desktop colors'))
        colors=QHBoxLayout();layout.addLayout(colors)
        for name,color in [('Classic','#7385b8'),('Lagoon','#3c9195'),('Orchid','#817298'),('Graphite','#626873'),('Sage','#7b927c')]:
            b=QPushButton(name);b.clicked.connect(lambda checked=False,c=color:self.change_appearance('color',c));colors.addWidget(b)
        pattern=QComboBox();pattern.addItems(['Solid','Pinstripes','Dither','Grid']);pattern.setCurrentText(self.state.get('pattern','Solid'));pattern.currentTextChanged.connect(lambda value:self.change_appearance('pattern',value));layout.addWidget(QLabel('Desktop pattern'));layout.addWidget(pattern)
        wallpapers=QPushButton('Wallpaper Gallery…');wallpapers.clicked.connect(lambda:self.launch('Wallpapers'));layout.addWidget(wallpapers)
        mouse=QPushButton('Mouse Options…');mouse.clicked.connect(lambda:self.launch('Mouse'));layout.addWidget(mouse)
        layout.addWidget(QLabel('Window controls, colors, desktop patterns and Control Strip syncing are managed here.'))
        layout.addStretch();tabs.addTab(desktop,'Desktop & Windows')
        extras=QWidget();extra_layout=QVBoxLayout(extras)
        extra_layout.addWidget(QLabel('More appearance customization'))
        for title,callback in [('Wallpapers',lambda:self.launch('Wallpapers')),
                               ('Interface Fonts',lambda:self.launch('Settings')),
                               ('Classic Sounds',lambda:self.launch('Classic Sounds')),
                               ('Mouse & Pointer',lambda:self.launch('Mouse'))]:
            b=QPushButton(title+'…');b.clicked.connect(callback);extra_layout.addWidget(b)
        extra_layout.addStretch();tabs.addTab(extras,'Fonts, Sounds & More')
        presets=QWidget();preset_layout=QVBoxLayout(presets)
        notice=QLabel('Save your current colors, wallpaper, classic window controls and sounds as a portable Macaque theme. Imported themes contain settings only—no executable files or third-party artwork.')
        notice.setWordWrap(True);preset_layout.addWidget(notice)
        save=QPushButton('Save Current Appearance…');save.clicked.connect(self.save_appearance_preset);preset_layout.addWidget(save)
        load=QPushButton('Import Appearance Preset…');load.clicked.connect(self.load_appearance_preset);preset_layout.addWidget(load)
        preset_layout.addStretch();tabs.addTab(presets,'Theme Presets')
        login_panel=QWidget();login_layout=QVBoxLayout(login_panel)
        login_layout.addWidget(QLabel('Wake / lock screen appearance'))
        lock_theme=QComboBox();lock_theme.addItems(['Match desktop','Light','Dark'])
        lock_theme.setCurrentText(self.state.get('lock_theme','Match desktop'))
        lock_theme.currentTextChanged.connect(lambda value:self.change_appearance('lock_theme',value))
        login_layout.addWidget(lock_theme)
        login_layout.addWidget(QLabel('Choose the startup login theme directly on the login screen.'))
        login_layout.addStretch();tabs.addTab(login_panel,'Login & Lock')
        management=QWidget();ml=QVBoxLayout(management)
        for title,key in [('Enable desktop window tabs','desktop_tabs_enabled'),('Enable automatic software update checks','automatic_update_checks')]:
            check=QCheckBox(title);check.setChecked(self.state.get(key,True))
            def changed(value,k=key):
                self.set_preference(k,value)
                if k=='automatic_update_checks':self.top_bar.check_updates()
                elif not value:
                    for w in list(self.desktop_tabs.records):self.desktop_tabs.detach(w)
            check.toggled.connect(changed);ml.addWidget(check)
        ml.addWidget(QLabel('Create desktop tabs using'))
        gesture=QComboBox();gesture.addItems(['Shift-click title bar','Double-click title bar','Right-click title bar menu','Drag to bottom (embedded mode)'])
        gesture.setCurrentText(self.state.get('tab_gesture','Shift-click title bar'))
        gesture.currentTextChanged.connect(lambda value:self.set_preference('tab_gesture',value));ml.addWidget(gesture)
        note=QLabel('Native Wayland windows support double-click or the title bar menu without Shift. Drag-to-bottom is available only in embedded mode.');note.setWordWrap(True);ml.addWidget(note)
        snapping=QCheckBox('Enable mouse edge snapping');snapping.setChecked(self.state.get('window_snapping',True))
        def change_snapping(value):
            try:
                from input_settings import folder,atomic,render
                atomic(folder()/'window-management.json',json.dumps({'snapping':value}))
                if os.environ.get('MACAQUE_WAYLAND_SESSION')=='1':
                    render();subprocess.run(['labwc','--reconfigure'],check=True,timeout=5)
                self.set_preference('window_snapping',value)
            except (OSError,subprocess.SubprocessError,ValueError) as ex:
                QMessageBox.warning(self,'Window snapping',str(ex))
        snapping.toggled.connect(change_snapping);ml.addWidget(snapping)
        ml.addWidget(QLabel('Automatic update check interval'))
        interval=QComboBox()
        for minutes in (5,15,30,60,180,360):interval.addItem(str(minutes)+' minutes',minutes)
        interval.setCurrentIndex(max(0,interval.findData(self.state.get('update_interval',60))))
        def change_interval(index):
            minutes=interval.itemData(index);self.set_preference('update_interval',minutes);self.top_bar.update_timer.start(minutes*60000)
        interval.currentIndexChanged.connect(change_interval);ml.addWidget(interval)
        status=QLabel(self.state.get('last_update_check','No successful update check yet'));status.setWordWrap(True);ml.addWidget(status)
        check_now=QPushButton('Check for Updates Now');check_now.clicked.connect(lambda:self.top_bar.check_updates(manual=True));ml.addWidget(check_now)
        status_timer=QTimer(management);status_timer.timeout.connect(lambda:status.setText('Checking…' if self.top_bar.update_job else getattr(self.top_bar,'update_check_status',self.state.get('last_update_check','No successful update check yet'))));status_timer.start(500)
        ml.addStretch();tabs.addTab(management,'Window Management')
        return self.window('Appearance Manager',tabs,(740,650))

    def save_appearance_preset(self):
        from appearance_presets import SUFFIX, export_preset
        folder=Path.home()/'Documents'
        if not folder.is_dir():folder=Path.home()
        path,_=QFileDialog.getSaveFileName(self,'Save Macaque Appearance',
                    str(folder/('Macaque Appearance'+SUFFIX)), 'Macaque Themes (*.macaque-theme)')
        if not path:return
        if not path.lower().endswith(SUFFIX):path+=SUFFIX
        try:
            export_preset(path,self.state,Path(path).stem)
        except (OSError,ValueError) as exc:
            QMessageBox.warning(self,'Appearance Not Saved',str(exc));return
        QMessageBox.information(self,'Appearance Saved','Your appearance preset was saved to:\n'+path)

    def load_appearance_preset(self):
        from appearance_presets import read_preset, export_preset, SUFFIX
        path,_=QFileDialog.getOpenFileName(self,'Import Macaque Appearance',
                    str(Path.home()/'Documents'), 'Macaque Themes (*.macaque-theme)')
        if not path:return
        try:
            name,settings=read_preset(path)
        except (OSError,ValueError) as exc:
            QMessageBox.warning(self,'Theme Not Imported',str(exc));return
        answer=QMessageBox.question(self,'Apply Appearance?',
                    'Apply the appearance preset "'+name+'"?\n\nYour previous appearance will be saved for recovery. Documents and applications are not changed.',
                    QMessageBox.Yes|QMessageBox.No,QMessageBox.No)
        if answer!=QMessageBox.Yes:return
        try:
            import uuid
            backup=self.base/('appearance-before-import-'+time.strftime('%Y%m%d-%H%M%S')+
                               '-'+uuid.uuid4().hex[:8]+SUFFIX)
            export_preset(backup,self.state,'Before Appearance Import')
            self.state.update(settings)
            self.apply_appearance()
            self.top_bar.update_layout()
            for key in ('window_buttons','window_button_side'):
                if key in settings:self.preferences_changed.emit(key,settings[key])
        except (OSError,ValueError) as exc:
            QMessageBox.warning(self,'Theme Not Applied',str(exc));return
        QMessageBox.information(self,'Appearance Applied',
                    'The preset is active. Previous appearance saved to:\n'+str(backup))

    def choose_custom_accent(self):
        from PySide6.QtWidgets import QColorDialog
        current=QColor(self.state.get('accent','#a9d7ff'))
        color=QColorDialog.getColor(
            current,self,'Choose System Accent Color'
        )
        if color.isValid():
            self.change_appearance('accent',color.name())
            self.refresh_desktop_accents()

    def refresh_desktop_accents(self):
        from shiboken6 import isValid
        for button in self.icons + self.desktop_extras:
            if isValid(button):
                if hasattr(button,'refresh_accent'):
                    button.refresh_accent()
                button.update()

    def reset_appearance_defaults(self):
        answer=QMessageBox.question(
            self,
            'Reset Appearance',
            'Restore the default Macaque Classic appearance?'
        )
        if answer != QMessageBox.StandardButton.Yes:
            return

        self.state.update({
            'mode':'classic',
            'accent':'#a9d7ff',
            'color':'#7385b8',
            'pattern':'Solid',
            'sync_strip':True,
            'compact_bar':True
        })

        self.apply_appearance()
        self.refresh_desktop_accents()
        self.sync_strip_theme()
        self.persist()

    def change_appearance(self,key,value):
        if key in ('color','pattern'):self.state['wallpaper']=''
        self.state[key]=value;self.apply_appearance()
        if key=='accent':
            self.refresh_desktop_accents()
    def calendar(self):
        panel=QWidget();layout=QVBoxLayout(panel);label=QLabel(QDateTime.currentDateTime().toString('dddd, MMMM d yyyy · h:mm AP'));layout.addWidget(label);cal=QCalendarWidget();layout.addWidget(cal);layout.addWidget(QLabel('Uses the host clock. Change the system time in your Linux settings.'));return self.window('Date & Time',panel,(480,370))
    def memory(self):
        text='Memory information is unavailable on this host.'
        try:
            lines=Path('/proc/meminfo').read_text().splitlines();wanted=[line for line in lines if line.startswith(('MemTotal:','MemAvailable:','SwapTotal:','SwapFree:'))];text='\n'.join(wanted)+'\n\nLinux manages application memory automatically.'
        except OSError:pass
        return self.text_window('Memory',text)
    def empty_trash(self):
        count=len(self.disk.trash_items())
        if not count:return QMessageBox.information(self,'Trash','The Trash is empty.')
        if QMessageBox.question(self,'Empty Trash?',f'Permanently remove {count} item(s) from the managed Trash? This cannot be undone.',QMessageBox.Yes|QMessageBox.No,QMessageBox.No)==QMessageBox.Yes:self.operation(self.disk.empty_trash,'empty')
    def manage_stickies(self):
        dialog=QDialog(self);dialog.setWindowTitle('Manage Macaque Notes');layout=QVBoxLayout(dialog);listing=QListWidget();layout.addWidget(listing)
        keys=list(self.stickies)
        for key in keys:listing.addItem(self.stickies[key][:60] or 'Untitled sticky')
        delete=QPushButton('Delete Selected Sticky…');layout.addWidget(delete)
        def remove():
            row=listing.currentRow()
            if row<0:return
            if QMessageBox.question(dialog,'Delete Sticky?','Permanently delete this sticky?',QMessageBox.Yes|QMessageBox.No,QMessageBox.No)!=QMessageBox.Yes:return
            key=keys[row]
            for win in self.area.subWindowList():
                if isinstance(win.content,Sticky) and win.content.key==key:win.close()
            self.stickies.pop(key,None);self.persist();listing.takeItem(row);keys.pop(row)
        delete.clicked.connect(remove);dialog.exec()
    def screensaver(self):
        
        if self.saver:return
        self.saver=ScreenSaver(self.area.viewport());self.saver.destroyed.connect(lambda:setattr(self,'saver',None))
    def open_data(self):return self.open_finder(self.base)
    def diagnostics(self):self.text_window('Diagnostics',f'Macaque Classic {VERSION}\nPython {platform.python_version()}\nData: {self.base}\n\nControl Strip: '+getattr(self,'strip_error','native C++ widget loaded'))
    def restart(self):
        if self.installer_busy():return self.text_window('Installer running','Finish or cancel installation before restarting the desktop.')
        if os.environ.get('MACAQUE_WAYLAND_SESSION')=='1':return self.text_window('Restart Wayland Session','Save your work and close external apps, then quit the desktop to return to login. Sign in again to restart Macaque.')
        if os.environ.get('MACAQUE_NATIVE_SESSION')=='1':return self.text_window('Restart Creative Session','Save and quit your creative apps, close Macaque, then run bash run-creative.sh again.')
        if QMessageBox.question(self,'Restart Desktop?','Close and reopen Macaque Classic?',QMessageBox.Yes|QMessageBox.No,QMessageBox.No)!=QMessageBox.Yes:return
        for window in self.area.subWindowList():
            if hasattr(window.content,'can_close') and not window.content.can_close():return
        self.persist();started,_=QProcess.startDetached(sys.executable,[str(Path(__file__).resolve())])
        if started:self.quitting=True;self.close()
    def closeEvent(self,event):
        if self.installer_busy():
            self.text_window('Installer running','Finish or cancel the installation wizard before ending the desktop session.');event.ignore();return
        if not self.quitting:
            for window in self.area.subWindowList()+getattr(getattr(self,'secondary_displays',None),'detached',[]):
                if hasattr(window.content,'can_close') and not window.content.can_close():event.ignore();return
        if not self.app_support.can_close():event.ignore();return
        if hasattr(self,'creative_apps') and not self.creative_apps.can_close():event.ignore();return
        self.desktop_tabs.shutdown();self.persist();event.accept()

if __name__=='__main__':
    from PySide6.QtCore import QProcess
    QApplication.setAttribute(Qt.AA_ShareOpenGLContexts,True)
    QApplication.setAttribute(Qt.AA_DontUseNativeDialogs,True)
    app=QApplication(sys.argv);app.setDesktopFileName('org.macaque.Classic');app.setApplicationName('MacaqueClassic');app.setOrganizationName('MacaqueOS');app.setStyle('Fusion');app.setStyleSheet(STYLE)
    palette=app.palette();palette.setColor(QPalette.Window,QColor('#d5d4d0'));palette.setColor(QPalette.WindowText,QColor('#202020'));palette.setColor(QPalette.Base,QColor('#fffefb'));palette.setColor(QPalette.Text,QColor('#202020'));palette.setColor(QPalette.Button,QColor('#d5d4d0'));palette.setColor(QPalette.ButtonText,QColor('#202020'));app.setPalette(palette)
    desktop=Desktop()
    if '--dark' in sys.argv:desktop.set_mode('dark')
    if '--light' in sys.argv:desktop.set_mode('light')
    if os.environ.get('MACAQUE_NATIVE_SESSION')=='1':
        desktop.setWindowFlags(Qt.Window|Qt.FramelessWindowHint|Qt.WindowStaysOnBottomHint)
        desktop.setGeometry(app.primaryScreen().availableGeometry())
    if os.environ.get('MACAQUE_WAYLAND_SESSION')=='1':
        desktop.setWindowFlags(Qt.Window|Qt.FramelessWindowHint)
        from session_control import serve
        desktop.session_server=serve(desktop)
        desktop.showMaximized()
        if os.environ.get('MACAQUE_SAFE_SESSION')!='1':
            from secondary_display import SecondaryDisplays
            desktop.secondary_displays=SecondaryDisplays(desktop)
            action=QAction('Move active window to second monitor',desktop)
            action.setShortcut(QKeySequence('Ctrl+Alt+M'))
            action.triggered.connect(desktop.secondary_displays.move_active)
            desktop.addAction(action)
    else:desktop.show()
    if '--screenshot' in sys.argv:
        def capture():
            desktop.launch('Applications').move(35,105);sound=desktop.launch('Sound');sound.move(805,455);sound.resize(500,300);desktop.grab().save(str(Path(__file__).parent/('preview-dark.png' if desktop.state.get('mode')=='dark' else 'preview-light.png')));desktop.quitting=True;app.quit()
        QTimer.singleShot(300,capture)
    sys.exit(app.exec())
