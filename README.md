
# Local development

With Node dependencies installed, start the frontend and Flask API together:

```powershell
npm run dev
```

This starts Next.js and the Flask backend. Keep the local MySQL server running and configure its connection in `backend/.env`; the backend checks the connection before Next.js starts. Press Ctrl+C to stop both development servers.

## Vercel deployment

The vehicle search and details APIs require the Flask backend and MySQL database; Vercel does not run the local Flask server. Deploy the Flask API to a server that can reach the database, then set the Vercel project environment variable `BACKEND_API_URL` to the backend's origin (for example, `https://your-backend.example.com`, without `/api/vehicle`). Redeploy after setting the variable. The frontend calls same-origin `/api/vehicle/*` routes, which proxy requests to that backend.
