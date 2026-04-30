import { useState, useCallback, useEffect, useRef } from 'react';
import { MessageProcessor } from '@a2ui/web_core/v0_9';
import { basicCatalog } from '@a2ui/react/v0_9';

type Processor = InstanceType<typeof MessageProcessor>;

export function useA2UIStream() {
  const processorRef = useRef<Processor | null>(null);
  const actionHandlerRef = useRef<((action: any) => Promise<void>) | null>(null);

  const [surfaces, setSurfaces] = useState<any[]>([]);
  const [rawMessages, setRawMessages] = useState<string[]>([]);

  if (!processorRef.current) {
    processorRef.current = new MessageProcessor(
      [basicCatalog],
      (action: any) => {
        actionHandlerRef.current?.(action);
      }
    );
  }

  const processor = processorRef.current;

  useEffect(() => {
    const sync = () => setSurfaces(Array.from(processor.model.surfacesMap.values()));
    const createdSub = processor.onSurfaceCreated(sync);
    const deletedSub = processor.onSurfaceDeleted(sync);
    return () => {
      createdSub.unsubscribe();
      deletedSub.unsubscribe();
    };
  }, [processor]);

  const processStream = useCallback(async (response: Response) => {
    const reader = response.body!.getReader();
    const decoder = new TextDecoder();
    let buf = '';
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      buf += decoder.decode(value, { stream: true });
      const lines = buf.split('\n\n');
      buf = lines.pop() ?? '';
      for (const line of lines) {
        if (!line.startsWith('data: ')) continue;
        const jsonStr = line.slice(6).trim();
        if (!jsonStr) continue;
        try {
          const msg = JSON.parse(jsonStr);
          setRawMessages(prev => [...prev, jsonStr]);
          processor.processMessages([msg]);
        } catch (e) {
          console.warn('Failed to parse A2UI message:', jsonStr, e);
        }
      }
    }
  }, [processor]);

  const sendMessage = useCallback(async (text: string) => {
    const res = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: text, session_id: 'demo' }),
    });
    await processStream(res);
  }, [processStream]);

  useEffect(() => {
    actionHandlerRef.current = async (action: any) => {
      const res = await fetch('/api/action', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(action),
      });
      await processStream(res);
    };
  }, [processStream]);

  return { surfaces, rawMessages, sendMessage };
}
