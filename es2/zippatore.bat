@echo off
setlocal
chcp 65001 >nul
 
echo ===============================
echo        CREA FILE ZIP
echo ===============================
echo.
 
set "RAR_EXE=C:\Program Files\WinRAR\WinRAR.exe"
 
if not exist "%RAR_EXE%" (
    echo [ERRORE] WinRAR non trovato in: %RAR_EXE%
    echo Verifica il percorso di installazione.
    pause
    exit /b 1
)
 
set /p SOURCE=Inserisci il percorso da zippare: 
set /p NAME=Nome file zip (es: backup.zip): 
set /p PASSWORD=Inserisci password (lascia vuoto per nessuna): 
 
echo.
echo Scegli il formato di cifratura:
echo   [1] AES-256  (nuovo formato, consigliato)
echo   [2] ZipCrypto (vecchio formato legacy)
echo.
set /p SCELTA=Scelta (1 o 2): 
 
if "%SCELTA%"=="1" goto FORMATO_AES
if "%SCELTA%"=="2" goto FORMATO_ZIPCRYPTO
echo [ERRORE] Scelta non valida.
pause
exit /b 1
 
:FORMATO_AES
set "METODO=AES256"
set "LABEL=AES-256 (nuovo formato)"
goto RIEPILOGO
 
:FORMATO_ZIPCRYPTO
set "METODO=ZipCrypto"
set "LABEL=ZipCrypto (vecchio formato legacy)"
goto RIEPILOGO
 
:RIEPILOGO
set "DEST=%~dp0%NAME%"
echo.
echo Riepilogo:
echo   Sorgente : %SOURCE%
echo   Archivio : %DEST%
echo   Formato  : %LABEL%
if "%PASSWORD%"=="" (
    echo   Password : nessuna
) else (
    echo   Password : ********
)
echo.
 
if "%PASSWORD%"=="" goto SENZA_PASSWORD
if "%METODO%"=="AES256" goto CON_AES
goto CON_ZIPCRYPTO
 
:SENZA_PASSWORD
"%RAR_EXE%" a -afzip "%DEST%" "%SOURCE%" >nul
goto VERIFICA
 
:CON_AES
"%RAR_EXE%" a -afzip "%DEST%" "%SOURCE%" -p%PASSWORD% -mem=AES256 >nul
goto VERIFICA
 
:CON_ZIPCRYPTO
"%RAR_EXE%" a -afzip "%DEST%" "%SOURCE%" -p%PASSWORD% -mzipCrypto >nul
goto VERIFICA
 
:VERIFICA
if exist "%DEST%" (
    echo [OK] Archivio creato con successo!
    echo      %DEST%
) else (
    echo [ERRORE] Creazione archivio fallita.
)
 
echo.
pause