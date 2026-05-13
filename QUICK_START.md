# Autocracy Online - Quick Start Guide

## Project Overview

This is a multiplayer online version of the Autocracy board game built with:
- **Backend**: Node.js + Express + Socket.io (TypeScript)
- **Frontend**: React 18 + React Router + Vite (TypeScript)
- **Real-time Communication**: WebSocket via Socket.io
- **Game Engine**: Full implementation of Autocracy rules

## Prerequisites

- Node.js 16+ (download from nodejs.org)
- npm or yarn package manager
- Git (to push to GitHub)

## Local Development Setup

### 1. Backend Setup

```bash
# Navigate to backend directory
cd backend

# Install dependencies
npm install

# Create .env file
cp .env.example .env

# Start development server (auto-recompile on changes)
npm run dev
```

Backend runs on `http://localhost:3001`

### 2. Frontend Setup (in a new terminal)

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend runs on `http://localhost:3000`

### 3. Test the Game

1. Open `http://localhost:3000` in your browser
2. Create a new game (choose 3-6 players)
3. Share the game ID with other players or open in multiple tabs
4. Players join using the game ID
5. When all players join, the game starts automatically
6. Take turns rolling dice, trading, and attacking

## File Structure

```
Autocracy/
├── backend/
│   ├── src/
│   │   ├── types/
│   │   │   └── game.ts           # TypeScript interfaces for game state
│   │   ├── data/
│   │   │   ├── mentors.ts        # 12 mentors with bonuses
│   │   │   └── constants.ts      # Game constants (decks, exchange rates, etc.)
│   │   ├── engine/
│   │   │   └── Game.ts           # Core game engine (1600+ lines)
│   │   └── server.ts             # Express + Socket.io server
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts
│   └── README.md
│
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   │   ├── LobbyPage.tsx      # Create/join game interface
│   │   │   └── GamePage.tsx       # Main game board
│   │   ├── styles/
│   │   │   ├── LobbyPage.css
│   │   │   ├── GamePage.css
│   │   │   └── App.css
│   │   ├── App.tsx                # Router and Socket.io setup
│   │   ├── main.tsx               # React entry point
│   │   └── index.css              # Global styles + CSS variables
│   ├── assets/                    # (Create this folder for your images)
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts
│   └── ASSET_INTEGRATION_GUIDE.md # How to add your designs
│
├── QUICK_START.md                 # This file
└── README.md                      # Main project documentation
```

## Key Features Implemented

### Backend Game Engine
- ✅ 5 influence card types with deck management
- ✅ 12 unique mentors with revealed and hidden bonuses
- ✅ Dice rolling (2 dice with 12 faces each)
- ✅ Influence gain calculation (player_cards + 1) / 2
- ✅ Trading system with exchange rates
- ✅ 36 coup bas cards (12 types × varying quantities)
- ✅ Win condition check (1 of each card type)
- ✅ Player turn management
- ✅ Real-time state synchronization via Socket.io

### Frontend Game UI
- ✅ Lobby for game creation/joining
- ✅ Real-time player list with mentor display
- ✅ Influence card display for each player
- ✅ Turn indicator showing current player
- ✅ Roll dice button for current player
- ✅ Trade interface with card selection
- ✅ Game status display
- ✅ Winner announcement
- ✅ Responsive design (desktop/tablet/mobile)

## API Endpoints

### Game Management
```
POST   /api/games                    # Create new game
POST   /api/games/:gameId/join       # Join existing game
GET    /api/games/:gameId            # Get game status
POST   /api/games/:gameId/start      # Start game
```

### Game Actions
```
POST   /api/games/:gameId/turn       # Roll dice and execute turn
POST   /api/games/:gameId/trade      # Execute trade
```

### Health Check
```
GET    /api/health                   # Server health status
```

## Socket.io Events

### Server → Client (Received by Frontend)
```
game:status          # Game state update
game:started         # Game has started
game:turnChanged     # Turn changed to new player
game:tradeExecuted   # Trade was executed
game:finished        # Game is finished, winner declared
```

### Client → Server (Sent by Frontend)
```
game:join            # Join a game
game:leave           # Leave a game
game:chat            # Send chat message
```

## Customization

### Colors & Theming
Edit CSS variables in `frontend/src/index.css`:
```css
--color-primary: #667eea;
--color-secondary: #764ba2;
--color-text-dark: #333;
/* ... etc */
```

### Game Constants
Edit `backend/src/data/constants.ts`:
- Change deck sizes
- Modify card values
- Adjust exchange rates
- Update dice faces

### Mentors & Bonuses
Edit `backend/src/data/mentors.ts`:
- Add/modify mentor bonuses
- Change revealed cards
- Adjust hidden card mechanics

## Deployment

### Backend → Railway
1. Push code to GitHub
2. Connect Railway to your GitHub repo
3. Set environment variables (FRONTEND_URL)
4. Railway auto-deploys on push

Cost: ~$5/month for testing

### Frontend → Vercel
1. Import GitHub repo to Vercel
2. Set build command: `npm run build`
3. Vercel auto-deploys on push
4. Update `VITE_BACKEND_URL` to your Railway URL

Cost: Free tier available

## Troubleshooting

### Backend won't start
```bash
# Check Node version
node --version  # Should be 16+

# Clear node_modules and reinstall
rm -rf node_modules package-lock.json
npm install

# Check port 3001 isn't in use
lsof -i :3001
```

### Frontend can't connect to backend
- Check backend is running on port 3001
- Check `.env` file exists in backend folder
- Check VITE_BACKEND_URL in frontend (should be `http://localhost:3001`)
- Check CORS is enabled in backend

### Socket.io connection issues
- Ensure backend is serving Socket.io on `/socket.io`
- Check firewall allows WebSocket connections
- Try hard refresh in browser (Cmd+Shift+R / Ctrl+Shift+R)

## Next Steps

1. **Add Designs**: Provide Figma designs or mockup images
2. **Add Assets**: Provide card images, mentor portraits, logos
3. **Customize Styling**: I'll update CSS and integrate your designs
4. **Test Locally**: Run both servers and play test games
5. **Deploy**: Push to GitHub, then deploy to Railway + Vercel
6. **Share**: Share the live URL with players

## Questions?

Refer to:
- `backend/README.md` - Backend architecture and API details
- `frontend/ASSET_INTEGRATION_GUIDE.md` - How to add your designs and images
- `FRONTEND_GUIDE.md` - Frontend component structure

Ready to test? Start the servers and open `http://localhost:3000`! 🎮
