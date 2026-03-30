import os
import subprocess
import sys
import tempfile
from pathlib import Path


def find_freecad_bin() -> str | None:
	configured_path = os.environ.get("FREECAD_BIN")
	if configured_path and Path(configured_path).exists():
		return configured_path

	candidate_paths = [
		r"E:\Startupt\startuptfinal\FreeCAD_1.0.2-conda-Windows-x86_64-py311\bin",
		r"C:\Program Files\FreeCAD 1.0\bin",
		r"C:\Program Files\FreeCAD 0.21\bin",
		r"C:\Program Files\FreeCAD\bin",
	]

	for candidate in candidate_paths:
		if Path(candidate).exists():
			return candidate

	return None


def run_freecadcmd_check(freecad_bin: str) -> tuple[bool, str]:
	"""Run a tiny script with FreeCADCmd to validate installation regardless of host Python version."""
	freecadcmd = Path(freecad_bin) / "freecadcmd.exe"
	if not freecadcmd.exists():
		return False, f"FreeCADCmd not found at: {freecadcmd}"

	test_script = "import FreeCAD as App\ndoc = App.newDocument('TestDoc')\nprint('FreeCAD loaded:', doc.Name)"

	with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False, encoding="utf-8") as tmp:
		tmp.write(test_script)
		tmp_path = tmp.name

	try:
		result = subprocess.run(
			[str(freecadcmd), tmp_path],
			capture_output=True,
			text=True,
			timeout=30,
		)
		if result.returncode == 0 and "FreeCAD loaded:" in result.stdout:
			return True, result.stdout.strip()
		return False, (result.stderr or result.stdout).strip()
	finally:
		try:
			os.unlink(tmp_path)
		except OSError:
			pass


freecad_bin = find_freecad_bin()

if not freecad_bin:
	print("FreeCAD was not found.")
	print("Set the FREECAD_BIN environment variable to your FreeCAD bin folder,")
	print("or install FreeCAD in a standard Windows location and try again.")
	sys.exit(1)

if freecad_bin not in sys.path:
	sys.path.append(freecad_bin)

try:
	import FreeCAD as App
except ImportError:
	# Fallback for Python version mismatch: validate with FreeCAD's own CLI runtime.
	ok, output = run_freecadcmd_check(freecad_bin)
	if ok:
		print(output)
		print("Using FreeCAD from:", freecad_bin)
		sys.exit(0)
	print(f"FreeCAD could not be imported from host Python using: {freecad_bin}")
	print("Tried FreeCADCmd fallback but it also failed.")
	print(output)
	sys.exit(1)

doc = App.newDocument("TestDoc")
print("FreeCAD loaded:", doc.Name)
print("Using FreeCAD from:", freecad_bin)