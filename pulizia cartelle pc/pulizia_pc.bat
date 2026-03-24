@echo off
:: Controllo permessi amministratore
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo Richiedo permessi di amministratore...
    powershell -Command "Start-Process '%~f0' -Verb runAs"
    exit
)

color 0A
echo ===============================
echo   PULIZIA COMPLETA PC
echo ===============================
echo.

echo Pulizia TEMP utente...
del /q /f /s %temp%\* >nul 2>&1
for /d %%x in (%temp%\*) do rd /s /q "%%x" >nul 2>&1

echo Pulizia TEMP sistema...
del /q /f /s C:\Windows\Temp\* >nul 2>&1
for /d %%x in (C:\Windows\Temp\*) do rd /s /q "%%x" >nul 2>&1

echo Pulizia Prefetch...
del /q /f /s C:\Windows\Prefetch\* >nul 2>&1

echo Pulizia Windows Update...
del /q /f /s C:\Windows\SoftwareDistribution\Download\* >nul 2>&1

echo.
echo ✔ Pulizia completata con successo!
echo.
pause