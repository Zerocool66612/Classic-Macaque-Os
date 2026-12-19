"""Collision-free spatial folder icon positions, in content coordinates."""
from collections import deque


def allocate(keys, saved, width, cell_width, cell_height, moved=None):
    """Reserve existing cells first, then place moved and new items in free cells."""
    keys=list(dict.fromkeys(keys))
    moved=moved or {}
    cols=max(1,width//cell_width)
    used=set()
    positions={}

    def cell(value):
        if not isinstance(value,(list,tuple)) or len(value)!=2:
            return None
        try:
            x,y=value
            if not isinstance(x,(int,float)) or not isinstance(y,(int,float)):
                return None
            return min(cols-1,max(0,round(x/cell_width))),max(0,min(100000,round(y/cell_height)))
        except (ValueError,OverflowError):
            return None

    def put(key,c):
        used.add(c)
        positions[key]=[c[0]*cell_width,c[1]*cell_height]

    def near(start):
        # Search by distance, preferring the next visible cell on ties.
        queue=deque([start]);seen={start}
        while queue:
            x,y=queue.popleft()
            if (x,y) not in used:
                return (x,y)
            for n in ((x+1,y),(x,y+1),(x-1,y),(x,y-1)):
                if 0<=n[0]<cols and n[1]>=0 and n not in seen:
                    seen.add(n);queue.append(n)

    for key in keys:
        if key in moved:continue
        c=cell(saved.get(key))
        if c is not None and c not in used:put(key,c)
    for key in keys:
        if key in moved:
            put(key,near(cell(moved[key]) or (0,0)))
    next_cell=0
    for key in keys:
        if key in positions:continue
        while (next_cell%cols,next_cell//cols) in used:next_cell+=1
        put(key,(next_cell%cols,next_cell//cols))
        next_cell+=1
    return positions


def capture(view):
    from PySide6.QtCore import Qt
    x=view.horizontalScrollBar().value()
    y=view.verticalScrollBar().value()
    return {str(view.item(i).data(Qt.UserRole)):
            [view.visualItemRect(view.item(i)).x()+x,view.visualItemRect(view.item(i)).y()+y]
            for i in range(view.count())}


def layout(f,moved=None,reset=False):
    from PySide6.QtCore import Qt,QPoint
    view=f.icons
    if f.mode!='icons' or f.filter.text() or getattr(f,'in_applications',False):
        return
    if not f.window or f.window.isHidden():
        # attach/resize will lay out once the real viewport geometry exists.
        return
    from classic_files import key
    record=f.d.state.setdefault('folder_views',{}).setdefault(key(f.d,f.path),{})
    saved={} if reset else record.get('positions',{})
    if not isinstance(saved,dict):saved={}
    grid=view.gridSize()
    cw=max(1,grid.width());ch=max(1,grid.height())
    view.doItemsLayout()
    keys=[str(view.item(i).data(Qt.UserRole)) for i in range(view.count())]
    plan=allocate(keys,saved,view.viewport().width(),cw,ch,moved)
    for i,k in enumerate(keys):
        view.setPositionForIndex(QPoint(*plan[k]),view.indexFromItem(view.item(i)))
    # Do not overwrite the saved spatial layout while temporarily spring browsing.
    if getattr(f.spring,'original',None) is None and record.get('positions')!=plan:
        record['positions']=plan
        f.d.persist()


def reposition(f,selected,point):
    view=f.icons
    current=capture(view)
    from PySide6.QtCore import Qt
    first=str(selected[0].data(Qt.UserRole))
    x=point.x()+view.horizontalScrollBar().value()-current[first][0]
    y=point.y()+view.verticalScrollBar().value()-current[first][1]
    moved={}
    for item in selected:
        key=str(item.data(Qt.UserRole))
        moved[key]=[current[key][0]+x,current[key][1]+y]
    layout(f,moved=moved)
