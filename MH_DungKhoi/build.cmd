@echo off
cd /d "%~dp0"
setlocal
set "R=C:\Program Files\Rhino 8\System"
"%SystemRoot%\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /target:library /codepage:65001 /optimize+ /out:MHDungKhoi.rhp "/r:%R%\RhinoCommon.dll" "/r:%R%\Eto.dll" /r:System.Drawing.dll /r:System.Core.dll /r:netstandard.dll "/r:%R%\Rhino.UI.dll" /r:System.Runtime.Serialization.dll *.cs
