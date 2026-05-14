/**
 * Autocracy Game Server
 * Express + Socket.io setup
 * Deployment fix: fresh build trigger
 */

import express from "express";
import cors from "cors";
import { createServer } from "http";
import { Server as SocketIOServer } from "socket.io";
import { AutocracyGame } from "./engine/Game.js";

const app = express();
const httpServer = createServer(app);
const io = new SocketIOServer(httpServer, {
  cors: {
    origin: process.env.FRONTEND_URL || "http://localhost:3000",
    credentials: true,
  },
});

// Middleware
app.use(cors());
app.use(express.json());

// Game storage (for testing - would use database in production)
const games = new Map<string, AutocracyGame>();
const userSessions = new Map<string, { gameId: string; userId: string }>();

// ============================================================================
// REST API ROUTES
// ============================================================================

/**
 * Health check
 */
app.get("/api/health", (req, res) => {
  res.json({ status: "ok", timestamp: new Date().toISOString() });
});

/**
 * Create a new game
 */
app.post("/api/games", (req, res) => {
  try {
    const { num_players } = req.body;

    if (!num_players || num_players < 2 || num_players > 6) {
      return res.status(400).json({
        error: "num_players must be between 2 and 6",
      });
    }

    const game = new AutocracyGame(num_players);
    games.set(game.getState().id, game);

    res.json({
      success: true,
      gameId: game.getState().id,
      status: game.getStatus(),
    });
  } catch (error) {
    console.error("Error creating game:", error);
    res.status(500).json({ error: "Failed to create game" });
  }
});

/**
 * Join a game
 */
app.post("/api/games/:gameId/join", (req, res) => {
  try {
    const { gameId } = req.params;
    const { playerName, userId } = req.body;

    if (!playerName || !userId) {
      return res
        .status(400)
        .json({ error: "playerName and userId are required" });
    }

    const game = games.get(gameId);
    if (!game) {
      return res.status(404).json({ error: "Game not found" });
    }

    const state = game.getState();
    if (state.status !== "waiting") {
      return res.status(400).json({ error: "Game is not accepting players" });
    }

    if (!game.addPlayer(playerName, userId)) {
      return res.status(400).json({ error: "Game is full" });
    }

    userSessions.set(userId, { gameId, userId });

    res.json({
      success: true,
      playerId: userId,
      status: game.getStatus(),
    });
  } catch (error) {
    console.error("Error joining game:", error);
    res.status(500).json({ error: "Failed to join game" });
  }
});

/**
 * Get game status
 */
app.get("/api/games/:gameId", (req, res) => {
  try {
    const { gameId } = req.params;

    const game = games.get(gameId);
    if (!game) {
      return res.status(404).json({ error: "Game not found" });
    }

    res.json(game.getStatus());
  } catch (error) {
    console.error("Error getting game:", error);
    res.status(500).json({ error: "Failed to get game" });
  }
});

/**
 * Start a game
 */
app.post("/api/games/:gameId/start", (req, res) => {
  try {
    const { gameId } = req.params;

    const game = games.get(gameId);
    if (!game) {
      return res.status(404).json({ error: "Game not found" });
    }

    if (!game.startGame()) {
      return res
        .status(400)
        .json({ error: "Cannot start game - not all players joined" });
    }

    // Broadcast game start to all connected players
    io.to(gameId).emit("game:started", game.getStatus());

    res.json({
      success: true,
      status: game.getStatus(),
    });
  } catch (error) {
    console.error("Error starting game:", error);
    res.status(500).json({ error: "Failed to start game" });
  }
});

/**
 * Execute a turn
 */
app.post("/api/games/:gameId/turn", (req, res) => {
  try {
    const { gameId } = req.params;
    const { userId } = req.body;

    const game = games.get(gameId);
    if (!game) {
      return res.status(404).json({ error: "Game not found" });
    }

    const player = game.getPlayer(userId);
    if (!player) {
      return res.status(404).json({ error: "Player not found" });
    }

    const currentPlayer = game.getCurrentPlayer();
    if (!currentPlayer || currentPlayer.playerId !== userId) {
      return res.status(400).json({ error: "Not your turn" });
    }

    game.executeTurn(player).then(() => {
      if (game.isGameOver()) {
        io.to(gameId).emit("game:finished", game.getStatus());
      } else {
        game.nextTurn();
        io.to(gameId).emit("game:turnChanged", game.getStatus());
      }
    });

    res.json({
      success: true,
      status: game.getStatus(),
    });
  } catch (error) {
    console.error("Error executing turn:", error);
    res.status(500).json({ error: "Failed to execute turn" });
  }
});

/**
 * Execute a trade
 */
app.post("/api/games/:gameId/trade", (req, res) => {
  try {
    const { gameId } = req.params;
    const { userId, give_type, give_count, get_type } = req.body;

    const game = games.get(gameId);
    if (!game) {
      return res.status(404).json({ error: "Game not found" });
    }

    const player = game.getPlayer(userId);
    if (!player) {
      return res.status(404).json({ error: "Player not found" });
    }

    if (!game.executeTrade(player, give_type, give_count, get_type)) {
      return res.status(400).json({ error: "Invalid trade" });
    }

    // Broadcast trade to all players
    io.to(gameId).emit("game:tradeExecuted", {
      player: player.name,
      trade: {
        gave: give_type,
        give_count,
        received: get_type,
        receive_count: Math.floor(give_count / 5), // simplified
      },
      status: game.getStatus(),
    });

    res.json({
      success: true,
      status: game.getStatus(),
    });
  } catch (error) {
    console.error("Error executing trade:", error);
    res.status(500).json({ error: "Failed to execute trade" });
  }
});

// ============================================================================
// WEBSOCKET EVENTS
// ============================================================================

io.on("connection", (socket) => {
  console.log(`Client connected: ${socket.id}`);

  /**
   * Join a game room
   */
  socket.on("game:join", (data: { gameId: string; userId: string }) => {
    socket.join(data.gameId);
    console.log(`User ${data.userId} joined game ${data.gameId}`);

    const game = games.get(data.gameId);
    if (game) {
      socket.emit("game:status", game.getStatus());
    }
  });

  /**
   * Leave a game room
   */
  socket.on("game:leave", (data: { gameId: string }) => {
    socket.leave(data.gameId);
    console.log(`User left game ${data.gameId}`);
  });

  /**
   * Send chat message
   */
  socket.on(
    "game:chat",
    (data: { gameId: string; userId: string; message: string }) => {
      io.to(data.gameId).emit("game:chatMessage", {
        userId: data.userId,
        message: data.message,
        timestamp: new Date().toISOString(),
      });
    }
  );

  socket.on("disconnect", () => {
    console.log(`Client disconnected: ${socket.id}`);
  });
});

// ============================================================================
// START SERVER
// ============================================================================

const PORT = process.env.PORT || 3001;

httpServer.listen(PORT, () => {
  console.log(`🎮 Autocracy Game Server running on port ${PORT}`);
  console.log(`   API: http://localhost:${PORT}/api`);
  console.log(`   WebSocket: ws://localhost:${PORT}`);
});

// Graceful shutdown
process.on("SIGINT", () => {
  console.log("\nShutting down gracefully...");
  httpServer.close(() => {
    console.log("Server closed");
    process.exit(0);
  });
});

process.on("SIGTERM", () => {
  console.log("\nReceived SIGTERM, shutting down gracefully...");
  httpServer.close(() => {
    console.log("Server closed");
    process.exit(0);
  });
});

export { app, io, games };
