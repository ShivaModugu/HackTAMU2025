
# Local development

With Node dependencies installed, start the frontend and Flask API together:

```powershell
npm run dev
```

This starts Next.js and the Flask backend. Keep the local MySQL server running and configure its connection in `backend/.env`; the backend checks the connection before Next.js starts. Press Ctrl+C to stop both development servers.
