import { useState, useEffect, useCallback, useRef } from 'react'

interface WebSocketMessage {
  type: string
  [key: string]: any
}

export const useWebSocket = () => {
  const [isConnected, setIsConnected] = useState(false)
  const [lastMessage, setLastMessage] = useState<WebSocketMessage | null>(null)
  const wsRef = useRef<WebSocket | null>(null)
  const reconnectRef = useRef<number | null>(null)

  const getWsUrl = () => {
    if (import.meta.env.VITE_BACKEND_WS_URL) {
      return import.meta.env.VITE_BACKEND_WS_URL
    }
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    return `${protocol}//${window.location.host}/ws`
  }

  const connect = useCallback(() => {
    const ws = new WebSocket(getWsUrl())

    ws.onopen = () => setIsConnected(true)

    ws.onmessage = (event) => {
      try {
        setLastMessage(JSON.parse(event.data))
      } catch (e) {
        console.error('Failed to parse message:', e)
      }
    }

    ws.onerror = (e) => console.error('WebSocket error:', e)

    ws.onclose = () => {
      setIsConnected(false)
      reconnectRef.current = window.setTimeout(connect, 5000)
    }

    wsRef.current = ws
  }, [])

  useEffect(() => {
    connect()
    return () => {
      if (reconnectRef.current) clearTimeout(reconnectRef.current)
      wsRef.current?.close()
    }
  }, [connect])

  return { isConnected, lastMessage }
}
