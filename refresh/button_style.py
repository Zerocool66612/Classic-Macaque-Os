"""Macaque's own rounded, beveled controls and accessible solid focus."""
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QProxyStyle, QStyle, QPushButton, QToolButton

def mix(a,b,factor):
    a,b=QColor(a),QColor(b)
    return QColor(round(a.red()*(1-factor)+b.red()*factor),
                  round(a.green()*(1-factor)+b.green()*factor),
                  round(a.blue()*(1-factor)+b.blue()*factor)).name()

def button_css(c,accent):
    a=QColor(accent)
    if not a.isValid():a=QColor('#a9d7ff')
    accent=a.name()
    dark=QColor(c['window']).lightness()<100
    top=mix(c['panel'],c['edge'],.68 if not dark else .48)
    bottom=mix(c['panel'],c['border'],.24)
    pressed=mix(c['panel'],c['border'],.46)
    hover=mix(top,accent,.16)
    focus=mix(accent,'#ffffff' if dark else '#142c57',.28)
    if abs(QColor(focus).lightness()-QColor(c['window']).lightness())<45:
        focus=c['text']
    primary_top=mix(accent,'#ffffff',.15)
    primary_bottom=mix(accent,'#000000',.08)
    fg='#111111' if a.lightness()>145 else '#ffffff'
    gradient=lambda x,y:f'qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 {x},stop:.48 {x},stop:1 {y})'
    return f'''
    QPushButton {{
        background:{gradient(top,bottom)}; color:{c['text']};
        border:2px solid {c['border']}; border-radius:8px; padding:5px 10px;
        outline:0; min-height:17px;
    }}
    QPushButton:hover {{background:{gradient(hover,bottom)};}}
    QPushButton:pressed {{background:{pressed};}}
    QPushButton:default {{background:{gradient(primary_top,primary_bottom)}; color:{fg}; border:2px solid {focus};}}
    QPushButton:default:pressed {{background:{primary_bottom};}}
    QPushButton:focus {{outline:0; border:2px solid {focus};}}
    QPushButton:disabled {{background:{c['panel']}; color:{c['muted']}; border:2px solid {c['border']};}}
    QToolButton {{
        background:{gradient(top,bottom)}; color:{c['text']}; padding:4px;
        border:1px solid {c['border']}; border-radius:5px; outline:0;
    }}
    QToolButton:hover {{background:{gradient(hover,bottom)};}}
    QToolButton:pressed,QToolButton:checked {{background:{pressed};}}
    QToolButton:focus {{outline:0; border:1px solid {focus};}}
    QToolButton:disabled {{color:{c['muted']};background:{c['panel']};}}
    '''

class ButtonStyle(QProxyStyle):
    """Suppress the platform's second dotted frame, not keyboard focus."""
    def drawPrimitive(self,element,option,painter,widget=None):
        if element==QStyle.PE_FrameFocusRect and isinstance(widget,(QPushButton,QToolButton)):
            return
        super().drawPrimitive(element,option,painter,widget)
