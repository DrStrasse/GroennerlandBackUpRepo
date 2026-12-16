"""V07.4: export door-capable assets from the included current scene. Unchanged track sources are retained."""
from pathlib import Path
import runpy
runpy.run_path(str(Path(__file__).with_name('export_doors.py')),run_name='__main__')
