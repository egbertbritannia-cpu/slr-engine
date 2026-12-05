from pathlib import Path
import subprocess
import uuid
import zipfile

ROOT=Path(__file__).resolve().parents[3]


def test_official_assets_are_packaged():
    version='test-prototype-'+uuid.uuid4().hex[:12]
    archive=ROOT/'dist'/f'slr-engine-{version}.zip'
    try:
        result=subprocess.run(['powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',str(ROOT/'scripts/package.ps1'),'-Version',version],cwd=ROOT,capture_output=True,text=True)
        assert result.returncode==0,result.stderr
        with zipfile.ZipFile(archive) as z:
            names=set(z.namelist())
            assert {'src/slr_engine/ui/mac/fonts/ChiKareGo2SLR.ttf','src/slr_engine/ui/mac/fonts/FindersKeepersSLR.ttf','src/slr_engine/ui/mac/fonts/FONT-NOTICE.txt','src/slr_engine/ui/mac/styles.css','.streamlit/config.toml'} <= names
            assert not any('/tmp/' in n or '__pycache__' in n for n in names)
    finally:
        archive.unlink(missing_ok=True)
        archive.with_suffix('.zip.sha256').unlink(missing_ok=True)
