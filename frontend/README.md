# Modern SaaS Frontend

A complete, production-ready frontend application built with React, Vite, Tailwind CSS, Shadcn UI, Framer Motion, and React Query. This template is designed to match the UX/UI quality of modern SaaS products like Stripe, Vercel, and Linear.

## Features Included
- **Authentication**: JWT-based login/register flow, protected routes, and Axios interceptors for handling 401s and token injection.
- **Routing**: React Router DOM with lazy-loading structure for Public and Protected layouts.
- **UI Architecture**: Fully responsive Sidebar + Topbar dashboard layout.
- **Design System**: Shadcn UI components, Tailwind CSS theming (Dark/Light mode via ThemeProvider), and Framer Motion micro-interactions.
- **Data Management**: Advanced CRUD table with search, sorting, and Shadcn UI action dropdowns.
- **Data Visualization**: Integrated Recharts for dashboard analytics.

## Folder Structure
```text
src/
├── components/
│   ├── layout/       # Sidebar, Topbar, Layout containers
│   └── ui/           # Reusable Shadcn UI components
├── context/          # React Contexts (AuthContext, ThemeContext)
├── hooks/            # Custom React hooks (useAuth)
├── layouts/          # Top-level Routing Layouts (Dashboard, Public, Protected)
├── lib/              # Utilities (axios instance, tailwind cn merger)
└── pages/
    ├── auth/         # Login, Register
    ├── dashboard/    # Dashboard Analytics, Data Management CRUD
    ├── landing/      # Public Landing Page
    ├── settings/     # Profile, Settings
    └── NotFound.jsx  # 404 Error Page
```

## Setup Instructions

### 1. Install Dependencies
You can install all dependencies cleanly by running:
```bash
npm install
```

*(Note: The environment is already set up if you are using this generated workspace).*

### 2. Connect Backend API
To connect this frontend to your existing `gen-model-alignment-synthetic-worlds` backend API:
1. Create a `.env` file in the root directory.
2. Add your backend URL:
   ```env
   VITE_API_URL=http://localhost:5000/api
   ```
3. The Axios instance is located in `src/lib/axios.js`. It automatically injects the `Authorization: Bearer <token>` header to all outgoing requests and handles `401 Unauthorized` responses globally. Update the mock API calls in `src/context/AuthContext.jsx` to hit your actual endpoints once the backend is running.

### 3. Run Locally
Start the development server with Hot Module Replacement (HMR):
```bash
npm run dev
```
Open `http://localhost:5173` in your browser.

## Build for Production
To create an optimized production build:
```bash
npm run build
```
The output will be generated in the `dist/` directory, ready to be deployed to Vercel, Netlify, or any static hosting provider.
