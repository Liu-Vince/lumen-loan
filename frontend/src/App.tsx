import { useState, KeyboardEvent, useRef, useEffect } from 'react';
import { A2uiSurface } from '@a2ui/react/v0_9';
import { useA2UIStream } from './hooks/useA2UIStream';
import { DevPanel } from './components/DevPanel';

const QUICK_PROMPTS = [
  { icon: '💳', text: '有什么贷款产品？' },
  { icon: '📋', text: '查我的借据' },
  { icon: '✍️', text: '我想申请贷款' },
];

function SendIcon() {
  return (
    <svg className="send-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor"
         strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
      <line x1="22" y1="2" x2="11" y2="13" />
      <polygon points="22 2 15 22 11 13 2 9 22 2" />
    </svg>
  );
}

export default function App() {
  const { surfaces, rawMessages, sendMessage } = useA2UIStream();
  const [input, setInput] = useState('');
  const [showDev, setShowDev] = useState(true);
  const [loading, setLoading] = useState(false);
  const stageRef = useRef<HTMLDivElement>(null);

  // Auto-scroll stage to bottom when new surfaces arrive
  useEffect(() => {
    if (surfaces.length > 0) {
      stageRef.current?.scrollTo({ top: stageRef.current.scrollHeight, behavior: 'smooth' });
    }
  }, [surfaces.length]);

  const handleSend = async (text?: string) => {
    const msg = (text ?? input).trim();
    if (!msg || loading) return;
    setInput('');
    setLoading(true);
    try {
      await sendMessage(msg);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e: KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="app">
      {/* ── Header ── */}
      <header className="app-header">
        <div className="header-left">
          <div className="header-badge">🏦</div>
          <div>
            <div className="header-title">见贷 LumenLoan</div>
            <div className="header-subtitle">智慧银行贷款助手 · A2UI Demo</div>
          </div>
        </div>
        <div className="header-right">
          <button className="dev-toggle" onClick={() => setShowDev(v => !v)}>
            <span className={`dev-toggle-dot${showDev ? '' : ' off'}`} />
            {showDev ? '隐藏' : '显示'}协议流
          </button>
        </div>
      </header>

      {/* ── Body ── */}
      <div className="app-body">
        <main className="stage" ref={stageRef}>
          {surfaces.length === 0 && !loading && (
            <div className="stage-empty">
              <div className="stage-empty-hero">🏦</div>
              <h2>您好，我是见贷助手</h2>
              <p>您可以询问贷款产品、查询借据，或发起一笔新申请。AI 将实时生成可交互界面。</p>
              <div className="quick-prompts">
                {QUICK_PROMPTS.map(({ icon, text }) => (
                  <button key={text} className="quick-prompt" onClick={() => handleSend(text)}>
                    <span>{icon}</span>
                    {text}
                  </button>
                ))}
              </div>
            </div>
          )}

          {surfaces.map((surface: any) => (
            <div key={surface.id} className="surface-wrapper">
              <A2uiSurface surface={surface} />
            </div>
          ))}

          {loading && (
            <div className="surface-wrapper" style={{ padding: '16px 24px' }}>
              <div className="loading-dots">
                <span /><span /><span />
              </div>
            </div>
          )}
        </main>

        {showDev && <DevPanel messages={rawMessages} />}
      </div>

      {/* ── Footer ── */}
      <footer className="app-footer">
        <div className="input-row">
          <input
            className="chat-input"
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="输入消息，例如：有什么贷款产品？"
            disabled={loading}
          />
          <button
            className="send-btn"
            onClick={() => handleSend()}
            disabled={loading || !input.trim()}
            aria-label="发送"
          >
            <SendIcon />
          </button>
        </div>
      </footer>
    </div>
  );
}
