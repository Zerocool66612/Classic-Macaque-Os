"""Install the Force Quit action into the verified desktop payload."""
import ast
import shutil
from pathlib import Path
import xml.etree.ElementTree as ET

def menu_patch(source):
    tree = ast.parse(source)
    matches = []
    for fn in ast.walk(tree):
        if not isinstance(fn, ast.FunctionDef) or fn.name != 'system_menu':
            continue
        for node in ast.walk(fn):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                    and node.func.attr == 'addAction' and node.args
                    and isinstance(node.args[0], ast.Constant)
                    and isinstance(node.args[0].value, str)
                    and node.args[0].value.rstrip('….') in ('About This PC', 'About This Computer')):
                matches.append(node)
    assert len(matches) == 1, 'Expected exactly one system menu About action'
    node = matches[0]
    lines = source.splitlines(keepends=True)
    # AST offsets count UTF-8 bytes (important for labels with ellipses).
    end = sum(len(line.encode()) for line in lines[:node.end_lineno-1]) + node.end_col_offset
    target = ast.unparse(node.func.value)
    action = (f";{target}.addAction('Force Quit…',lambda:__import__('force_quit_launcher').launch(self))")
    data = source.encode()
    result = (data[:end] + action.encode() + data[end:]).decode()
    compile(result, 'desktop.py', 'exec')
    return result

def main():
    root = Path('desktop')
    p = root/'desktop.py'
    p.write_text(menu_patch(p.read_text()))
    for name in ('force_quit.py', 'force_quit_launcher.py', 'test_force_quit.py'):
        shutil.copyfile(Path('refresh')/name, root/name)
    for p in (root/'labwc-rc.xml', Path('iso/wayland/labwc/rc.xml')):
        tree = ET.parse(p)
        keyboard = tree.getroot().find('keyboard')
        assert keyboard is not None
        assert keyboard.find("keybind[@key='C-A-Escape']") is None
        key = ET.SubElement(keyboard, 'keybind', key='C-A-Escape')
        ET.SubElement(key, 'action', name='Execute',
                      command='/usr/bin/python3 /opt/macaque-classic/force_quit.py')
        tree.write(p, encoding='unicode')

if __name__ == '__main__':
    main()
