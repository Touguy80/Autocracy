# Autocracy Frontend Integration Guide

## Overview

The backend is ready and waiting for your React frontend. This guide shows you how to connect to it.

## Backend API Endpoints Reference

### Base URL
```
http://localhost:3001/api
```

### Game Management

**Create Game**
```
POST /games
Body: { "num_players": 4 }
Response: { "gameId": "...", "status": {...} }
```

**Join Game**
```
POST /games/:gameId/join
Body: { "playerName": "Alice", "userId": "player-1" }
Response: { "playerId": "player-1", "status": {...} }
```

**Get Game Status**
```
GET /games/:gameId
Response: Full game state with all players
```

**Start Game**
```
POST /games/:gameId/start
Response: { "success": true, "status": {...} }
```

### Turn Actions

**Execute Turn**
```
POST /games/:gameId/turn
Body: { "userId": "player-1" }
Response: Updated game status
```

**Execute Trade**
```
POST /games/:gameId/trade
Body: {
  "userId": "player-1",
  "give_type": "Industrie",
  "give_count": 5,
  "get_type": "Média"
}
Response: Updated game status with trade executed
```

## WebSocket Connection

### Setup
```javascript
import { io } from 'socket.io-client';

const socket = io('http://localhost:3001');

// Join a game
socket.emit('game:join', { gameId: '...', userId: 'player-1' });

// Send chat message
socket.emit('game:chat', {
  gameId: '...',
  userId: 'player-1',
  message: 'I want to trade!'
});
```

### Listen to Events
```javascript
// Game started
socket.on('game:started', (status) => {
  console.log('Game started!', status);
});

// Turn changed
socket.on('game:turnChanged', (status) => {
  console.log('Next player turn:', status.current_player);
});

// Trade executed
socket.on('game:tradeExecuted', (data) => {
  console.log(`${data.player} traded ${data.trade.gave} for ${data.trade.received}`);
});

// Game finished
socket.on('game:finished', (status) => {
  console.log('Game over! Winner:', status.winner.name);
});

// Chat message
socket.on('game:chatMessage', (data) => {
  console.log(`${data.userId}: ${data.message}`);
});
```

## Game State Structure

```typescript
{
  id: string;
  status: "waiting" | "in_progress" | "finished";
  num_players: number;
  current_turn: number;
  current_player: number; // Index of current player
  players: [
    {
      id: string;           // playerId
      name: string;
      mentor: string;       // Mentor name
      mentor_revealed: boolean;
      influence: {
        "Industrie": 15,
        "Média": 5,
        "Justice": 0,
        "Armée": 0,
        "Politique": 0
      };
      coup_bas_count: 3;
      turns_taken: 2;
    }
  ];
  winner: { id: string; name: string } | null;
}
```

## UI Components to Build

### Pages

1. **Lobby Page**
   - Create new game (select player count)
   - Join existing game (enter game ID)
   - Wait for players to join
   - Start game when ready

2. **Game Board Page**
   - Game state display
   - Current player indicator
   - Player cards/influence display
   - Trading interface
   - Coup Bas cards display
   - Turn execution button
   - Chat panel

3. **Game Over Page**
   - Winner announcement
   - Game stats
   - Play again option

### UI Elements

**Player Card Component**
```
- Player name
- Mentor (if revealed)
- Influence cards (5 types)
- Coup Bas cards (count)
- Turns taken
- Is current player? (highlight)
```

**Trading Interface**
```
- From influence type (dropdown)
- From count (input)
- To influence type (dropdown)
- Exchange rate display
- Execute trade button
```

**Game Board**
```
- Current turn number
- All players' cards
- Whose turn indicator
- Roll dice button
- Trade button
- Chat messages
- Game log/events
```

## Flow Example

1. User creates game (4 players)
   ```javascript
   POST /api/games { num_players: 4 }
   // Returns gameId
   ```

2. Users join game
   ```javascript
   POST /api/games/abc123/join { playerName: "Alice", userId: "p1" }
   POST /api/games/abc123/join { playerName: "Bob", userId: "p2" }
   // ... etc
   ```

3. Game starts
   ```javascript
   POST /api/games/abc123/start
   // All connected sockets receive game:started event
   ```

4. Players take turns
   ```javascript
   // Player 1's turn
   POST /api/games/abc123/turn { userId: "p1" }
   // socket receives game:turnChanged with player 2 as current
   
   // Player 2 executes trade
   POST /api/games/abc123/trade { userId: "p2", give_type: "Industrie", ... }
   // socket receives game:tradeExecuted event
   
   // Player 2 rolls dice
   POST /api/games/abc123/turn { userId: "p2" }
   // socket receives game:turnChanged with player 3 as current
   ```

## Ready to Build?

✅ Backend is running and waiting for connections
✅ All game logic implemented and tested
✅ API endpoints ready
✅ WebSocket events ready

**Next Steps:**
1. Create React app
2. Set up Socket.io client
3. Build game lobby
4. Build game board UI
5. Connect to backend API/WebSocket

The backend will auto-sync game state to all connected players via WebSocket, so you just need to display it! 🎮
