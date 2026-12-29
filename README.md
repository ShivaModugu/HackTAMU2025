
# Local development

With Node dependencies installed, start the frontend and Flask API together:

```powershell
npm run dev
```
📁 ToyotaCarAssistant
├── 📂 src
│   ├── 📂 components         # React components (UI)
│   ├── 📂 pages              # Next.js pages and routing
│   ├── 📂 styles             # Tailwind CSS and custom styles
│   ├── 📂 utils              # Utility functions (e.g., API handlers)
│   └── 📂 assets             # Images and static files
├── 📂 backend
│   ├── app.py                # Flask backend application
│   ├── models.py             # SQL database models
│   └── routes.py             # Flask API endpoints
├── 📂 database
│   └── schema.sql            # SQL schema for database setup
├── 📜 package.json           # Node.js dependencies
├── 📜 README.md              # Project documentation (this file)
└── 📜 .env                   # API keys and sensitive data
```

---

## 🚀 Technologies Used

### Frontend
- **HTML**, **CSS**, **JavaScript**, **TypeScript**
- **Next.js** for server-side rendering and dynamic routing
- **Tailwind CSS** for styling

### Backend
- **Flask** and **Python** for API development and backend logic

### Database
- **SQL** for structured data storage and management

### AI Integration
- **OpenAI GPT API** for intelligent, context-aware suggestions
- **Custom APIs** for advanced calculations based on user inputs

---

## 🛠️ Installation

1. **Clone the Repository**
   ```bash
   git clone https://github.com/ShivaModugu/HackTAMU2025.git
   cd HackTAMU2025
   ```

2. **Switch to the `shiva_dev` Branch**
   
   **Important:** The code is located under the `shiva_dev` branch. Use the following command to switch to it:
   ```bash
   git checkout shiva_dev
   ```

3. **Frontend Setup**
   - Navigate to the `src` folder:
     ```bash
     cd src
     npm install
     ```
   - Start the Next.js application:
     ```bash
     npm run dev
     ```

4. **Backend Setup**
   - Navigate to the `backend` folder:
     ```bash
     cd backend
     python3 -m venv venv
     source venv/bin/activate  # (use venv\Scripts\activate on Windows)
     pip install -r requirements.txt
     ```
   - Start the Flask server:
     ```bash
     flask run
     ```

5. **Database Setup**
   - Navigate to the `database` folder:
     ```bash
     sqlite3 database.db < schema.sql
     ```

6. **Add API Keys**
   - Create a `.env` file in the project root with the following:
     ```env
     OPENAI_API_KEY=your_openai_api_key
     FLASK_APP_SECRET=your_flask_secret_key
     DATABASE_URL=sqlite:///database/database.db
     ```

This starts Next.js and the Flask backend. Keep the local MySQL server running and configure its connection in `backend/.env`; the backend checks the connection before Next.js starts. Press Ctrl+C to stop both development servers.

## Vercel deployment

The vehicle search and details APIs require the Flask backend and MySQL database; Vercel does not run the local Flask server. Deploy the Flask API to a server that can reach the database, then set the Vercel project environment variable `BACKEND_API_URL` to the backend's origin (for example, `https://your-backend.example.com`, without `/api/vehicle`). Redeploy after setting the variable. The frontend calls same-origin `/api/vehicle/*` routes, which proxy requests to that backend.
