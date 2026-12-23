"""Enhance the package-derived greeter without replacing its PAM or portrait code."""
import ast
from pathlib import Path

UI = '''
def _refresh_login_ui(widget):
    from PySide6.QtCore import QDateTime, QEvent, QObject, QTimer
    from PySide6.QtWidgets import QToolButton

    widget.setMinimumSize(640, 460)
    card = widget.findChild(QFrame, "card")
    if card is not None:
        card.setFixedWidth(410)
        if card.layout():
            card.layout().setSpacing(10)

    outer = widget.layout()
    # The native desktop panel reserves 27 logical pixels; use the same full-width strip.
    outer.setContentsMargins(0, 0, 0, 0)
    bar = QFrame(widget)
    bar.setObjectName("loginStatusBar")
    bar.setFixedHeight(27)
    bar.setAttribute(Qt.WA_StyledBackground, True)
    row = QHBoxLayout(bar)
    row.setContentsMargins(3, 0, 3, 0)
    row.setSpacing(0)
    brand = QLabel("Macaque Classic", bar)
    brand.setObjectName("loginBrand")
    row.addWidget(brand)
    row.addStretch()
    status = QLabel(bar)
    status.setObjectName("loginStatus")
    clock = QLabel(bar)
    clock.setObjectName("loginClock")
    row.addWidget(status)
    row.addSpacing(8)
    row.addWidget(clock)
    outer.insertWidget(0, bar)

    def update_status():
        clock.setText(QDateTime.currentDateTime().toString("ddd, MMM d  ·  h:mm AP"))
        parts = []
        try:
            if any(p.name != "lo" and (p / "operstate").read_text().strip() == "up"
                   for p in Path("/sys/class/net").iterdir()):
                parts.append("Network link active")
        except OSError:
            pass
        try:
            for p in Path("/sys/class/power_supply").iterdir():
                if (p / "type").read_text().strip() != "Battery":
                    continue
                capacity = int((p / "capacity").read_text().strip())
                if 0 <= capacity <= 100:
                    parts.append(f"Battery {capacity}%")
                    break
        except (OSError, ValueError):
            pass
        status.setText("  ·  ".join(parts))
        status.setVisible(bool(parts))

    timer = QTimer(widget)
    timer.timeout.connect(update_status)
    timer.start(15000)
    update_status()

    # Preserve the original password field, returnPressed handler and PAM flow.
    password = widget.password
    layout = password.parentWidget().layout()
    i = layout.indexOf(password)
    if i >= 0:
        layout.removeWidget(password)
        password_row = QHBoxLayout()
        password_row.setSpacing(6)
        password_row.addWidget(password, 1)
        reveal = QToolButton(widget)
        reveal.setObjectName("passwordReveal")
        reveal.setText("Show")
        reveal.setAccessibleName("Hold to show password")
        reveal.setToolTip("Hold to show password; release to hide")
        reveal.setFocusPolicy(Qt.NoFocus)
        reveal.pressed.connect(lambda: password.setEchoMode(QLineEdit.Normal))
        reveal.released.connect(lambda: password.setEchoMode(QLineEdit.Password))
        password.textChanged.connect(lambda _: password.setEchoMode(QLineEdit.Password))
        password_row.addWidget(reveal)
        layout.insertLayout(i, password_row)

        class MaskOnDeactivate(QObject):
            def eventFilter(self, obj, event):
                if event.type() in (QEvent.WindowDeactivate, QEvent.Hide, QEvent.Leave):
                    password.setEchoMode(QLineEdit.Password)
                return False

        guard = MaskOnDeactivate(widget)
        widget.installEventFilter(guard)
        reveal.installEventFilter(guard)
        widget._login_mask_guard = guard

    # Restore the account chooser after the original Other account action.
    other = widget.findChild(QPushButton, "other")
    users = getattr(widget, "users", None)
    username = getattr(widget, "username", None)
    if other is not None and users is not None and username is not None and users.count():
        form = users.parentWidget().layout()
        if form.indexOf(username) < 0:
            form.insertWidget(form.indexOf(users)+1, username)
            username.hide()

        def toggle_account():
            password.clear()
            if username.isHidden():
                users.hide()
                username.show()
                username.setFocus()
                other.setText("Choose listed account")
            else:
                username.clear()
                username.hide()
                users.show()
                password.setFocus()
                other.setText("Other account…")

        try:
            other.clicked.disconnect(widget.show_other)
        except (AttributeError, RuntimeError, TypeError):
            pass
        else:
            other.clicked.connect(toggle_account)
        users.currentTextChanged.connect(lambda _: password.clear())

    heading = widget.findChild(QLabel, "heading")
    if heading is not None and heading.parentWidget().layout():
        caption = QLabel("Sign in to your desktop", heading.parentWidget())
        caption.setObjectName("loginCaption")
        caption.setAlignment(Qt.AlignCenter)
        header_layout = heading.parentWidget().layout()
        header_layout.insertWidget(header_layout.indexOf(heading)+1, caption)
    password.setFocus()


def _login_refresh_style(mode):
    colors = {
        "classic": ("#bfc0c6", "#d8d8dc", "#f3f3f6", "#20242a", "#797d86", "#b2c5e4", "#dce0e9"),
        "light": ("#e8ebed", "#f3f5f7", "#ffffff", "#26323d", "#86949f", "#b9d8ef", "#e0e9f1"),
        "dark": ("#20242c", "#30353e", "#3d444f", "#eeeeee", "#616976", "#47678e", "#363e4b"),
    }
    bg, card, top, fg, border, accent, bar = colors.get(mode, colors["classic"])
    radius = 3 if mode == "classic" else 12
    panel_top,panel_bottom,panel_text,panel_edge,panel_border = (
        ("#50565c","#2b3035","#f4f4f4","#70767c","#111417") if mode == "dark"
        else ("#f5f5f5","#bdbdbd","#171717","#ffffff","#444444")
    )
    return f"""
      QFrame#loginStatusBar {{background:qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 {panel_top},stop:1 {panel_bottom});
        border-top:1px solid {panel_edge};border-bottom:1px solid {panel_border};}}
      QFrame#loginStatusBar QLabel {{background:transparent;color:{panel_text};font-size:12px;padding:0 3px;}}
      QLabel#loginBrand {{font-weight:bold;}}
      QFrame#card {{background:qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 {top},stop:1 {card});
        border:1px solid {border};border-radius:{radius}px;padding:16px;}}
      QLabel#heading {{font-size:26px;font-weight:bold;}}
      QLabel#loginCaption {{font-size:13px;}}
      QToolButton#passwordReveal {{background:{bar};color:{fg};border:1px solid {border};
        border-radius:4px;padding:8px;font-size:13px;}}
      QToolButton#passwordReveal:pressed {{background:{accent};}}
      QPushButton#submit {{background:{accent};color:{fg};font-size:15px;font-weight:bold;min-height:22px;}}
      QPushButton:focus,QLineEdit:focus,QComboBox:focus {{border:2px solid {accent};}}
    """
'''

