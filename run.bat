@echo off
echo ========================================
echo    CGD Help Desk - ARIA Bot Starting
echo ========================================

cd /d C:\Users\PC\Desktop\farancgd\cgd_chatbot

echo.
echo [1/4] Installing libraries...
pip install flask flask-cors scikit-learn nltk numpy

echo.
echo [2/4] Setting up database...
python setup.py

echo.
echo [3/4] Training AI model...
python train_model.py

echo.
echo [4/4] Starting server...
echo.
echo ========================================
echo  OPEN THIS IN BROWSER:
echo  http://127.0.0.1:5000
echo ========================================
echo.
python app.py

pause
@echo off
echo ========================================
echo    CGD Help Desk - ARIA Bot Starting
echo ========================================

cd /d C:\Users\PC\Desktop\farancgd\cgd_chatbot

echo.
echo [1/4] Installing libraries...
pip install flask flask-cors scikit-learn nltk numpy

echo.
echo [2/4] Setting up database...
python setup.py

echo.
echo [3/4] Training AI model...
python train_model.py

echo.
echo [4/4] Starting server...
start http://127.0.0.1:5000
python app.py

pause