import { useState, useEffect, useRef } from 'react'
import { useWebSocket } from './hooks/useWebSocket'
import './App.css'

function App() {
  const [isPlaying, setIsPlaying] = useState(false)
  const [lastText, setLastText] = useState<string | null>(null)
  const [audioUnlocked, setAudioUnlocked] = useState(false)
  const audioRef = useRef<HTMLAudioElement | null>(null)

  const { isConnected, lastMessage } = useWebSocket()

  useEffect(() => {
    if (lastMessage?.type === 'audio_response' && lastMessage.audio) {
      playAudio(lastMessage.audio, lastMessage.text)
    }
  }, [lastMessage])

  const unlockAudio = () => {
    const audio = new Audio()
    audio.src = 'data:audio/wav;base64,UklGRigAAABXQVZFZm10IBIAAAABAAEAQB8AAEAfAAABAAgAAABmYWN0BAAAAAAAAABkYXRhAAAAAA=='
    audio.play().catch(() => {})
    audioRef.current = audio
    setAudioUnlocked(true)
  }

  const playAudio = async (audioBase64: string, text?: string) => {
    try {
      setIsPlaying(true)
      if (text) setLastText(text)

      const audioData = atob(audioBase64)
      const buffer = new ArrayBuffer(audioData.length)
      const view = new Uint8Array(buffer)
      for (let i = 0; i < audioData.length; i++) {
        view[i] = audioData.charCodeAt(i)
      }

      const blob = new Blob([buffer], { type: 'audio/mpeg' })
      const url = URL.createObjectURL(blob)

      if (!audioRef.current) {
        audioRef.current = new Audio()
      }

      const audio = audioRef.current
      audio.volume = 1.0
      audio.src = url
      audio.onended = () => {
        setIsPlaying(false)
        URL.revokeObjectURL(url)
      }
      audio.onerror = () => {
        setIsPlaying(false)
        URL.revokeObjectURL(url)
      }

      audio.load()
      await audio.play()
    } catch (e: any) {
      console.error('Audio playback error:', e)
      setIsPlaying(false)
    }
  }

  return (
    <div className="app">
      <header className="app-header">
        <h1>Notificator</h1>
        <div className="status-indicator">
          <span className={`status-dot ${isConnected ? 'connected' : 'disconnected'}`}></span>
          <span>{isConnected ? '接続中' : '切断'}</span>
        </div>
      </header>

      <main className="app-main">
        {!audioUnlocked && (
          <div className="unlock-overlay">
            <button className="unlock-btn" onClick={unlockAudio}>
              タップして音声を有効化
            </button>
          </div>
        )}
        <div className="player-status">
          {isPlaying ? (
            <div className="playing">
              <span className="playing-icon">🔊</span>
              <span>再生中...</span>
              {lastText && <p className="playing-text">{lastText}</p>}
            </div>
          ) : (
            <div className="waiting">
              <span className="waiting-icon">🎤</span>
              <span>{isConnected ? 'POST /speak を待機中' : 'サーバーに接続していません'}</span>
              {lastText && <p className="last-text">最後: {lastText}</p>}
            </div>
          )}
        </div>
      </main>

      <footer className="app-footer">
        <p>Notificator — VOICEVOX powered</p>
      </footer>
    </div>
  )
}

export default App
