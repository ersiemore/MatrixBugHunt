# Windows x64 · python -m PyInstaller --clean MatrixBugHunt.spec
from PyInstaller.utils.win32.versioninfo import (
    FixedFileInfo, StringFileInfo, StringStruct, StringTable,
    VarFileInfo, VarStruct, VSVersionInfo,
)

version = (0, 1, 0, 0)
version_string = ".".join(map(str, version))
metadata = VSVersionInfo(
    ffi=FixedFileInfo(filevers=version, prodvers=version, fileType=1),
    kids=[
        StringFileInfo([StringTable("040904B0", [
            StringStruct("ProductName", "Matrix: Bug Hunt"),
            StringStruct("FileDescription", "Matrix: Bug Hunt"),
            StringStruct("OriginalFilename", "MatrixBugHunt.exe"),
            StringStruct("FileVersion", version_string),
            StringStruct("ProductVersion", version_string),
        ])]),
        VarFileInfo([VarStruct("Translation", [1033, 1200])]),
    ],
)

a = Analysis(
    ["main.py"],
    datas=[("assets", "assets")],
    excludes=["tkinter", "unittest", "PIL"],
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz, a.scripts, a.binaries, a.datas, [],
    name="MatrixBugHunt",
    icon="assets/ui/icon.png",
    version=metadata,
    console=False,
    upx=False,
)