WRAPPER = '''
_original_login_theme = set_login_theme
def set_login_theme(mode):
    _original_login_theme(mode)
    app = QApplication.instance()
    app.setStyleSheet(app.styleSheet() + _login_refresh_style(mode.lower()))

'''

def patch(source):
    tree = ast.parse(source)
    cls = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "Login")
    init = next(node for node in cls.body if isinstance(node, ast.FunctionDef) and node.name == "__init__")
    theme = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "set_login_theme")
    assert "_refresh_login_ui" not in source, "Already patched"
    lines = source.splitlines(keepends=True)
    # Insert in reverse line order so unrelated code remains byte-for-byte intact.
    for index, addition in sorted([(init.end_lineno, "        _refresh_login_ui(self)\n"),
                                    (cls.lineno-1, UI+"\n"),
                                    (theme.end_lineno, WRAPPER)], reverse=True):
        lines.insert(index, addition)
    result = "".join(lines)
    compile(result, "macaque-login", "exec")
    return result


def main():
    p = Path("iso/wayland/macaque-login.py")
    p.write_text(patch(p.read_text()))
    test = Path("desktop/test_appearance_05519.py")
    with test.open("a") as f:
        f.write("""
# 0.55.36: render the actual packaged greeter and exercise non-authentication controls.
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel,QToolButton,QLineEdit,QFrame
greeter['set_login_theme']('classic')
widget=greeter['Login']()
widget.resize(800,600)
widget.show()
app.processEvents()
assert widget.findChild(QLabel,'loginClock').text()
reveal=widget.findChild(QToolButton,'passwordReveal')
assert reveal is not None and reveal.isVisible()
widget.password.setText('synthetic-test-value')
reveal.pressed.emit()
assert widget.password.echoMode()==QLineEdit.Normal
reveal.released.emit()
assert widget.password.echoMode()==QLineEdit.Password
widget.password.clear()
widget.close()
print('PASS: refreshed login layout and momentary password reveal')
# The desktop Wayland panel regression reserves exactly 27 logical pixels.
for mode in ('classic','light','dark'):
    greeter['set_login_theme'](mode)
    widget=greeter['Login']()
    for width,height in ((800,600),(1366,768),(1920,1080)):
        widget.resize(width,height)
        widget.show()
        app.processEvents()
        bar=widget.findChild(QFrame,'loginStatusBar')
        assert bar is not None
        assert (bar.x(),bar.y(),bar.width(),bar.height())==(0,0,widget.width(),27), (mode,bar.geometry())
    widget.close()
print('PASS: login top bar matches desktop height across themes and window sizes')
""")

if __name__ == "__main__":
    main()
