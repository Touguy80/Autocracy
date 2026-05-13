# Autocracy Game Backend

Online multiplayer backend for the Autocracy board game.

## Architecture

- **Express.js** - REST API server
- **Socket.io** - Real-time WebSocket communication
- **TypeScript** - Type-safe game logic
- **Node.js** - Runtime

## Project Structure

```
src/
├── engine/
│   └── Game.ts              # Main game engine with all rules
├── data/
│   ├── mentors.ts           # All 12 mentors with bonuses
│   └── constants.ts         # Game constants, dice, exchange rates
├── types/
│   └── game.ts              # TypeScript type definitions
└── server.ts                # Express + Socket.io setup
```

## Setup

### Prerequisites

- Node.js 16+
- npm or yarn

### Installation

```bash
cd backend
npm install
```

### Development

```bash
npm run dev
```

Server will run on `http://localhost:3001`

### Build for Production

```bash
npm run build
npm start
```

## API Endpoints

### Games

- `POST /api/games` - Create a new game
  - Body: `{ "num_players": 3-6 }`
  - Returns: `{ gameId, status }`

- `POST /api/games/:gameId/join` - Join a game
  - Body: `{ "playerName": "Alice", "userId": "user-123" }`
  - Returns: `{ playerId, status }`

- `GET /api/games/:gameId` - Get game status
  - Returns: Full game state

- `POST /api/games/:gameId/start` - Start the game
  - Returns: `{ success: true, status }`

### Turn Actions

- `POST /api/games/:gameId/turn` - Execute a turn
  - Body: `{ "userId": "user-123" }`
  - Returns: Updated game status

- `POST /api/games/:gameId/trade` - Execute a trade
  - Body: `{ "userId": "user-123", "give_type": "Industrie", "give_count": 5, "get_type": "Média" }`
  - Returns: Updated game status

## WebSocket Events

### Emit to Server

- `game:join` - Join a game room
  - Data: `{ gameId, userId }`

- `game:leave` - Leave a game room
  - Data: `{ gameId }`

- `game:chat` - Send chat message
  - Data: `{ gameId, userId, message }`

### Listen from Server

- `game:status` - Game state update
- `game:started` - Game has started
- `game:turnChanged` - Next player's turn
- `game:tradeExecuted` - Trade executed by a player
- `game:finished` - Game is over
- `game:chatMessage` - New chat message
  - Data: `{ userId, message, timestamp }`

## Game Rules (Implemented)

✅ **Core Mechanics**
- Dice rolling with correct face distributions
- Influence deck with proper card quantities
- Exchange rates between influence types
- Win condition: Own 1 of each influence type

✅ **Features**
- 12 mentors with unique bonuses
- 36 coup bas cards with effects
- Mentor revelation system
- Trading system with validation

🔄 **In Progress**
- Full coup bas attack mechanics
- Defense mechanics (Fake News, Corruption, Chantage)
- AI decision making for testing
- Game logging and analytics

## Game State Structure

```typescript
{
  id: string;                              // Game ID
  status: "waiting" | "in_progress" | "finished";
  num_players: number;                     // 3-6 players
  players: PlayerState[];                  // Array of players
  current_turn: number;                    // Turn counter
  current_player_idx: number;              // Current player index
  game_over: boolean;
  winner: PlayerState | null;
  influence_reserve: Record<InfluenceType, number>;
  coup_bas_deck: CoupBasType[];
  coup_bas_discard: CoupBasType[];
  created_at: Date;
  started_at: Date | null;
  finished_at: Date | null;
}
```

## Performance Considerations

- Games stored in-memory (add database for production)
- WebSocket for real-time sync
- TypeScript compilation for type safety
- Scalable to ~100 concurrent games on single server
- Ready for horizontal scaling with Redis session store

## Next Steps

1. Frontend (React) will connect via:
   - REST API for game creation/joining
   - WebSocket for real-time updates

2. Database integration (PostgreSQL) for:
   - Persistent game storage
   - Game history and statistics
   - User accounts

3. Advanced features:
   - AI opponents for testing
   - Game replay system
   - Leaderboards and stats
   - Spectator mode

## Environment Variables

Create `.env` file:

```
PORT=3001
FRONTEND_URL=http://localhost:3000
NODE_ENV=development
```

## Development Notes

- Game logic fully type-safe with TypeScript
- All 12 mentors and coup bas cards implemented
- Exchange rates and card quantities match board game rules
- Ready for real-time multiplayer testing
