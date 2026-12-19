"""Run the skill evals on a copy of the plugin, so the suite never ships with it."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]

with tempfile.TemporaryDirectory() as tmp:
    plugin = Path(tmp) / 'coherna'
    shutil.copytree(ROOT / 'plugins/coherna', plugin)
    shutil.copytree(ROOT / 'evals', plugin / 'evals', ignore=shutil.ignore_patterns('results'))
    result = subprocess.run(['claude', 'plugin', 'eval', str(plugin), '--trust-plugin', '--no-publish',
                             '--ablation', 'none', *sys.argv[1:]], check=False)
    results = plugin / 'evals/results'
    if results.is_dir():
        shutil.copytree(results, ROOT / 'evals/results', dirs_exist_ok=True)
sys.exit(result.returncode)
