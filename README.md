# grievance-desk
Full-stack document search app for grievance and case files. Upload PDF, DOCX, XLSX, or text files and search them with plain-language questions. Built with Angular, FastAPI, SQL Server, and TF-IDF ranking.

# Document Q&A Search App

A full-stack app for uploading case documents (PDF, DOCX, XLSX, TXT) and searching them with plain-language questions. The app returns the passages that best match a question, ranked with TF-IDF. It doesn't use an external AI API or require an API key.

Built as a personal project for learning, with the grievance-management use case in mind.

## Features

- Upload PDF, Word (.docx), Excel (.xlsx, all sheets), and text files
- Extract and clean text, including fixes for broken PDF ligatures
- Store documents and extracted text in SQL Server
- Search one document at a time, returning the top matching passages with scores
- Angular frontend for upload, document selection, and search
- Deployable on IIS (API and frontend as separate sites)

## Tech Stack

- **Frontend:** Angular (standalone components, signals, HttpClient)
- **Backend:** Python, FastAPI, Uvicorn
- **Database:** Microsoft SQL Server (accessed with pyodbc)
- **Search:** scikit-learn (TF-IDF and cosine similarity)
- **File reading:** PyMuPDF (PDF), python-docx (DOCX), openpyxl (XLSX)

## Project Structure

```
doc-qa/
├── backend/
│   ├── main.py          # API routes and text extraction
│   ├── db.py            # SQL Server connection (reads settings from environment variables)
│   ├── search.py        # Passage splitting and TF-IDF ranking
│   └── requirements.txt
├── doc-ui/              # Angular frontend
│   └── src/app/
│       ├── services/document.service.ts
│       └── doc-qa/doc-qa.component.ts
└── README.md
```

## Prerequisites

- Python 3.10 or newer
- Node.js 20 or newer, and Angular CLI (`npm install -g @angular/cli`)
- SQL Server (Express is fine) and SQL Server Management Studio
- ODBC Driver 17 or 18 for SQL Server

## Database Setup

Run this in SSMS:

```sql
CREATE DATABASE DocQA;
GO

USE DocQA;
GO

CREATE TABLE Documents (
    Id         INT IDENTITY(1,1) PRIMARY KEY,
    FileName   NVARCHAR(255) NOT NULL,
    Content    NVARCHAR(MAX) NOT NULL,
    UploadedAt DATETIME2     NOT NULL DEFAULT SYSDATETIME()
);
GO
```

## Backend Setup

```powershell
cd backend
python -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt

$env:DB_SERVER = "localhost"        # or your server name, e.g. localhost\SQLEXPRESS
$env:DB_USER = "sa"                 # or your SQL login
$env:DB_PASSWORD = "your-password"

python -m uvicorn main:app --reload
```

The API runs at `http://localhost:8000`. Interactive docs are at `http://localhost:8000/docs`.

## Frontend Setup

```powershell
cd doc-ui
npm install
ng serve
```

Open `http://localhost:4200`.

The API address is set in `doc-ui/src/app/services/document.service.ts`. For local development, use `http://localhost:8000/api`. For a shared server, change it to that server's address and rebuild with `ng build --configuration production`.

## Usage

1. Upload a PDF, DOCX, XLSX, or TXT file.
2. Select the document from the dropdown.
3. Type a question using words from the document.
4. Click **Search** to see the matching passages and their scores.

## Limitations

- Finds and returns matching passages. It does not write answers.
- TF-IDF matches words, not meaning, so different wording may miss the right passage.
- Scanned PDFs without selectable text return no content.
- No login or roles yet.

## Planned Features

- Ticket management (status, department, priority) with documents linked to tickets
- Department-based login and roles
- Multi-level escalation based on how long a ticket stays open
- Audio and video transcription before search
- Sentence embeddings for better matching

## License

Personal learning project. Add a license if you plan to share it publicly.
