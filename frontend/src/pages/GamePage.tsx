import { useState, useEffect } from 'react'
import axios from 'axios'
import { Socket } from 'socket.io-client'
import { GameState, PlayerInfo } from '../App'
import '../styles/GamePage.css'

const BACKEND_URL = import.meta.env.VITE_BACKEND_URL || 'http://localhost:3001'

interface GamePageProps {
  socket: Socket | null
  userId: string
  gameState: GameState | null
  onLeaveLobby: () => void
}

export default function GamePage({
  socket,
  userId,
  gameState,
  onLeaveLobby,
}: GamePageProps) {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [selectedTrade, setSelectedTrade] = useState<{
    give_type: string
    give_count: number
    get_type: string
  } | null>(null)

  if (!gameState) {
    return (
      <div className="game-page">
        <div className="loading">Loading game...</div>
      </div>
    )
  }

  const isCurrentPlayer = gameState.players[gameState.current_player]?.id === userId
  const currentPlayer = gameState.players[gameState.current_player]

  const handleRollDice = async () => {
    try {
      setLoading(true)
      setError('')
      await axios.post(`${BACKEND_URL}/api/games/${gameState.id}/turn`, {
        userId,
      })
    } catch (err: any) {
      setError(err.response?.data?.error || 'Failed to execute turn')
    } finally {
      setLoading(false)
    }
  }

  const handleExecuteTrade = async () => {
    if (!selectedTrade) return

    try {
      setLoading(true)
      setError('')
      await axios.post(`${BACKEND_URL}/api/games/${gameState.id}/trade`, {
        userId,
        ...selectedTrade,
      })
      setSelectedTrade(null)
    } catch (err: any) {
      setError(err.response?.data?.error || 'Failed to execute trade')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="game-page">
      <div className="game-header">
        <h1>Autocracy - Game {gameState.id.slice(0, 8)}</h1>
        <div className="game-info">
          <span>Turn: {gameState.current_turn}</span>
          <span>Status: {gameState.status}</span>
          <button onClick={onLeaveLobby} className="btn-leave">
            Leave Game
          </button>
        </div>
      </div>

      {gameState.status === 'finished' && gameState.winner && (
        <div className="game-over">
          <h2>🎉 Game Over!</h2>
          <p>{gameState.winner.name} wins!</p>
          <button onClick={onLeaveLobby} className="btn-primary">
            Back to Lobby
          </button>
        </div>
      )}

      <div className="game-container">
        {/* Players Section */}
        <div className="players-section">
          <h2>Players</h2>
          <div className="players-list">
            {gameState.players.map((player: PlayerInfo, idx: number) => (
              <div
                key={player.id}
                className={`player-card ${
                  idx === gameState.current_player ? 'current-player' : ''
                }`}
              >
                <div className="player-name">{player.name}</div>
                {player.mentor && (
                  <div className="player-mentor">
                    {player.mentor_revealed ? (
                      <span>🎭 {player.mentor}</span>
                    ) : (
                      <span>🎭 (Hidden)</span>
                    )}
                  </div>
                )}
                <div className="player-influence">
                  {Object.entries(player.influence).map(([type, count]: [string, number]) => (
                    <div key={type} className="influence-item">
                      <span className="influence-type">{type}</span>
                      <span className="influence-count">{count}</span>
                    </div>
                  ))}
                </div>
                <div className="player-stats">
                  <span>Coup Bas: {player.coup_bas_count}</span>
                  <span>Turns: {player.turns_taken}</span>
                </div>
                {idx === gameState.current_player && (
                  <div className="current-indicator">← Current Turn</div>
                )}
              </div>
            ))}
          </div>
        </div>

        {/* Game Actions Section */}
        {gameState.status === 'in_progress' && (
          <div className="game-actions-section">
            <h2>Game Actions</h2>

            {isCurrentPlayer ? (
              <div className="current-player-actions">
                <button
                  onClick={handleRollDice}
                  disabled={loading}
                  className="btn-primary btn-large"
                >
                  🎲 Roll Dice
                </button>

                <div className="trade-section">
                  <h3>Trade</h3>
                  <div className="trade-form">
                    <select
                      value={selectedTrade?.give_type || ''}
                      onChange={(e) =>
                        setSelectedTrade({
                          ...selectedTrade!,
                          give_type: e.target.value,
                        })
                      }
                      disabled={loading}
                    >
                      <option value="">Give...</option>
                      <option value="Industrie">Industrie</option>
                      <option value="Média">Média</option>
                      <option value="Justice">Justice</option>
                      <option value="Armée">Armée</option>
                      <option value="Politique">Politique</option>
                    </select>

                    <input
                      type="number"
                      min="1"
                      max="99"
                      value={selectedTrade?.give_count || ''}
                      onChange={(e) =>
                        setSelectedTrade({
                          ...selectedTrade!,
                          give_count: parseInt(e.target.value),
                        })
                      }
                      disabled={loading}
                      placeholder="Count"
                    />

                    <select
                      value={selectedTrade?.get_type || ''}
                      onChange={(e) =>
                        setSelectedTrade({
                          ...selectedTrade!,
                          get_type: e.target.value,
                        })
                      }
                      disabled={loading}
                    >
                      <option value="">Get...</option>
                      <option value="Industrie">Industrie</option>
                      <option value="Média">Média</option>
                      <option value="Justice">Justice</option>
                      <option value="Armée">Armée</option>
                      <option value="Politique">Politique</option>
                    </select>

                    <button
                      onClick={handleExecuteTrade}
                      disabled={loading || !selectedTrade?.give_type || !selectedTrade?.get_type}
                      className="btn-secondary"
                    >
                      Trade
                    </button>
                  </div>
                </div>
              </div>
            ) : (
              <div className="waiting-turn">
                <p>⏳ Waiting for {currentPlayer?.name} to play...</p>
              </div>
            )}

            {error && <div className="error-message">{error}</div>}
          </div>
        )}
      </div>
    </div>
  )
}
