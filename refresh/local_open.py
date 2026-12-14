"""Pass local folder and text requests to the running Macaque desktop."""
import os, sys
from pathlib import Path
from urllib.parse import urlsplit, unquote

def local_path(arg):
    if arg.lower().startswith('file:'):
        uri=urlsplit(arg)
        if uri.netloc.lower() not in ('','localhost') or uri.query or uri.fragment:
            raise ValueError('Expected a local file')
        arg=unquote(uri.path,errors='strict')
    if not arg.startswith('/') or any(c in arg for c in '\0\r\n'):
        raise ValueError('Expected an absolute local path')
    return Path(arg)

def dispatch(desktop,arg):
    try:
        path=local_path(arg).resolve(strict=True)
        if path.is_dir():
            return desktop.open_finder(path)
        if not path.is_file():
            raise ValueError('Choose a regular file or folder.')
        if path.stat().st_size>3*1024*1024:
            raise ValueError('Macaque Text opens documents up to 3 MB.')
        with path.open('rb') as stream:
            if b'\0' in stream.read(8192):raise ValueError('This is a binary file.')
        from applications import SimpleText
        return desktop.window(path.name,SimpleText(desktop,path),(660,480))
    except (OSError,ValueError,RuntimeError) as err:
        desktop.error(err)

if __name__=='__main__':
    from session_control import request
    try:
        if len(sys.argv)!=2:raise ValueError('Expected one file or directory.')
        request('local:'+str(local_path(sys.argv[1])))
    except (OSError,ValueError,RuntimeError) as err:
        print(err,file=sys.stderr)
        sys.exit(1)
