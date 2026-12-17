"""Optional Practice desk integration. Run with python3 install.py or python3 install.py --remove."""
from pathlib import Path
import sys,os,tempfile,shutil
def update(target,remove=False):
    orig=target.read_text()
    backup=target.with_suffix('.py.before-desk')
    if remove:
        if not backup.exists() or orig!=patched(backup.read_text()):
            raise SystemExit('No matching original. No changes made.')
        os.replace(backup,target)
        return
    if backup.exists(): raise SystemExit('Backup exists. Remove the old integration first.')
    result=patched(orig)
    compile(result,str(target),'exec')
    with tempfile.NamedTemporaryFile(dir=target.parent,delete=False) as f:
        f.write(result.encode())
    shutil.copymode(target,f.name)
    shutil.copy2(target,backup)
    os.replace(f.name,target)
def patched(src):
    mark='        if u.path == "/":\n            self._send(exam_page())'
    label='<b>Practice mode</b>'
    if src.count(mark)!=1 or src.count(label)!=1 or 'def is_practice():' not in src:
        raise SystemExit('Simulator version mismatch. No changes made.')
    page=Path(__file__).with_name('Desk.html').read_text()
    for required in ('def paper(', 'def prompt_text(', 'def meta(', '"/api/aid"', '"/api/check"', 'TASK_ID =', 'def is_practice(', 'self.headers.get("Origin")'):
        if required not in src: raise SystemExit('Incompatible viewer. No changes made.')
    route=Path(__file__).with_name("routes.txt").read_text().replace("DESK_CONTENT",repr(page))
    return src.replace(mark,route+mark).replace(label,label+" &nbsp; <a href='/practice-desk' target='_blank' rel='noopener'>Open Practice desk</a>")
if __name__=='__main__':
    if sys.argv[1:] not in ([],['--remove'],['--check']): raise SystemExit('Use no options, --check or --remove')
    target=Path('/opt/rhcsa-sim/tui/exam_web.py')
    if not target.is_file() or target.is_symlink(): raise SystemExit('Installed viewer not found. No changes made.')
    if sys.argv[1:]==['--check']:
        compile(patched(target.read_text()),str(target),'exec')
        print('Compatible viewer structure. Nothing changed.')
        sys.exit()
    update(target,len(sys.argv)>1)
    print('Done. Restart just the web viewer to load the change.')
