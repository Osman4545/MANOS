"""Qt-free system readers (unit testable)."""
import shutil
from i18n import T

def meminfo(text):
    d = {l.split(':')[0]: int(l.split()[1]) for l in text.splitlines() if ':' in l and len(l.split()) > 1}
    return d['MemTotal'] * 1024, (d['MemTotal'] - d['MemAvailable']) * 1024

def cpu_times(text):
    v = [int(x) for x in text.splitlines()[0].split()[1:9]]
    return sum(v), v[3] + v[4]

def cpu_percent(a, b):
    total = b[0] - a[0]
    return 0.0 if total <= 0 else 100.0 * (1 - (b[1] - a[1]) / total)

def read(path):
    with open(path, encoding='utf-8', errors='replace') as f:
        return f.read()

def gib(n):
    return f'{n / 2**30:.1f} GiB'

def summary():
    cpu = next((l.split(':', 1)[1].strip() for l in read('/proc/cpuinfo').splitlines() if l.startswith('model name')), '?')
    total, used = meminfo(read('/proc/meminfo'))
    d = shutil.disk_usage('/')
    return (f'MANOS 0.1.0\n{T("Çekirdek")}: {read("/proc/sys/kernel/osrelease").strip()}\n'
            f'{T("İşlemci")}: {cpu}\n{T("Bellek")}: {gib(used)} / {gib(total)}\n{T("Disk")}: {gib(d.used)} / {gib(d.total)}')
