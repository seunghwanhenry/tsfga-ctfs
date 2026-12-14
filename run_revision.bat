@echo off
REM Revision experiment E11 (random-subset reference + size-matched comparison), Windows launcher.
REM Needs results\full\main\selections.json from the full run (already in this repository).
REM About 6-10 core-hours: roughly 20-30 minutes with 16-24 workers. Safe to re-run: finished parts are cached.
cd /d %~dp0
set WORKERS=16
python -u run_experiments.py --preset full --exp random --out results/revision --set workers=%WORKERS% >> results_revision.log 2>&1
python -c "import shutil; shutil.make_archive('results_revision_E11', 'zip', 'results/revision', 'E11_random')"
echo Done. Send results_revision_E11.zip
pause
