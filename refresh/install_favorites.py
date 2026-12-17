"""Patch the exact package-derived 0.55.20 tree before the ISO/update build."""
from pathlib import Path
import shutil,ast

def replace(path,old,new):
    p=Path(path);s=p.read_text()
    assert s.count(old)==1,(path,old,s.count(old))
    p.write_text(s.replace(old,new,1))

# Use the original native popup and its mouse serial on Wayland.
p=Path('desktop/native/embedded-strip.cpp')
s=p.read_text()
start=s.index('    void showAppQuickLauncher(')
end=s.index('    void showAppViewer()',start)
s=s[:start]+'''    void showAppQuickLauncher(const QPoint &point) {
        auto apps=installedApps();
        QMenu menu(this); menu.setStyleSheet(themeMenuStyle());
        QSettings settings("MacaqueOS","ClassicControlStripDesktop");
        const auto catalog=QJsonDocument::fromJson(settings.value("appViewerCatalog").toString().toUtf8()).object();
        for (auto it=catalog.constBegin();it!=catalog.constEnd();++it) {
            bool known=false;
            for (const auto &app : apps) if (app.id==it.key()) {known=true;break;}
            if (known) continue;
            auto entry=it.value().toObject();
            const QString kind=entry.value("kind").toString();
            if (kind!="builtin" && kind!="linux") continue;
            apps.append({it.key(),entry.value("name").toString(),kind,entry.value("target").toString(),entry.value("icon").toString(),QString()});
        }
        auto ids=[&](const QString &key) {
            const QVariant value=settings.value(key);
            QStringList result=value.toStringList();
            if (result.isEmpty()) for (const auto &item : value.toList()) result.append(item.toString());
            result.removeDuplicates();return result;
        };
        const QStringList favorites=ids("appViewerFavorites"),recent=ids("appViewerRecent");
        auto appendGroup=[&](const QString &title,const QStringList &entries) {
            bool added=false;
            for (const QString &id : entries) {
                for (const auto &app : apps) if (app.id==id) {
                    if (!added) {menu.addSection(title);added=true;}
                    QIcon image=app.iconName.startsWith("/")?QIcon(app.iconName):QIcon::fromTheme(app.iconName);
                    if (image.isNull()) image=QIcon::fromTheme("applications-other");
                    menu.addAction(image,app.name,[this,app]{launchDesktopApp(app);});
                    break;
                }
            }
            return added;
        };
        if (!appendGroup("Favorites",favorites)) menu.addAction("No favorites yet")->setEnabled(false);
        appendGroup("Recently Opened",recent);
        menu.addSeparator();
        menu.addAction("Add Favorite…",[]{requestProgram("macaque-favorites");});
        if (!favorites.isEmpty()) {
            QMenu *remove=menu.addMenu("Remove Favorite");
            for (const auto &id : favorites) {
                QString label=id;
                for (const auto &app : apps) if (app.id==id) {label=app.name;break;}
                remove->addAction(label,[id]{
                    QSettings save("MacaqueOS","ClassicControlStripDesktop");
                    auto value=save.value("appViewerFavorites");
                    auto list=value.toStringList();
                    if (list.isEmpty()) for (const auto &item : value.toList()) list.append(item.toString());
                    list.removeAll(id);save.setValue("appViewerFavorites",list);save.sync();
                });
            }
        }
        menu.addSeparator();
        menu.addAction("Open App Viewer…",[this]{QTimer::singleShot(0,this,[this]{showAppViewer();});});
        menu.exec(point);
    }

'''+s[end:]
old='    requestProgram("macaque-app",{app.exec});'
assert s.count(old)==1
s=s.replace(old,'    requestProgram(app.category=="linux"?"macaque-linux-app":"macaque-app",{app.exec});')
p.write_text(s)
shutil.copyfile('refresh/strip_favorites.py','desktop/strip_favorites.py')
replace('desktop/desktop.py',"        if program=='macaque-app':",'''        if program=='macaque-favorites':
            from strip_favorites import open_picker
            return open_picker(self)
        if program=='macaque-linux-app' and len(args)==1:
            from linux_apps import launch
            return launch(self,args[0])
        if program=='macaque-app':''')

