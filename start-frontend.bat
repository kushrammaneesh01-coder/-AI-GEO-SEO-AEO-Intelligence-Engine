@echo off
echo ============================================
echo   AI SEO Platform - Starting Frontend
echo ============================================

cd /d "%~dp0frontend"

echo Starting Next.js dev server at http://localhost:3000
echo.
npm run dev
