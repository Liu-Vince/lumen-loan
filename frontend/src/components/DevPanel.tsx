import { useEffect, useRef } from 'react';

interface Props {
  messages: string[];
}

export function DevPanel({ messages }: Props) {
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages.length]);

  return (
    <aside className="dev-panel">
      <div className="dev-panel-header">
        <span className="dev-panel-title">A2UI Protocol Stream</span>
        {messages.length > 0 && (
          <span className="dev-panel-count">{messages.length}</span>
        )}
      </div>
      <div className="dev-panel-body">
        {messages.length === 0 && (
          <div className="dev-panel-empty">
            <span>●</span>
            <span>等待消息流…</span>
          </div>
        )}
        {messages.map((msg, i) => {
          let parsed: any;
          try { parsed = JSON.parse(msg); } catch { parsed = null; }
          const type = parsed
            ? (Object.keys(parsed).find(k => k !== 'version') ?? '?')
            : 'parse_error';
          return (
            <div key={i} className={`dev-msg dev-msg-${type}`}>
              <div className="dev-msg-type">{type}</div>
              <pre>{JSON.stringify(parsed, null, 2)}</pre>
            </div>
          );
        })}
        <div ref={bottomRef} />
      </div>
    </aside>
  );
}
