# Karaoke Scorer - Frontend

Beautiful React frontend with shadcn UI and Tailwind CSS for the Karaoke Scoring API with Gemini AI integration.

## Features

- ✨ Modern, responsive UI built with React + TypeScript
- 🎨 Styled with Tailwind CSS and shadcn UI components
- 🤖 Displays AI-powered analysis from Google Gemini
- 📊 Interactive visualization display
- ⚡ Fast performance with Vite
- 📱 Mobile-friendly design

## Quick Start

### 1. Make sure the backend is running

First, start the backend server (see parent README):

```bash
# In the parent directory
export GEMINI_API_KEY="your-api-key-here"  # Or set in .env
python backend_gemini.py
```

The backend should be running on `http://localhost:5000`

### 2. Install Frontend Dependencies

```bash
cd karaoke-frontend
npm install
```

### 3. Run the Development Server

```bash
npm run dev
```

The frontend will open at `http://localhost:5173`

## Usage

1. Open the app in your browser (`http://localhost:5173`)
2. Click the file upload buttons to select:
   - **Original Song**: The reference audio (original artist)
   - **Your Karaoke**: Your recorded performance
3. Click "Full Analysis with AI" for complete analysis with Gemini AI and visualization
   - Or "Quick Analysis" for faster results without visualization
4. View your results with:
   - Overall score and performance level
   - AI-generated insights (if Gemini is enabled)
   - Detailed feedback and suggestions
   - Strengths and weaknesses
   - Performance metrics
   - Visual pitch comparison charts

## Project Structure

```
karaoke-frontend/
├── src/
│   ├── components/
│   │   └── ui/              # shadcn UI components
│   │       ├── button.tsx
│   │       ├── card.tsx
│   │       └── badge.tsx
│   ├── lib/
│   │   └── utils.ts         # Utility functions
│   ├── App.tsx              # Main application component
│   ├── index.css            # Global styles with Tailwind
│   └── main.tsx             # Application entry point
├── public/                  # Static assets
├── index.html
├── package.json
├── tailwind.config.js       # Tailwind configuration
├── tsconfig.json            # TypeScript configuration
└── vite.config.ts           # Vite configuration
```

## Tech Stack

- **Framework**: React 18 with TypeScript
- **Build Tool**: Vite
- **Styling**: Tailwind CSS
- **UI Components**: shadcn UI
- **Icons**: Lucide React
- **State Management**: React Hooks (useState)
- **API Client**: Fetch API

## API Integration

The frontend communicates with the backend via REST API:

```typescript
const API_URL = 'http://localhost:5000'

// Full analysis endpoint
POST /analyze
- FormData with 'original_audio' and 'user_audio' files
- Returns: scores, interpretation, visualization (base64)

// Quick analysis endpoint
POST /analyze/quick
- FormData with 'original_audio' and 'user_audio' files
- Returns: scores, interpretation (no visualization)
```

## Customization

### Change API URL

Edit `src/App.tsx`:

```typescript
const API_URL = 'https://your-api-domain.com'
```

### Modify Theme Colors

Edit `tailwind.config.js` or `src/index.css` to customize the color scheme.

### Add New Components

shadcn UI makes it easy to add new components:

```bash
# Example: Add a Dialog component
npx shadcn-ui@latest add dialog
```

## Building for Production

```bash
npm run build
```

This creates an optimized production build in the `dist/` folder.

### Preview Production Build

```bash
npm run preview
```

## Deployment

### Deploy to Vercel

1. Push your code to GitHub
2. Import project in Vercel
3. Set environment variables if needed
4. Deploy!

### Deploy to Netlify

1. Build the project: `npm run build`
2. Upload `dist/` folder to Netlify
3. Configure redirects for SPA routing

### Deploy with Docker

Create a `Dockerfile` in the frontend directory:

```dockerfile
FROM node:18-alpine as build
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

Build and run:

```bash
docker build -t karaoke-frontend .
docker run -p 80:80 karaoke-frontend
```

## Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run preview` - Preview production build
- `npm run lint` - Run ESLint

## Environment Variables

Create a `.env` file for environment-specific configuration:

```env
VITE_API_URL=http://localhost:5000
```

Then use in code:

```typescript
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:5000'
```

## Troubleshooting

### CORS Errors

Make sure the backend has CORS enabled and is running on `http://localhost:5000`.

### File Upload Issues

- Check file size (max 200MB total for both files)
- Supported formats: WAV, MP3, OGG, FLAC, M4A
- Make sure backend is running

### Build Errors

```bash
# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install
```

### Path Alias Not Working

Make sure both `tsconfig.app.json` and `vite.config.ts` have the `@/` alias configured.

## Performance Optimization

### Lazy Loading

Split code for better performance:

```typescript
import { lazy, Suspense } from 'react'

const ResultsPage = lazy(() => import('./components/ResultsPage'))

// Use with Suspense
<Suspense fallback={<Loading />}>
  <ResultsPage />
</Suspense>
```

### Image Optimization

For large visualization images, consider:
- Progressive loading
- Thumbnail previews
- WebP format conversion

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

MIT License

## Support

For issues or questions:
- Check the main project README
- Open an issue on GitHub
- Contact the development team
