"""Engine Deck interface for the local d009930 checkpoint."""
from pathlib import Path
import datetime
import hashlib
import json
import os
import subprocess
import sys
import csv
import io

REPO = Path(__file__).resolve().parent.parent
WORKSPACE = REPO.parent
ROOT = Path(os.environ.get('VICTORY_DECK_ROOT', str(WORKSPACE / 'public-changes-dedsec')))
sys.path[:0] = [str(ROOT / 'launcher'), str(ROOT / 'launcher' / 'vendor')]
import core
import app

EXE = WORKSPACE / 'victory-8gb/target/release/victory-d009930.exe'
MANIFEST = WORKSPACE / 'auditoria/deck-d009930.json'

def environment():
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith('VICTORY_')}
    # Default branch of scripts/Start-Reference.ps1 at d009930.
    settings = {
        'CONFIG': str(WORKSPACE / 'auditoria/victory-8gb-local.toml'),
        'DXIL': r'C:\Program Files (x86)\Windows Kits\10\bin\10.0.26100.0\x64\dxil.dll',
        'DISPLAY_MODE': '1280x720', 'LOG': 'info', 'PIPELINE_SMALL_FIRST': '1',
        'BAKE_TEXTURES_MS': '0', 'TEXTURE_DROP_MIPS': '1', 'SMALL_TEXTURE_KB': '0',
        'QUEUE2': '1', 'INDIRECT_WINDOW': '1', 'ASYNC_SUBMIT': '1',
        'ASYNC_SUBMIT_SAFE': '1', 'CARD_HASH_WIDE': '1', 'LATE_WAIT': '2',
        'BACK_SETTLE': '0',
    }
    env.update({'VICTORY_' + k: v for k, v in settings.items()})
    return env

def command():
    return [str(EXE), 'run', str(WORKSPACE / 'GTA6.Xbox.v1.0.2.1-CYBERLEEK/game_scarlett_master.exe'),
            '--execute', '--console', 'series-s', '--unimplemented', 'trap']

def deck_command(cfg, action):
    if action == 'play':
        return command()
    if action == 'shaders':
        return [str(EXE), 'translate', '--cache', '--jobs', str(cfg.shader_jobs), cfg.game_dir]
    raise ValueError('Este runtime aquece pipelines durante o jogo; não oferece preload separado.')

def verify():
    receipt = json.loads(MANIFEST.read_text(encoding='utf-8-sig'))
    digest = hashlib.sha256(EXE.read_bytes()).hexdigest()
    if digest.lower() != receipt['sha256'].lower():
        raise RuntimeError('O executável difere do checkpoint compilado.')
    return receipt

def runtime_pids():
    output = subprocess.check_output(['tasklist', '/FO', 'CSV', '/NH'], text=True,
        encoding='utf-8', errors='replace', creationflags=subprocess.CREATE_NO_WINDOW, timeout=5)
    names = {'victory.exe', 'victory-rx580.exe', 'razda4a_xen.exe', EXE.name.lower()}
    return [int(row[1]) for row in csv.reader(io.StringIO(output))
            if len(row) >= 2 and row[0].lower() in names and row[1].isdigit()]

