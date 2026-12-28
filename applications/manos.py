#!/usr/bin/env python3
"""MANOS applications: manos.py settings|control|monitor|about|welcome|software"""
import re, shutil, subprocess, sys
from PyQt6.QtCore import QProcess, QTimer, Qt
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import *
import sysinfo
from i18n import T

def out(*cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        return r.stdout if r.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired):
        return None

class Window(QWidget):
    def __init__(self, title):
        super().__init__()
        self.setWindowTitle(T(title)); self.resize(560, 460)
        self.box = QVBoxLayout(self)
        self.proc = None

    def label(self, text):
        l = QLabel(T(text)); l.setWordWrap(True); self.box.addWidget(l); return l

    def button(self, text, fn, enabled=True):
        b = QPushButton(T(text)); b.clicked.connect(lambda _=False: fn())
        b.setEnabled(enabled); self.box.addWidget(b); return b

    def launch(self, *cmd):
        if not QProcess.startDetached(cmd[0], list(cmd[1:]))[0]:
            QMessageBox.warning(self, 'MANOS', f"{T('Başlatılamadı')}: {cmd[0]}")

    def run_logged(self, log, cmd):
        if self.proc and self.proc.state() != QProcess.ProcessState.NotRunning:
            log.appendPlainText(T('Başka bir işlem sürüyor.')); return
        self.proc = p = QProcess(self)
        p.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        p.readyRead.connect(lambda: log.appendPlainText(bytes(p.readAll()).decode(errors='replace').rstrip()))
        p.finished.connect(lambda code, _: log.appendPlainText(T('Tamamlandı.') if code == 0 else f"{T('Hata kodu')}: {code}"))
        p.errorOccurred.connect(lambda _: log.appendPlainText(p.errorString()))
        p.start(cmd[0], cmd[1:])

def settings():
    w = Window('MANOS Ayarlar')
    for name, kcm in [('Görünüm', 'kcm_lookandfeel'), ('Tema (renkler)', 'kcm_colors'), ('Duvar kâğıdı', 'kcm_wallpaper'),
                      ('Ekran', 'kcm_kscreen'), ('Ses', 'kcm_pulseaudio'), ('Ağ', 'kcm_networkmanagement'),
                      ('Bluetooth', 'kcm_bluetooth'), ('Güç yönetimi', 'kcm_powerdevilprofilesconfig'),
                      ('Sistem bilgileri', 'kcm_about-distro')]:
        w.button(name, lambda k=kcm: w.launch('kcmshell6', k), bool(shutil.which('kcmshell6')))
    w.button('Güncellemeler', lambda: w.launch('plasma-discover', '--mode', 'update'), bool(shutil.which('plasma-discover')))
    return w

def control():
    w = Window('MANOS Kontrol Merkezi')
    def toggle(text, state, cmd):
        c = QCheckBox(T(text)); w.box.addWidget(c)
        if state is None:
            c.setEnabled(False); c.setText(f"{T(text)} ({T('bulunamadı')})"); return
        c.setChecked(state)
        def apply(on):
            if out(*cmd(on)) is None:
                QMessageBox.warning(w, 'MANOS', f"{T(text)} {T('değiştirilemedi.')}")
        c.toggled.connect(apply)
    wifi = out('nmcli', 'radio', 'wifi')
    toggle('Wi-Fi', None if wifi is None else wifi.strip() == 'enabled', lambda on: ('nmcli', 'radio', 'wifi', 'on' if on else 'off'))
    bt = out('bluetoothctl', 'show')
    toggle('Bluetooth', None if not bt else 'Powered: yes' in bt, lambda on: ('bluetoothctl', 'power', 'on' if on else 'off'))
    def effects(on):
        for key in ('blurEnabled', 'contrastEnabled', 'translucencyEnabled'):
            out('kwriteconfig6', '--file', 'kwinrc', '--group', 'Plugins', '--key', key, str(on).lower())
        return ('qdbus6', 'org.kde.KWin', '/KWin', 'reconfigure')
    cur = out('kreadconfig6', '--file', 'kwinrc', '--group', 'Plugins', '--key', 'blurEnabled', '--default', 'true')
    toggle('Cam efektleri (düşük donanımda kapatın)', None if cur is None else cur.strip() == 'true', effects)
    vol = out('wpctl', 'get-volume', '@DEFAULT_AUDIO_SINK@')
    m = re.search(r'[\d.]+', vol or '')
    w.label('Ses düzeyi' if m else 'Ses aygıtı bulunamadı')
    s = QSlider(Qt.Orientation.Horizontal); s.setRange(0, 100); s.setEnabled(bool(m)); w.box.addWidget(s)
    if m:
        s.setValue(round(float(m.group()) * 100))
        s.valueChanged.connect(lambda v: out('wpctl', 'set-volume', '@DEFAULT_AUDIO_SINK@', f'{v}%'))
    w.box.addStretch()
    return w

