@echo off
cd /d "%~dp0"
set "STUDIOMDL=D:\STEAM\steamapps\common\GarrysMod\bin\studiomdl.exe"
set "GAME=D:\STEAM\steamapps\common\GarrysMod\garrysmod"
if not "%~1"=="" set "STUDIOMDL=%~1"
if not "%~2"=="" set "GAME=%~2"
py -3 build_railway.py --studiomdl "%STUDIOMDL%" --game "%GAME%" --install-materials
pause