# Honor the selected GTK theme instead of an inherited GTK_THEME override.
# Use the real lxpolkit process; never change policy definitions, PAM, or password handling.
p=Path('desktop/wayland_session.py');s=p.read_text()
old="children.append(subprocess.Popen(['lxpolkit'],env=env,stdout=log,stderr=log))"
assert s.count(old)==1
s=s.replace(old,"children.append(subprocess.Popen(['lxpolkit'],env={k:v for k,v in env.items() if k!='GTK_THEME'},stdout=log,stderr=log))")
ast.parse(s);p.write_text(s)
# Override Adwaita's suggested-action gradient and foreground, including disabled/default states.
palettes={
    'classic':('#d6d6d6','#cccccc','#ffffff','#202020','#777777','#ffffff','#a9d7ff','#18232d','#686868'),
    'light':('#e8ebed','#dce2e7','#ffffff','#26323d','#86949f','#ffffff','#b9d8ef','#18232d','#566573'),
    'dark':('#292d35','#383e48','#20242b','#eeeeee','#646d7a','#606975','#47678e','#ffffff','#a5acb7'),
}
for mode,(window,panel,base,fg,border,edge,accent,accent_text,muted) in palettes.items():
    p=Path('iso/wayland/auth-'+mode+'.css')
    p.write_text(f'''@import url("resource:///org/gtk/libgtk/theme/Adwaita/gtk-contained.css");
@define-color theme_bg_color {window};
@define-color theme_fg_color {fg};
@define-color theme_base_color {base};
@define-color theme_text_color {fg};
@define-color theme_selected_bg_color {accent};
@define-color theme_selected_fg_color {accent_text};
window, dialog, .background {{background-color:{window};color:{fg};}}
dialog box, dialog label {{color:{fg};}}
headerbar, titlebar, .titlebar {{background-image:none;background-color:{panel};color:{fg};border:1px solid {border};border-radius:2px;box-shadow:none;}}
window decoration {{border:1px solid {border};border-radius:2px;}}
button, button.suggested-action, button.default, button.destructive-action {{
    background-image:none;background-color:{panel};color:{fg};border:1px solid {border};
    border-top-color:{edge};border-left-color:{edge};border-radius:2px;box-shadow:none;text-shadow:none;
}}
button label, button.suggested-action label, button.default label {{color:{fg};text-shadow:none;}}
button:hover, button.suggested-action:hover, button.default:hover {{background-image:none;background-color:{base};color:{fg};}}
button:active, button.suggested-action:active, button.default:active {{background-image:none;background-color:{accent};color:{accent_text};}}
button:active label, button.suggested-action:active label {{color:{accent_text};}}
button:disabled, button.suggested-action:disabled, button.default:disabled {{background-image:none;background-color:{panel};color:{muted};}}
button:disabled label, button.suggested-action:disabled label, button.default:disabled label {{color:{muted};}}
entry, entry:focus, combobox button {{background-image:none;background-color:{base};color:{fg};border:1px solid {border};border-radius:2px;box-shadow:none;caret-color:{fg};}}
entry:focus, button:focus, button.suggested-action:focus {{outline:2px solid {accent};outline-offset:-2px;box-shadow:none;}}
entry selection {{background-color:{accent};color:{accent_text};}}
''')
# Regression checks run with PySide6 in the existing chroot.
shutil.copyfile('refresh/test_strip_favorites.py','desktop/test_strip_favorites.py')
replace('iso/0100-macaque.hook.chroot','python3 test_appearance_05519.py','python3 test_appearance_05519.py\nQT_QPA_PLATFORM=offscreen MACAQUE_SILENT=1 python3 test_strip_favorites.py')
for name in ('desktop/desktop.py','desktop/strip_favorites.py','desktop/test_strip_favorites.py','desktop/wayland_session.py'):
    ast.parse(Path(name).read_text(),name)
print('Prepared Control Strip Favorites and authentication styling.')
