"""Macaque light and dark palettes, applied to all included applications."""
LIGHT={'window':'#d9dcd9','panel':'#e6e9e6','base':'#fafcf9','text':'#17241f','muted':'#5f7068','border':'#75847c','edge':'#ffffff','title':'#d2d8d2','stripe':'#a8b5ab','sticky':'#fff0ae','sticky_text':'#493e20','display':'#e0ecd9'}
DARK={'window':'#292f33','panel':'#343c41','base':'#1c2327','text':'#e7efea','muted':'#a4b5ad','border':'#526269','edge':'#596a70','title':'#323d42','stripe':'#495b61','sticky':'#4b452b','sticky_text':'#f7ebba','display':'#253a35'}
CLASSIC=dict(LIGHT,window='#d6d6d6',panel='#cccccc',
             base='#ffffff',text='#202020',muted='#606060',
             border='#808080',edge='#ffffff',title='#cccccc',
             stripe='#aaaaaa',display='#e2e2e2')

def colors(mode):
    return dict({'classic':CLASSIC,'light':LIGHT,'dark':DARK}.get(mode,CLASSIC))
def stylesheet(mode,accent='#a9d7ff'):
 c=colors(mode)
 from PySide6.QtGui import QColor
 selected_text='#111111' if QColor(accent).lightness()>150 else '#ffffff'
 return f'''
 QWidget {{ font-family:"DejaVu Sans";font-size:13px;color:{c['text']}; }}
 QDialog,QMessageBox,QWidget#classicWindowFrame {{background:{c['window']};}}
 QWidget#classicWindowFrame {{border:1px solid {c['border']};}}
 QLabel#titleCaption {{font-weight:bold;background:{c['title']};color:{c['text']};padding:1px 10px;}}
 QPushButton {{background:{c['panel']};color:{c['text']};border-top:2px solid {c['edge']};border-left:2px solid {c['edge']};border-right:2px solid {c['border']};border-bottom:2px solid {c['border']};padding:5px 10px;}}
 QPushButton:pressed {{background:{c['title']};border:2px inset {c['border']};}}
 QPushButton:disabled {{color:{c['muted']};}}
 QToolButton {{background:{c['panel']};color:{c['text']};padding:5px;border:1px solid {c['border']};}}
 QLineEdit,QTextEdit,QPlainTextEdit,QListWidget,QTreeWidget,QComboBox,QSpinBox {{background:{c['base']};color:{c['text']};border:1px solid {c['border']};selection-background-color:{accent};selection-color:{selected_text};}}
 QTextEdit#stickyEditor {{background:{c['sticky']};color:{c['sticky_text']};border:0;}}
 QLineEdit#calculatorDisplay {{font-size:22px;background:{c['display']};color:{c['text']};padding:8px;}}
 QHeaderView::section {{background:{c['panel']};color:{c['text']};border:1px solid {c['border']};padding:4px;}}
 QMenu {{background:{c['panel']};color:{c['text']};border:1px solid {c['border']};padding:4px;}}
 QMenu::item {{padding:6px 26px 6px 13px;}} QMenu::item:selected {{background:{accent};color:{selected_text};}} QMenu::item:disabled {{color:{c['muted']};}}
 QMenu::separator {{height:1px;background:{c['border']};margin:4px;}}
 QTabWidget::pane {{border:1px solid {c['border']};background:{c['window']};}}
 QTabBar::tab {{background:{c['panel']};color:{c['text']};border:1px solid {c['border']};padding:7px 12px;}}
 QTabBar::tab:selected {{background:{c['title']};}}
 QScrollBar:vertical {{width:16px;background:{c['title']};border:1px solid {c['border']};margin:16px 0;}}
 QScrollBar:horizontal {{height:16px;background:{c['title']};border:1px solid {c['border']};margin:0 16px;}}
 QScrollBar::handle {{background:{c['panel']};border-top:1px solid {c['edge']};border-left:1px solid {c['edge']};border-bottom:1px solid {c['border']};border-right:1px solid {c['border']};min-height:18px;min-width:18px;}}
 QScrollBar::add-page,QScrollBar::sub-page {{background:transparent;}}
 QScrollBar::sub-line:vertical {{height:15px;subcontrol-origin:margin;subcontrol-position:top;}}
 QScrollBar::add-line:vertical {{height:15px;subcontrol-origin:margin;subcontrol-position:bottom;}}
 QScrollBar::sub-line:horizontal {{width:15px;subcontrol-origin:margin;subcontrol-position:left;}}
 QScrollBar::add-line:horizontal {{width:15px;subcontrol-origin:margin;subcontrol-position:right;}}
 QScrollBar::sub-line,QScrollBar::add-line {{background:{c['panel']};border:1px outset {c['border']};}}
 QScrollBar::sub-line:pressed,QScrollBar::add-line:pressed {{background:{c['title']};border:1px inset {c['border']};}}
 QProgressBar {{background:{c['base']};border:1px solid {c['border']};text-align:center;min-height:16px;}}
 QProgressBar::chunk {{background:{accent};border-top:1px solid {c['edge']};border-bottom:1px solid {c['border']};}}
 QPushButton:default {{border:2px solid {c['text']};}}
 QPushButton:focus,QToolButton:focus {{outline:1px dotted {c['text']};}}
 QGroupBox {{border:1px solid {c['border']};margin-top:10px;padding-top:8px;}}
 QGroupBox::title {{subcontrol-origin:margin;left:8px;padding:0 3px;}}
 QSlider::groove:horizontal {{height:6px;background:{c['title']};border:1px inset {c['border']};}}
 QSlider::handle:horizontal {{width:14px;margin:-5px 0;background:{c['panel']};border:1px outset {c['border']};}}
 QSlider::groove:vertical {{width:6px;background:{c['title']};border:1px inset {c['border']};}}
 QSlider::handle:vertical {{height:14px;margin:0 -5px;background:{c['panel']};border:1px outset {c['border']};}}
 QToolTip {{background:{c['panel']};color:{c['text']};border:1px solid {c['border']};padding:4px;}}
 QCalendarWidget QWidget {{background:{c['panel']};color:{c['text']};}}
 QCalendarWidget QAbstractItemView {{background:{c['base']};color:{c['text']};selection-background-color:{accent};selection-color:{selected_text};}}
 QCheckBox,QRadioButton,QLabel {{background:transparent;}}
 '''
