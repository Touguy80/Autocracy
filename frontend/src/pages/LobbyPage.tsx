import { useState } from 'react'
import axios from 'axios'
import { Socket } from 'socket.io-client'
import '../styles/LobbyPage.css'

const BACKEND_URL = import.meta.env.VITE_BACKEND_URL || 'http://localhost:3001'

interface LobbyPageProps {
  socket: Socket | null
  userId: string
  onGameCreated: (gameId: string) => void
}

export default function LobbyPage({ socket, userId, onGameCreated }: LobbyPageProps) {
  const [playerName, setPlayerName] = useState('')
  const [numPlayers, setNumPlayers] = useState(4)
  const [joinGameId, setJoinGameId] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleCreateGame = async () => {
    if (!playerName.trim()) {
      setError('Please enter your name')
      return
    }

    try {
      setLoading(true)
      setError('')

      // Create game
      const gameRes = await axios.post(`${BACKEND_URL}/api/games`, {
        num_players: numPlayers,
      })

      const gameId = gameRes.data.gameId

      // Join game
      await axios.post(`${BACKEND_URL}/api/games/${gameId}/join`, {
        playerName,
        userId,
      })

      // Emit socket join
      if (socket) {
        socket.emit('game:join', { gameId, userId })
      }

      onGameCreated(gameId)
    } catch (err: any) {
      setError(err.response?.data?.error || 'Failed to create game')
    } finally {
      setLoading(false)
    }
  }

  const handleJoinGame = async () => {
    if (!playerName.trim()) {
      setError('Please enter your name')
      return
    }

    if (!joinGameId.trim()) {
      setError('Please enter a game ID')
      return
    }

    try {
      setLoading(true)
      setError('')

      // Join existing game
      await axios.post(
        `${BACKEND_URL}/api/games/${joinGameId}/join`,
        {
          playerName,
          userId,
        }
      )

      // Emit socket join
      if (socket) {
        socket.emit('game:join', { gameId: joinGameId, userId })
      }

      onGameCreated(joinGameId)
    } catch (err: any) {
      setError(err.response?.data?.error || 'Failed to join game')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="lobby-page">
      <div className="lobby-container">
        <h1>Autocracy Online</h1>

        <div className="player-name-section">
          <input
            type="text"
            placeholder="Enter your name"
            value={playerName}
            onChange={(e) => setPlayerName(e.target.value)}
            disabled={loading}
            maxLength={20}
          />
        </div>

        {error && <div className="error-message">{error}</div>}

        <div className="lobby-actions">
          <div className="create-game-section">
            <h2>Create Game</h2>
            <label>
              Number of Players:
              <select
                value={numPlayers}
                onChange={(e) => setNumPlayers(parseInt(e.target.value))}
                disabled={loading}
              >
                <option value={2}>2 Players</option>
                <option value={3}>3 Players</option>
                <option value={4}>4 Players</option>
                <option value={5}>5 Players</option>
                <option value={6}>6 Players</option>
              </select>
            </label>
            <button
              onClick={handleCreateGame}
              disabled={loading || !playerName.trim()}
              className="btn-primary"
            >
              {loading ? 'Creating...' : 'Create Game'}
            </button>
          </div>

          <div className="divider">OR</div>

          <div className="join-game-section">
            <h2>Join Existing Game</h2>
            <input
              type="text"
              placeholder="Enter game ID"
              value={joinGameId}
              onChange={(e) => setJoinGameId(e.target.value)}
              disabled={loading}
            />
            <button
              onClick={handleJoinGame}
              disabled={loading || !playerName.trim() || !joinGameId.trim()}
              className="btn-secondary"
            >
              {loading ? 'Joining...' : 'Join Game'}
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}
