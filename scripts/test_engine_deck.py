"""Adapter contracts; no game files, windows or GPU execution required."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('deck_adapter', Path(__file__).with_name('Start-EngineDeck.py'))
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)


class DeckContracts(unittest.TestCase):
    def test_no_foreign_runtime_flags_leak(self):
        with patch.dict(adapter.os.environ, {'VICTORY_DLSS': '1', 'victory_framegen': '1',
                                            'VICTORY_MAPPING_RANGES': '1', 'PATH': 'host'}, clear=True):
            env = adapter.environment()
        self.assertNotIn('VICTORY_DLSS', env)
        self.assertNotIn('victory_framegen', env)
        self.assertNotIn('VICTORY_MAPPING_RANGES', env)
        self.assertEqual(env['PATH'], 'host')
        self.assertEqual(env['VICTORY_BAKE_TEXTURES_MS'], '0')

    def test_shader_warm_uses_supported_command(self):
        cfg = adapter.core.LauncherConfig(game_dir='folder with spaces', shader_jobs=3)
        self.assertEqual(adapter.deck_command(cfg, 'shaders')[1:],
                         ['translate', '--cache', '--jobs', '3', 'folder with spaces'])
        with self.assertRaises(ValueError):
            adapter.deck_command(cfg, 'preload')

    def test_binary_mismatch_blocks_launch(self):
        with tempfile.TemporaryDirectory() as directory:
            exe, manifest = Path(directory) / 'mock.bin', Path(directory) / 'manifest.json'
            exe.write_bytes(b'synthetic fixture')
            manifest.write_text(json.dumps({'sha256': 'incorrect'}))
            with patch.object(adapter, 'EXE', exe), patch.object(adapter, 'MANIFEST', manifest):
                with self.assertRaises(RuntimeError):
                    adapter.verify()

    def test_duplicate_checkpoint_process_is_detected(self):
        output = '"victory-d009930.exe","123","Console","1","10 K"\n"other.exe","456","Console","1","20 K"'
        with patch.object(adapter.subprocess, 'check_output', return_value=output):
            self.assertEqual(adapter.runtime_pids(), [123])


if __name__ == '__main__':
    unittest.main()
