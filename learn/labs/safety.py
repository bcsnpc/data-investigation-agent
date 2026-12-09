"""Lab-only I/O cage. Production code is not patched or deployed."""
import os,sys,subprocess,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
counts={'network_denied':0,'writes_denied':0,'processes_denied':0}
active=False
class LabDenied(PermissionError):pass

def renderer_command(command):
    executable=shutil.which('node')
    if not executable:return False
    expected=[executable,str(ROOT/'learn/labs/render.cjs')]
    return list(command)==expected if isinstance(command,(list,tuple)) else command==subprocess.list2cmdline(expected)

def audit(event,args):
    if not active:return
    if event in ('socket.connect','socket.connect_ex','socket.getaddrinfo','socket.sendto','socket.bind','urllib.Request'):
        counts['network_denied']+=1;raise LabDenied('LAB_NETWORK_FORBIDDEN')
    if event=='subprocess.Popen':
        if not renderer_command(args[1]):counts['processes_denied']+=1;raise LabDenied('LAB_PROCESS_FORBIDDEN')
    if event=='os.posix_spawn':
        if args[0]!=shutil.which('node') or not renderer_command(args[1]):
            counts['processes_denied']+=1;raise LabDenied('LAB_PROCESS_FORBIDDEN')
    if event in ('os.system','os.exec','os.spawn'):
        counts['processes_denied']+=1;raise LabDenied('LAB_PROCESS_FORBIDDEN')
    if event=='open':
        mode=args[1];flags=args[2]
        if isinstance(mode,str) and any(x in mode for x in 'wax+') or isinstance(flags,int) and flags&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND):
            counts['writes_denied']+=1;raise LabDenied('LAB_WRITE_FORBIDDEN')
    if event in ('os.remove','os.rename','os.rmdir','os.mkdir','os.chmod','os.truncate','os.link','os.symlink','os.utime'):
        counts['writes_denied']+=1;raise LabDenied('LAB_WRITE_FORBIDDEN')

def install():
    global active
    sys.dont_write_bytecode=True
    os.environ['DIA_LIVE_ACCESS_DISABLED']='1'
    os.environ.pop('DIA_DEMO_PROGRESS',None)
    sys.addaudithook(audit);active=True
