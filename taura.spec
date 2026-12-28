# PyInstaller recipe for the installed app (a folder with Taura.exe). Run "Build EXE.bat" rather than this.
EXCLUDES = ["tkinter", "pytest"] + [f"PySide6.{m}" for m in (
    "Qt3DAnimation", "Qt3DCore", "Qt3DExtras", "Qt3DInput", "Qt3DLogic", "Qt3DRender", "QtBluetooth", "QtCharts",
    "QtDataVisualization", "QtGraphs", "QtNfc", "QtSensors", "QtSerialPort", "QtSql", "QtTest", "QtDesigner",
    "QtHelp", "QtLocation", "QtRemoteObjects", "QtScxml", "QtSpatialAudio", "QtStateMachine", "QtUiTools",
    "QtHttpServer", "QtQuick3D", "QtPdf", "QtWebEngineCore", "QtWebEngineWidgets", "QtWebChannel", "QtOpenGL")]

a = Analysis(["run.py"], datas=[("assets", "assets")],
             hiddenimports=["PySide6.QtTextToSpeech", "PySide6.QtMultimedia", "PySide6.QtSvg", "qrcode", "qrcode.constants"], excludes=EXCLUDES)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="Taura", icon="assets/icon.ico", console=False)
coll = COLLECT(exe, a.binaries, a.datas, name="Taura")
