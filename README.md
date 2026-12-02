# 🥗 SmartScan AI
### AI-Based Barcode Detection and Personalized Food Health Analysis System

<p align="center">
  <b>Scan Smart. Understand Better. Choose Healthier.</b>
</p>

SmartScan AI is an intelligent food product analysis system that helps users understand whether a food product may be suitable for their individual health conditions and allergies.

The system allows users to scan a food product barcode and automatically retrieves its ingredients and nutritional information. Based on the user's registered allergies and existing health conditions, SmartScan AI analyses the available product information and provides personalized insights, potential warnings, and nutritional explanations.

Instead of displaying only general product information, SmartScan AI aims to make food analysis more personalized and understandable.

---

## 📌 Table of Contents

- [About the Project](#-about-the-project)
- [Problem Statement](#-problem-statement)
- [Proposed Solution](#-proposed-solution)
- [Key Features](#-key-features)
- [How It Works](#-how-it-works)
- [Personalized Health Analysis](#-personalized-health-analysis)
- [System Architecture](#-system-architecture)
- [Technology Stack](#-technology-stack)
- [Project Structure](#-project-structure)
- [Installation and Setup](#-installation-and-setup)
- [API and Data Sources](#-api-and-data-sources)
- [Future Enhancements](#-future-enhancements)
- [Limitations and Safety](#-limitations-and-safety)
- [Contributing](#-contributing)
- [License](#-license)

---

## 📖 About the Project

SmartScan AI is designed to improve the way consumers understand packaged food products.

Food labels contain important information such as ingredients, nutritional values, allergens, and expiry dates. However, understanding these details and determining their relevance to individual health conditions can be challenging.

SmartScan AI addresses this challenge through barcode scanning and personalized health analysis.

Users provide their existing health conditions and allergies, if any. When a food product is scanned, the system retrieves its information and compares the available ingredients and nutritional values with the user's health profile.

The system then provides understandable insights about:

- Potential allergens.
- Nutritional benefits.
- Nutritional concerns.
- Health-condition-related ingredient information.
- Product suitability based on available data.
- Expiry-date information through OCR.

### 🎯 Project Goal

To develop an intelligent food product analysis platform that connects product information with individual health requirements and supports informed food purchasing decisions.

---

## ❗ Problem Statement

Consumers often find it difficult to understand whether food products are suitable for their individual health conditions and allergies.

Traditional product labels provide general ingredient and nutritional information but do not automatically explain how these details relate to a person's specific health requirements.

Manually checking ingredients, nutritional values, and allergy information can be time-consuming and confusing.

Therefore, an intelligent system is needed to scan food product barcodes, retrieve product information, and analyse ingredients and nutritional values based on user-provided allergies and health conditions.

---

## 💡 Proposed Solution

SmartScan AI proposes a barcode-based personalized food analysis system.

The application collects the user's allergies and existing health conditions. When the user scans a food product, the system:

1. Detects and decodes the product barcode.
2. Retrieves product information from an external product database.
3. Extracts ingredients and nutritional information.
4. Analyses potential allergens.
5. Evaluates relevant nutritional values according to the user's health profile.
6. Provides personalized explanations and warnings.
7. Displays an estimated product health score.
8. Uses OCR to extract expiry-date information from product images.

The main innovation is the **Personalized Health Intelligence Engine**, which connects food product information with the user's individual health profile.

---

## ✨ Key Features

### 1. 📷 Smart Barcode Scanning
- Scan food product barcodes using a camera.
- Decode barcode information.
- Identify products through their unique barcode numbers.

### 2. 🔍 Automatic Product Information Retrieval
- Retrieve product information using an external product database.
- Display product name and brand.
- Retrieve ingredients and nutritional values.
- Present available product information in an understandable format.

### 3. 🧬 Personalized Health Intelligence Engine

The central feature of SmartScan AI.

- Collects user-provided health conditions and allergies.
- Automatically evaluates available product ingredients and nutritional information.
- Identifies potential nutritional concerns.
- Highlights relevant nutritional benefits.
- Generates personalized explanations based on the user's profile.

### 4. ⚠️ Allergy Detection
- Compares product ingredient information with the user's registered allergies.
- Identifies potential allergen matches.
- Displays warnings when relevant ingredients or allergen declarations are found.
- Indicates when information is missing or insufficient.

### 5. ❤️ Health-Condition-Based Food Analysis

The system evaluates nutritional information according to selected health conditions.

Examples include:

| Health Condition | Nutritional Factors |
|---|---|
| Diabetes | Sugar, total carbohydrates and dietary fibre |
| High Blood Pressure | Sodium |
| High Cholesterol | Saturated fat and trans fat |
| Iron Deficiency | Iron content |
| Kidney Disease | Sodium, potassium, phosphorus and protein |

*The analysis uses relevant nutritional information and validated dietary guidance. It does not diagnose or treat medical conditions.*

### 6. 📊 Estimated Health Score
- Provides an informational estimate based on available nutritional information.
- Helps users understand product characteristics.
- Considers relevant nutritional factors.
- Explains the basis of the score where possible.

### 7. 📅 Expiry Date Detection
- Uses Optical Character Recognition (OCR).
- Extracts printed expiry-date information from product images.
- Helps users identify expired or soon-to-expire products when the date is readable.

### 8. 📱 User-Friendly Interface
- Simple product scanning experience.
- Personalized product reports.
- Clear warnings and nutritional insights.
- Easy-to-understand product information.

---

## ⚙️ How It Works

The SmartScan AI workflow follows these steps:

```text
          START
            |
            v
     User Registration
            |
            v
   Enter Health Conditions
       and Allergies
            |
            v
      Scan Barcode
            |
            v
    Decode Barcode Number
            |
            v
  Retrieve Product Information
    (Open Food Facts API)
            |
            v
  Extract Ingredients and
   Nutritional Information
            |
            v
   Personalized Health
       Analysis Engine
            |
       +----+----+
       |         |
       v         v
  Allergy     Nutritional
  Analysis      Analysis
       |         |
       +----+----+
            |
            v
   Generate Personalized
        Product Report
            |
            v
      Display Results
            |
            v
           END
```

**Additional Process:** Product images can be processed using OCR to extract expiry-date information.

---

## 🧠 Personalized Health Analysis

The Personalized Health Intelligence Engine is the main differentiating component of SmartScan AI.

### Example Scenario

Suppose three users scan the same food product.

| User | Health Profile | Analysis |
|---|---|---|
| User A | Diabetes | Evaluates sugar, carbohydrates and fibre |
| User B | High Blood Pressure | Evaluates sodium content |
| User C | Peanut Allergy | Checks available ingredient and allergen information |

Although the scanned product is the same, the system generates different insights according to each user's health profile.

### Analysis Categories

| Category | Meaning |
|---|---|
| 🟢 Potential Benefit | A nutrient may be relevant to the user's nutritional needs |
| 🟡 Needs Attention | A nutritional factor may require monitoring |
| 🔴 Potential Risk | A potential allergen or relevant concern is detected |
| ⚪ Insufficient Information | Available product data is not enough to make an assessment |

The system must not assume that missing information means a product is safe.

---

## 🏗️ System Architecture

SmartScan AI follows a frontend-backend architecture.

```text
       USER
         |
         v
  REACT + VITE FRONTEND
         |
         v
      FASTAPI
       BACKEND
         |
    +----+----------------+
    |         |            |
    v         v            v
 Barcode   Product      User Profile
 Scanner   API          and Database
    |         |
    |         v
    |    Product Details
    |    Ingredients
    |    Nutrition
    |         |
    +----+----+
         |
         v
 PERSONALIZED HEALTH
   INTELLIGENCE ENGINE
         |
         v
  ALLERGY AND NUTRITION
       ANALYSIS
         |
         v
   PERSONALIZED REPORT
         |
         v
     USER INTERFACE
```

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| React.js | Frontend development |
| Vite | Frontend development environment |
| Python | Backend programming |
| FastAPI | Backend API development |
| SQLite | Database management |
| ZXing | Barcode scanning and decoding |
| Open Food Facts API | Product information retrieval |
| Tesseract OCR | Expiry-date text extraction |
| OpenCV | Image processing |

### Frontend
- React.js
- Vite
- JavaScript
- CSS

### Backend
- Python
- FastAPI
- REST APIs

### Database
- SQLite

### External Services and Libraries
- Open Food Facts API
- ZXing
- Tesseract OCR
- OpenCV

---

## 📂 Project Structure

A suggested project structure:

```text
SmartScan-AI/
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── hooks/
│   │   ├── assets/
│   │   ├── App.jsx
│   │   └── main.jsx
│   │
│   ├── package.json
│   └── vite.config.js
│
├── backend/
│   ├── app/
│   │   ├── routes/
│   │   ├── services/
│   │   ├── models/
│   │   ├── database/
│   │   ├── barcode/
│   │   ├── health_analysis/
│   │   └── ocr/
│   │
│   ├── main.py
│   └── requirements.txt
│
├── docs/
│
├── .gitignore
└── README.md
```

*This is a suggested structure. Adjust it to match the actual implementation.*

---

## 🚀 Installation and Setup

### Prerequisites

Install the following before running the project:

- Python 3.10 or later.
- Node.js and npm.
- Git.
- Visual Studio Code (recommended).

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

```bash
cd SmartScan-AI
```

### 2. Backend Setup

Navigate to the backend folder:

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate the virtual environment.

**Windows:**

```bash
venv\Scripts\activate
```

**Linux / macOS:**

```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the FastAPI server:

```bash
uvicorn app.main:app --reload
```

If your entry point is `main.py` directly inside the backend folder, use:

```bash
uvicorn main:app --reload
```

Open the API documentation:

```text
http://127.0.0.1:8000/docs
```

### 3. Frontend Setup

Open another terminal:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

Open the local URL shown in your terminal, usually:

```text
http://localhost:5173
```

---

## 🌐 API and Data Sources

### Open Food Facts API

SmartScan AI uses the Open Food Facts database to retrieve food product information using barcode numbers.

Example API endpoint:

```text
https://world.openfoodfacts.org/api/v2/product/{barcode}.json
```

Example:

```text
https://world.openfoodfacts.org/api/v2/product/737628064502.json
```

The API can provide available information such as:

- Product name.
- Brand.
- Ingredients.
- Nutritional values.
- Allergen declarations.
- Product images.

Product information availability depends on the database record.

Official Website:

https://world.openfoodfacts.org/

---

## 🔮 Future Enhancements

The following features can be considered for future versions:

- AI-powered natural-language food explanations.
- Alternative product recommendations.
- Product comparison based on health profiles.
- Advanced expiry-date reminders.
- Scan history and personalized dashboards.
- Multilingual support for English and Kannada.
- Improved ingredient recognition using AI.
- More comprehensive validated health-condition rules.
- Integration with additional food product databases.

---

## ⚠️ Limitations and Safety

SmartScan AI is designed as an informational and educational food analysis tool.

- The system does not diagnose diseases or provide medical treatment.
- Nutritional analysis depends on the accuracy and completeness of product data.
- Allergy detection cannot guarantee the absence of allergens or cross-contamination.
- Users should verify product labels and manufacturer information.
- Health-condition-based recommendations should follow appropriate clinical guidance.
- The estimated health score is not a medical assessment.
- Missing product data must be clearly identified rather than interpreted as safe.
- Health information should be stored securely and accessed only with appropriate user consent.

---

## 🤝 Contributing

Contributions, suggestions, and improvements are welcome.

To contribute:

1. Fork the repository.
2. Create a new feature branch.
3. Make your changes.
4. Commit your changes.
5. Submit a pull request.

---

## 📄 License

This project can be distributed under the MIT License.

Add a `LICENSE` file to the repository if you choose to release it under that license.

---

## 👩‍💻 Project Information

**Project Name:** SmartScan AI

**Project Type:** Engineering Mini Project

**Domain:** Artificial Intelligence, Healthcare Technology and Food Intelligence

**Primary Innovation:** Personalized Health-Condition-Based Food Product Analysis.

**Developed by:** Chandana

**Institution:** Jain Institute of Technology, Davanagere

---

<p align="center">
  <b>SMARTSCAN AI</b><br>
  Scan Smart. Understand Better. Choose Healthier. 🥗
</p>
