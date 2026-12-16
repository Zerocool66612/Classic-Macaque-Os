"""Macaque Web page scroll bars. No page permissions or network access required."""
import json

def source(mode):
    face,track,edge,shadow,ink,press={
        'classic':('#d4d4d4','#aaa','#fff','#555','#171717','#999'),
        'dark':('#565b60','#282c30','#858d94','#15171a','#fafafa','#42474c'),
        'light':('#e6e9e6','#cbd1ce','#fff','#75847c','#17241f','#bbc4bf')
    }.get(mode,('#d4d4d4','#aaa','#fff','#555','#171717','#999'))
    css=f"""
    @media (forced-colors: none) {{
    html,body {{scrollbar-color:auto!important;scrollbar-width:auto!important}}
    ::-webkit-scrollbar {{width:16px!important;height:16px!important}}
    ::-webkit-scrollbar-track,::-webkit-scrollbar-corner {{
      background:{track}!important;box-shadow:inset 0 0 0 1px {shadow}!important}}
    ::-webkit-scrollbar-thumb,::-webkit-scrollbar-button {{
      background:{face}!important;border:1px solid {ink}!important;border-radius:0!important;
      box-shadow:inset 2px 2px {edge},inset -2px -2px {shadow}!important}}
    ::-webkit-scrollbar-thumb:vertical {{
      min-height:26px!important;
      background:repeating-linear-gradient(to bottom,{shadow} 0 1px,{edge} 1px 2px) center/8px 6px no-repeat {face}!important}}
    ::-webkit-scrollbar-thumb:horizontal {{
      min-width:26px!important;
      background:repeating-linear-gradient(to right,{shadow} 0 1px,{edge} 1px 2px) center/6px 8px no-repeat {face}!important}}
    ::-webkit-scrollbar-thumb:active,::-webkit-scrollbar-button:active {{
      background-color:{press}!important;box-shadow:inset 2px 2px {shadow},inset -2px -2px {edge}!important}}
    ::-webkit-scrollbar-button {{display:none!important}}
    """
    for axis,direction,end,points in [
        ('vertical','decrement','start','4 0,8 6,0 6'),
        ('vertical','increment','end','0 2,8 2,4 8'),
        ('horizontal','decrement','start','0 4,6 0,6 8'),
        ('horizontal','increment','end','2 0,8 4,2 8')]:
        from urllib.parse import quote
        glyph=quote(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 8 8"><polygon points="{points}" fill="{ink}"/></svg>')
        css+=f"""::-webkit-scrollbar-button:{axis}:{direction}:{end} {{
            display:block!important;width:16px!important;height:16px!important;
            background:url("data:image/svg+xml,{glyph}") center/8px 8px no-repeat {face}!important}}
        """
    return """(() => {
      if (!document.documentElement || !(document instanceof HTMLDocument)) return;
      let node=globalThis.__macaqueScrollStyle;
      if (!node || !node.isConnected) {
        node=document.createElement('style');
        (document.head || document.documentElement).appendChild(node);
        globalThis.__macaqueScrollStyle=node;
      }
      node.textContent="""+json.dumps(css+'}')+""";
    })();"""

def install(page,mode,live=False):
    from PySide6.QtWebEngineCore import QWebEngineScript as Script
    world=Script.ScriptWorldId.ApplicationWorld.value
    scripts=page.scripts()
    name='Macaque scrollbars'
    for old in scripts.toList():
        if old.name()==name:scripts.remove(old)
    script=Script()
    script.setName(name)
    script.setWorldId(world)
    script.setInjectionPoint(Script.InjectionPoint.DocumentReady)
    script.setRunsOnSubFrames(True)
    code=source(mode)
    script.setSourceCode(code)
    scripts.insert(script)
    if live:page.runJavaScript(code,world)
