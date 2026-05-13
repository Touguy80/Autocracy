import { useState, useEffect } from 'react'
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import { io, Socket } from 'socket.io-client'
import LobbyPage from './pages/LobbyPage'
import GamePage from './pages/GamePage'
import './App.css'

const BACKEND_URL = import.meta.env.VITE_BACKEND_URL || 'http://localhost:3001'

export interface GameState {
  id: string
  status: 'waiting' | 'in_progress' | 'finished'
  num_players: number
  current_turn: number
  current_player: number
  players: PlayerInfo[]
  winner: { id: string; name: string } | null
}

export interface PlayerInfo {
  id: string
  name: string
  mentor: string | null
  mentor_revealed: boolean
  influence: Record<string, number>
  coup_bas_count: number
  turns_taken: number
}

function App() {
  const [socket, setSocket] = useState<Socket | null>(null)
  const [userId] = useState<string>(() => `player-${Math.random().toString(36).substr(2, 9)}`)
  const [currentGame, setCurrentGame] = useState<string | null>(null)
  const [gameState, setGameState] = useState<GameState | null>(null)

  // Initialize Socket.io connection
  useEffect(() => {
    const newSocket = io(BACKEND_URL, {
      reconnection: true,
      reconnectionDelay: 1000,
      reconnectionDelayMax: 5000,
      reconnectionAttempts: 5,
    })

    newSocket.on('connect', () => {
      console.log('Connected to server')
    })

    newSocket.on('game:status', (status: GameState) => {
      setGameState(status)
    })

    newSocket.on('game:started', (status: GameState) => {
      setGameState(status)
    })

    newSocket.on('game:turnChanged', (status: GameState) => {
      setGameState(status)
    })

    newSocket.on('game:tradeExecuted', (data: any) => {
      setGameState(data.status)
    })

    newSocket.on('game:finished', (status: GameState) => {
      setGameState(status)
    })

    newSocket.on('disconnect', () => {
      console.log('Disconnected from server')
    })

    setSocket(newSocket)

    return () => {
      newSocket.close()
    }
  }, [])

  const handleGameCreated = (gameId: string) => {
    setCurrentGame(gameId)
    if (socket) {
      socket.emit('game:join', { gameId, userId })
    }
  }

  const handleGameStarted = () => {
    // Game will broadcast start event via socket
  }

  const handleLeaveLobby = () => {
    setCurrentGame(null)
    setGameState(null)
    if (socket && currentGame) {
      socket.emit('game:leave', { gameId: currentGame })
    }
  }

  return (
    <Router>
      <div className="app">
        <Routes>
          <Route
            path="/"
            element={
              !currentGame ? (
                <LobbyPage
                  socket={socket}
                  userId={userId}
                  onGameCreated={handleGameCreated}
                />
              ) : (
                <GamePage
                  socket={socket}
                  userId={userId}
                  gameState={gameState}
                  onLeaveLobby={handleLeaveLobby}
                />
              )
            }
          />
        </Routes>
      </div>
    </Router>
  )
}

export default App
