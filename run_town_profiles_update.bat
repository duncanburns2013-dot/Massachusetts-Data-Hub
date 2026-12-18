@echo off
REM ============================================================================
REM  Town profiles weekly rebuild - runs on Duncan's PC (residential IP).
REM  The state's DLS Gateway (dls-gw.dor.state.ma.us) sits behind an AWS WAF bot
REM  challenge that GitHub's runners fail (HTTP 202, empty body, verified
REM  2026-12-18), so the rebuild of data/towns runs here, like run_cbp_update.bat.
REM  The GitHub workflow update-town-profiles.yml stays as a retry path: it
REM  reports a warning, not a failure, when it is challenged.
REM  Needs python with openpyxl, pymupdf, pillow; BRIDGE_TOKEN (user env var);
REM  CENSUS_API_KEY (env or .env). About 70 minutes. Safe to double-click.
REM ============================================================================
setlocal
cd /d "%~dp0"

echo [%date% %time%] Checking the clone is clean before syncing...
git diff --quiet HEAD
if errorlevel 1 (
  echo FAILED: tracked files have uncommitted changes in this clone; not syncing, not building.
  exit /b 1
)
git pull --quiet --rebase origin main
if errorlevel 1 (
  echo FAILED: git pull --rebase did not finish.
  exit /b 1
)

echo Rebuilding every town profile...
python update-town-profiles.py --all
REM 75 = the state's site turned us away, nothing written (see the log above).
if errorlevel 76 goto :realerror
if errorlevel 75 (
  echo SKIPPED: nothing committed.
  exit /b 0
)
if errorlevel 1 goto :realerror
goto :committed

:realerror
echo FAILED: update-town-profiles.py errored - nothing committed.
exit /b 1

:committed
git add data/towns towns cards/towns
git diff --cached --quiet && (echo No changes to commit. & exit /b 0)

git commit -m "Auto-update: town profiles (local run)"
git pull --quiet --rebase origin main
git push
echo Done.
