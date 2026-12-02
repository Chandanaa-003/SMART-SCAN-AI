# SmartScan AI — Project Rules & Agent Guidelines

## Project Overview
**SmartScan AI** is an AI-Based Barcode Detection and Personalized Food Health Analysis System.

- **Design Direction**: Premium healthcare dashboard — white background, deep green accents, modern typography, clean cards, fully responsive for desktop and mobile.
- **Tech Stack**:
  - **Frontend**: React + Vite + JavaScript + CSS
  - **Backend**: Python + FastAPI
  - **Database**: SQLite
  - **Barcode Scanning**: ZXing Browser (`@zxing/browser`)
  - **Product API**: Open Food Facts
  - **OCR**: Tesseract + OpenCV

## Core Features
1. User registration and login.
2. User health profile and allergies.
3. Food barcode scanning.
4. Real product information retrieval.
5. Personalized allergy and nutrition analysis.
6. Explainable health score.
7. Expiry date extraction using OCR.

## Engineering & Safety Rules
1. **Inspect Before Editing**: Always inspect existing files and workspace structure before making changes.
2. **Separation of Concerns**: Keep `frontend/` and `backend/` strictly separate.
3. **No Duplicate Files**: Do not create duplicate or redundant files.
4. **Minimal Dependencies**: Do not install unnecessary dependencies.
5. **No Invented Product Data**: Never fabricate or hallucinate product names, ingredients, allergens, or nutritional values. Always rely on real data from Open Food Facts or explicit user input.
6. **Never Treat Missing Data as Safe**: If ingredient lists, allergen tags, or nutrition facts are missing or incomplete, explicitly surface the uncertainty/warning to the user—never mark an item as safe by default.
7. **Transparent & Explainable Health Analysis**: Every health score and warning must include clear, human-readable reasons (e.g., which nutrient threshold or allergen triggered the deduction or alert).
8. **No Medical Diagnosis or Treatment**: Provide informational nutrition and allergen insights only. Never claim to diagnose, treat, cure, or prevent any medical condition; include appropriate non-medical disclaimers.
9. **Protect User Health Information**: Hash passwords securely, protect authenticated endpoints, validate ownership on all user-specific resources, and never log or expose sensitive user health profiles or credentials.
10. **Maintainable, Modular Code**: Keep components, services, schemas, and routes clean, small, and single-purpose.
11. **Verify Before Declaring Complete**: Test each feature (API endpoints, database operations, frontend flows, OCR/barcode handling) before marking it complete.

## Git Rules
1. **Never overwrite existing commits** (no force-push, amend, or destructive rebase on shared/existing history).
2. **Never push without checking `git status`** first.
3. **Never commit secrets, `.env` files, or virtual environments** (e.g., `.venv/`, `venv/`, `node_modules/`, `*.db`, `*.sqlite`).
4. **Suggest commit commands after each completed phase**: Report suggested `git add` and `git commit` commands to the user after each phase.
5. **Do not commit or push automatically**: Only commit or push when explicitly instructed by the user.
