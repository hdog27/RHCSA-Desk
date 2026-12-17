"""Read-only lab checks. Works locally or over stdin with Python 3."""
import json
import subprocess
from pathlib import Path

M = 1024**2
TYPE = 'e6d6d379-f507-44c2-a23c-238f2a3df928'


def grade(disks, mounts, swaps, fstab, capacity):
    spares = [d for d in disks if d['type']=='disk' and d['size']==4096*M]
    if len(spares)!=1:
        raise ValueError('Expected exactly one 4 GiB virtual disk')
    disk = spares[0]
    parts = [x for x in disk.get('children',[]) if x['type']=='part']
    if len(parts)>1:
        raise ValueError('Expected at most one partition on the spare')
    part = parts[0] if parts else {}
    lvs = {x['name']:x for x in part.get('children',[]) if x['type']=='lvm'}
    data = lvs.get('deskvg-data',{})
    swap = lvs.get('deskvg-swaplab',{})
    entries = [l.split() for l in fstab.splitlines() if l.strip() and not l.lstrip().startswith('#')]

    def persistent(vol, dest, kind):
        if not vol.get('uuid'):
            return False
        return any(len(x)>=4 and x[0]=='UUID='+vol['uuid'] and (dest is None or x[1]==dest)
                   and x[2]==kind and 'noauto' not in x[3].split(',') for x in entries)
    mounted = bool(data) and (data['maj:min'],'/mnt/deskdata','xfs') in mounts
    vg = any(name.startswith('deskvg-') and not name.startswith('deskvg--') for name in lvs)
    if not vg and part.get('fstype')=='LVM2_member':
        # The kernel device tree cannot show a VG without active LVs.
        vg = part.get('vg')
    return [disk.get('pttype')=='gpt',part.get('size')==2048*M,
            str(part.get('parttype')).lower()==TYPE,part.get('fstype')=='LVM2_member',
            vg, bool(data),data.get('size')==512*M,data.get('fstype')=='xfs',mounted,
            data.get('size')==768*M,mounted and 512*M<capacity<=768*M,
            persistent(data,'/mnt/deskdata','xfs'), swap.get('size')==128*M,
            swap.get('fstype')=='swap', bool(swap) and swap['maj:min'] in swaps,
            persistent(swap,None,'swap')]


def collect():
    cols = 'NAME,TYPE,SIZE,PTTYPE,PARTTYPE,FSTYPE,UUID,MAJ:MIN'
    ds = json.loads(subprocess.check_output(['lsblk','-Jb','-o',cols]))['blockdevices']
    import os
    if os.geteuid()==0:
        for d in ds:
            if d['size']!=4096*M:
                continue
            for p in d.get('children',[]):
                if p.get('fstype')=='LVM2_member' and p['type']=='part':
                    r = subprocess.run(['pvs','--readonly','--noheadings','-o','vg_name','/dev/'+p['name']],
                                       capture_output=True,text=True)
                    if r.returncode==0:
                        p['vg']=r.stdout.strip()=='deskvg'
    mounts = set()
    for line in Path('/proc/self/mountinfo').read_text().splitlines():
        f = line.split()
        mounts.add((f[2], f[4], f[f.index('-')+1]))
    swaps = set()
    for line in Path('/proc/swaps').read_text().splitlines()[1:]:
        if line.split()[1]=='partition':
            n = os.stat(line.split()[0]).st_rdev
            swaps.add(f'{os.major(n)}:{os.minor(n)}')
    size = 0
    if any(m[1]=='/mnt/deskdata' for m in mounts):
        fs = os.statvfs('/mnt/deskdata')
        size = fs.f_blocks*fs.f_frsize
    return grade(ds,mounts,swaps,Path('/etc/fstab').read_text(),size)


if __name__=='__main__':
    try:
        print('LVM1-'+''.join('?' if x is None else str(int(bool(x))) for x in collect()))
    except (OSError,ValueError,subprocess.SubprocessError) as e:
        raise SystemExit('Unable to check storage. '+str(e))