class CheckpointDeck(app.VictoryEngineDeckApp):
    def _silent_update_check(self):
        pass

    def _refresh_ui(self):
        self.cfg.mem_clean_enabled = False
        super()._refresh_ui()
        self.root.title('Victory Engine Deck · Victory RTX2080 · d009930')
        self.canvas.itemconfigure(self.txt_header_engine, text='VICTORY RTX2080 — d009930')
        self.canvas.itemconfigure(self.txt_header_tech, text='ÚLTIMO COMMIT LOCAL · PERFIL ORIGINAL')
        self.canvas.itemconfigure(self.txt_profile_summary, text='SERIES S · 720p · Saves e cache originais')
        self.canvas.itemconfigure(self.txt_status_hint, text='Versão d009930 · configurações do iniciador original')
        for btn in [self.btn_top_deps, self.btn_top_updates, self.btn_side_cfg,
                    self.btn_mem_toggle, self.btn_mem_now, self.btn_change_dir,
                    self.btn_warm_pipes, self.btn_preload_all,
                    *self.engine_buttons.values(), *self.preset_buttons]:
            btn.set_enabled(False)
        self.engine_buttons['nvidia'].set_style('RTX 2080 · LOCAL', (22,32,48), (28,42,62), subtitle='Checkpoint d009930')
        for idx, btn in enumerate(self.preset_buttons):
            btn.set_style('PERFIL ORIGINAL' if idx == 0 else '—', (22,32,48), (28,42,62),
                          subtitle='Series S · 720p' if idx == 0 else '')
        self.btn_top_deps.set_style('RUNTIME LOCAL', (22,32,48), (28,42,62))
        self.btn_warm_pipes.set_style('PIPELINES NO JOGO', (22,32,48), (28,42,62), subtitle='Preparados durante a execução')
        self.btn_preload_all.set_style('PRELOAD INDISPONÍVEL', (22,32,48), (28,42,62), subtitle='Use AQUECER SHADERS')
        if not self.game_proc:
            self.canvas.itemconfigure(self.txt_status, text='Checkpoint pronto para iniciar')

    def _tick(self):
        self.cfg.mem_clean_enabled = False
        super()._tick()
        self.canvas.itemconfigure(self.txt_mem_status, text='Memória gerenciada pelo runtime original')

    def _on_play_or_stop(self):
        if self.game_proc is not None and self.game_proc.poll() is None:
            return super()._on_play_or_stop()
        if self.job_proc is not None and self.job_proc.poll() is None:
            app.messagebox.showinfo('Aquecimento ativo', 'Aguarde ou pare o aquecimento antes de iniciar.')
            return
        if runtime_pids():
            app.messagebox.showwarning('Jogo aberto', 'Encerre a outra execução antes de iniciar.')
            return
        try:
            receipt = verify()
            logs = WORKSPACE / 'victory-diagnostics' / ('deck-d009930-' + datetime.datetime.now().strftime('%Y%m%d-%H%M%S'))
            logs.mkdir(parents=True)
            with (logs / 'stdout.txt').open('w') as out, (logs / 'stderr.txt').open('w') as err:
                self.game_proc = subprocess.Popen(command(), cwd=self.cfg.game_dir, env=environment(),
                                                  stdout=out, stderr=err, creationflags=subprocess.CREATE_NO_WINDOW)
            receipt.update(pid=self.game_proc.pid, argv=command(), environment={k:v for k,v in environment().items() if k.startswith('VICTORY_')})
            (logs / 'session.json').write_text(json.dumps(receipt, indent=2), encoding='utf-8')
            self._log(f'Checkpoint d009930 iniciado · PID {self.game_proc.pid}')
            self._refresh_ui()
        except Exception as exc:
            app.messagebox.showerror('Falha ao iniciar checkpoint', str(exc))

    def _start_warm_job(self, action):
        if action != 'shaders':
            return
        verify()
        if runtime_pids():
            app.messagebox.showinfo('Runtime ativo', 'Encerre a execução existente antes de aquecer shaders.')
            return
        return super()._start_warm_job(action)

def main():
    verify()
    if '--check' in sys.argv:
        result = subprocess.run([str(EXE), 'config'], env=environment(), capture_output=True, text=True)
        print(result.stdout, result.stderr)
        raise SystemExit(result.returncode)
    cfg = core.LauncherConfig(victory_exe=str(EXE),
        game_dir=str(WORKSPACE / 'GTA6.Xbox.v1.0.2.1-CYBERLEEK'),
        data_dir=str(WORKSPACE / 'victory-data'), cache_dir=str(WORKSPACE / 'victory-8gb-cache'),
        stream_cache_dir=str(ROOT / 'stream-cache'), mem_clean_enabled=False, dlss_mode='off', hud_panel=False)
    cfg.save = lambda path=None: None  # This fixed profile must not overwrite upstream preferences.
    # Separate configuration: the upstream Deck settings remain recoverable.
    core.LauncherConfig.load = classmethod(lambda cls, path=None: cfg)
    # Route the Deck's shader worker through the local CLI and original profile.
    app.build_victory_env = lambda cfg: environment()
    app.build_command = deck_command
    app.ensure_seeded_dirs = lambda cfg: []
    app.backup_saves = lambda data: core.backup_saves(data, WORKSPACE / 'victory-backups')
    app._enable_dpi_awareness()
    window = app.tk.Tk()
    deck = CheckpointDeck(window)
    if '--play' in sys.argv:
        window.after(1000, deck._on_play_or_stop)
    window.mainloop()

if __name__ == '__main__':
    main()
