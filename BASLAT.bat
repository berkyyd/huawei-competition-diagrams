@echo off
chcp 65001 >nul
cls
echo.
echo ============================================================
echo    Huawei Cloud Tech Recommender
echo    RAG Tabanli Teknoloji Oneri Sistemi
echo ============================================================
echo.

REM .env kontrolu
if not exist .env (
    echo [HATA] .env dosyasi bulunamadi!
    echo.
    echo .env dosyasi olusturun:
    echo OPENAI_API_KEY=sk-your-key-here
    echo.
    pause
    exit /b 1
)

REM API key kontrolu
findstr /C:"your_openai_api_key_here" .env >nul
if %errorlevel%==0 (
    echo [UYARI] OpenAI API key ayarlanmamis!
    echo.
    echo .env dosyasini duzenleyin:
    notepad .env
    echo.
    echo API key'i girdikten sonra bu dosyayi tekrar calistirin.
    echo.
    pause
    exit /b 1
)

echo [OK] .env dosyasi bulundu
echo.

REM data klasoru kontrolu
if not exist data (
    echo [Bilgi] data klasoru olusturuluyor...
    mkdir data
)

REM PDF kontrolu
set pdfcount=0
for %%f in (data\*.pdf) do set /a pdfcount+=1

if %pdfcount%==0 (
    echo [Bilgi] data\ klasorunde PDF bulunamadi
    echo.
    echo PDF yuklemek icin:
    echo 1. Tarayicidan manuel yukleyin, veya
    echo 2. huawei.pdf dosyasini data\ klasorune kopyalayin
    echo.
) else (
    echo [OK] %pdfcount% adet PDF dosyasi bulundu
    echo.
)

echo Server baslatiliyor...
echo.
echo Frontend: http://localhost:8000/static/index.html
echo API Docs: http://localhost:8000/docs
echo.
echo Durdurmak icin Ctrl+C basin
echo.
echo ============================================================
echo.

python run.py

pause

