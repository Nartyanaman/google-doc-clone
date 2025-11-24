# google-doc-clone

A lightweight Google Docs–style web application built with **Flask**, **Socket.IO**, and **Rich Text Editing**.  
It supports real-time document editing, autosave, sharing, and PDF export using `wkhtmltopdf`.

---

## 🚀 Features

- 📝 **Rich Text Document Editor**
- 🔄 **Real-time Collaboration** (Socket.IO)
- 💾 **Autosave** every few seconds
- 📄 **Export Documents to PDF**
- 🔐 **User Accounts & Authentication**
- 📂 **Document Dashboard** (list, create, edit, delete)
- ☁️ **Store documents in SQLite**

---

## 🛠️ Tech Stack

| Component | Technology |
|----------|-------------|
| Backend | Flask (Python) |
| Real-time | Flask-SocketIO |
| Database | SQLite |
| Frontend | HTML, CSS, JavaScript |
| PDF Export | wkhtmltopdf |
| Editor | RichText / Custom JS Editor |

---

## 📁 Project Structure

project/
│── app.py
│── init_db.py
│── config.py
│── requirements.txt
│── instance/
│── static/
│ ├── css/
│ ├── js/
│ └── images/
│── templates/
│ ├── index.html
│ ├── editor.html
│ ├── editorprint.html
│ └── login.html
└── venv/

yaml
Copy code

---

## ⚙️ Setup Instructions

### 1️⃣ **Create virtual environment**

```bash
python -m venv venv
Activate it:

Windows (PowerShell):

bash
Copy code
venv\Scripts\activate
2️⃣ Install dependencies
bash
Copy code
pip install -r requirements.txt
3️⃣ Set wkhtmltopdf path
In config.py, add your Windows path:

python
Copy code
WKHTMLTOPDF_PATH = r"C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe"
4️⃣ Initialize the database
bash
Copy code
python init_db.py
5️⃣ Run the app
bash
Copy code
python app.py
Open:

cpp
Copy code
http://127.0.0.1:5000/
🧪 PDF Export
PDF generation uses:

bash
Copy code
wkhtmltopdf
Make sure it’s installed:

Windows: https://wkhtmltopdf.org/downloads.html

🤝 Contributing
Feel free to fork, open issues, submit PRs — this project is meant to be extended and improved.

📜 License
This project is licensed under the MIT License.