def monitor():
    w = Window('MANOS Sistem İzleyici')
    bars = []
    for name in ('İşlemci', 'Bellek', 'Disk'):
        w.label(name); b = QProgressBar(); w.box.addWidget(b); bars.append(b)
    last = [sysinfo.cpu_times(sysinfo.read('/proc/stat'))]
    def tick():
        now = sysinfo.cpu_times(sysinfo.read('/proc/stat'))
        bars[0].setValue(round(sysinfo.cpu_percent(last[0], now))); last[0] = now
        t, u = sysinfo.meminfo(sysinfo.read('/proc/meminfo')); bars[1].setValue(round(100 * u / t))
        d = shutil.disk_usage('/'); bars[2].setValue(round(100 * d.used / d.total))
    w.timer = QTimer(w); w.timer.timeout.connect(tick); w.timer.start(1000); tick()
    w.box.addStretch()
    return w

def about():
    w = Window('MANOS Hakkında')
    l = w.label(''); l.setPixmap(QPixmap('/usr/share/manos/logo.png').scaled(160, 160)); l.setAlignment(Qt.AlignmentFlag.AlignCenter)
    w.label(sysinfo.summary() + '\n\nYour System. Your Rules.')
    w.box.addStretch()
    return w

def welcome():
    w = Window('MANOS’a Hoş Geldiniz')
    w.label('MANOS’a hoş geldiniz. Buradan başlayın:')
    for name, app in [('Ayarlar', 'settings'), ('Kontrol Merkezi', 'control'), ('Yazılım Merkezi', 'software')]:
        w.button(name, lambda a=app: w.launch(sys.executable, __file__, a))
    w.button('MANOS’u diske kur', lambda: w.launch('pkexec', 'calamares'), bool(shutil.which('calamares')) and 'boot=live' in sysinfo.read('/proc/cmdline'))
    w.box.addStretch()
    return w

def software():
    w = Window('MANOS Yazılım Merkezi')
    q = QLineEdit(); q.setPlaceholderText(T('Debian paketi ara')); w.box.addWidget(q)
    res = QListWidget(); w.box.addWidget(res)
    log = QPlainTextEdit(); log.setReadOnly(True)
    def search():
        term = q.text().strip()
        res.clear()
        if term:
            found = out('apt-cache', 'search', '--', re.escape(term))
            res.addItems((found or '').splitlines()[:200])
            if not res.count(): log.appendPlainText(T('Sonuç yok.'))
    q.returnPressed.connect(search)
    w.button('Ara', search)
    def install():
        item = res.currentItem()
        if not item: return
        pkg = item.text().split()[0]
        if not re.fullmatch(r'[a-z0-9][a-z0-9+.-]+', pkg): return
        if QMessageBox.question(w, 'MANOS', f"{pkg} {T('kurulsun mu?')}") == QMessageBox.StandardButton.Yes:
            w.run_logged(log, ['pkexec', 'apt-get', 'install', '-y', '--no-remove', pkg])
    w.button('Seçili paketi kur', install)
    def flat(app):
        w.run_logged(log, ['sh', '-c', 'flatpak remote-add --user --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo && flatpak install --user -y flathub "$1"', 'sh', app])
    w.button('Heroic Games Launcher kur (Flathub)', lambda: flat('com.heroicgameslauncher.hgl'))
    w.button('Lutris kur (Flathub)', lambda: flat('net.lutris.Lutris'))
    w.box.addWidget(log)
    return w

if __name__ == '__main__':
    apps = {f.__name__: f for f in (settings, control, monitor, about, welcome, software)}
    app = QApplication(sys.argv)
    name = sys.argv[1] if len(sys.argv) > 1 else 'welcome'
    if name not in apps:
        sys.exit(T('Kullanım') + ': manos.py ' + '|'.join(apps))
    win = apps[name](); win.show()
    sys.exit(app.exec())
