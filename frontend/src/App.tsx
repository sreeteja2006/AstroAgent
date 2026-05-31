import React, { useState, useEffect, useRef } from 'react';
import './App.css';
import { Send, Sparkles, User, Settings } from 'lucide-react';

interface BirthData {
  name: string;
  date: string;
  time: string;
  place: string;
}

interface Message {
  role: 'user' | 'bot';
  content: string;
  tool?: string;
}

function App() {
  const [messages, setMessages] = useState<Message[]>([
    { role: 'bot', content: 'Namaste. I am Aradhana. Please share your birth details so I can look into the stars for you.' }
  ]);
  const [input, setInput] = useState('');
  const [birthData, setBirthData] = useState<BirthData>({
    name: '',
    date: '',
    time: '',
    place: ''
  });
  const [isStreaming, setIsStreaming] = useState(false);
  const [activeTool, setActiveTool] = useState<string | null>(null);
  const [isFormValid, setIsFormValid] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  
  // Persist thread ID so conversations continue after refresh
  const threadId = useRef(localStorage.getItem('astro_thread_id') || `session_${Math.random().toString(36).substring(7)}`);

  useEffect(() => {
    localStorage.setItem('astro_thread_id', threadId.current);
  }, []);

  // Simple validation check
  useEffect(() => {
    const isValid = !!(birthData.name && birthData.date && birthData.time && birthData.place);
    setIsFormValid(isValid);
  }, [birthData]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, activeTool]);

  const handleSendMessage = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    if (!input.trim() || isStreaming) return;

    const userMsg = input.trim();
    setInput('');
    setMessages(prev => [...prev, { role: 'user', content: userMsg }]);
    setIsStreaming(true);

    try {
      const response = await fetch('http://localhost:8000/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message: userMsg,
          birth_data: birthData.name ? birthData : null,
          thread_id: threadId.current
        })
      });

      if (!response.body) return;

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let botResponse = '';
      
      setMessages(prev => [...prev, { role: 'bot', content: '' }]);

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;

        const chunk = decoder.decode(value);
        const lines = chunk.split('\n\n');

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const data = JSON.parse(line.substring(6));
            
            if (data.type === 'token') {
              botResponse += data.content;
              setMessages(prev => {
                const newMessages = [...prev];
                newMessages[newMessages.length - 1].content = botResponse;
                return newMessages;
              });
            } else if (data.type === 'tool_start') {
              setActiveTool(data.name);
            } else if (data.type === 'tool_end') {
              setActiveTool(null);
            } else if (data.type === 'done') {
              setIsStreaming(false);
            }
          }
        }
      }
    } catch (error) {
      console.error('Error:', error);
      setMessages(prev => [...prev, { role: 'bot', content: 'Forgive me, but I am having trouble connecting to the cosmos right now.' }]);
      setIsStreaming(false);
    }
  };

  const updateBirthData = (field: keyof BirthData, value: string) => {
    setBirthData(prev => ({ ...prev, [field]: value }));
  };

  return (
    <div className="app-container">
      <header>
        <h1>Aradhana</h1>
        <p>Your Daily Spiritual Companion</p>
      </header>

      <div className="birth-form">
        <input 
          placeholder="Full Name" 
          value={birthData.name} 
          onChange={e => updateBirthData('name', e.target.value)} 
        />
        <input 
          type="date" 
          value={birthData.date} 
          onChange={e => updateBirthData('date', e.target.value)} 
        />
        <input 
          type="time" 
          value={birthData.time} 
          onChange={e => updateBirthData('time', e.target.value)} 
        />
        <input 
          placeholder="Place of Birth" 
          value={birthData.place} 
          onChange={e => updateBirthData('place', e.target.value)} 
        />
        <button 
          onClick={() => alert('Birth details synchronized with the stars!')}
          disabled={!isFormValid}
          className={isFormValid ? 'valid' : 'invalid'}
        >
          {isFormValid ? 'Cast My Chart' : 'Complete Details'}
        </button>
      </div>

      <div className="chat-window">
        <div className="messages">
          {messages.map((msg, i) => (
            <div key={i} className={`message ${msg.role}`}>
              {msg.role === 'bot' && <div className="bot-icon"><Sparkles size={16} /></div>}
              {msg.content}
            </div>
          ))}
          {activeTool && (
            <div className="typing">
              <Sparkles size={14} className="spin" /> Aradhana is consulting the stars ({activeTool.replace('_tool', '')})...
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        <form className="input-area" onSubmit={handleSendMessage}>
          <input 
            placeholder="Ask anything..." 
            value={input} 
            onChange={e => setInput(e.target.value)}
            disabled={isStreaming}
          />
          <button type="submit" disabled={isStreaming || !input.trim()}>
            <Send size={20} />
          </button>
        </form>
      </div>
    </div>
  );
}

export default App;
