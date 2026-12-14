#include <LayerShellQt/Window>
#include <QWidget>
#include <QWindow>
#include <QScreen>
#include <QMargins>
using Layer = LayerShellQt::Window;
extern "C" bool panel_attach(QWidget *host, QScreen *screen, bool top) {
    host->winId();
    auto *window=host->windowHandle();
    if (!window) return false;
    window->setScreen(screen);
    auto *layer=Layer::get(window);
    if (!layer) return false;
    Layer::Anchors anchors;
    anchors.setFlag(Layer::AnchorLeft);
    if (top) anchors.setFlag(Layer::AnchorRight);
    anchors.setFlag(top ? Layer::AnchorTop : Layer::AnchorBottom);
    layer->setAnchors(anchors);
    layer->setLayer(Layer::LayerOverlay);
    layer->setExclusiveZone(-1);
    layer->setKeyboardInteractivity(Layer::KeyboardInteractivityNone);
    return true;
}
extern "C" void panel_place(QWidget *host,int left,int bottom,int zone,bool overlay) {
    auto *layer=Layer::get(host->windowHandle());
    if (!layer) return;
    layer->setLayer(overlay ? Layer::LayerOverlay : Layer::LayerTop);
    layer->setMargins(QMargins(left,0,0,bottom));
    layer->setExclusiveZone(zone);
}
