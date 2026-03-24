import { useState } from 'react';
import { askGuardrail } from '../../api/client';
import type { DynamicGuardrailResponse } from '../../types';
import EvidenceCard from './EvidenceCard';
import ApplyButton from './ApplyButton';

interface Props {
  variable: string;
  onClose: () => void;
}

const styles: Record<string, React.CSSProperties> = {
  overlay: {
    position: 'fixed',
    top: 0,
    right: 0,
    bottom: 0,
    width: 400,
    background: '#1c1f26',
    borderLeft: '1px solid #30363d',
    zIndex: 1000,
    display: 'flex',
    flexDirection: 'column',
    boxShadow: '-4px 0 20px rgba(0,0,0,0.4)',
  },
  header: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: '16px 20px',
    borderBottom: '1px solid #30363d',
  },
  title: {
    fontSize: 15,
    fontWeight: 700,
    color: '#e1e4e8',
  },
  closeBtn: {
    background: 'transparent',
    border: 'none',
    color: '#8b949e',
    fontSize: 18,
    cursor: 'pointer',
  },
  body: {
    flex: 1,
    overflowY: 'auto' as const,
    padding: 20,
  },
  inputRow: {
    display: 'flex',
    gap: 8,
    padding: '12px 20px',
    borderTop: '1px solid #30363d',
  },
  input: {
    flex: 1,
    background: '#0f1117',
    border: '1px solid #30363d',
    borderRadius: 6,
    padding: '8px 12px',
    color: '#e1e4e8',
    fontSize: 13,
    outline: 'none',
  },
  sendBtn: {
    padding: '8px 16px',
    background: '#58a6ff',
    color: '#fff',
    border: 'none',
    borderRadius: 6,
    fontSize: 13,
    fontWeight: 600,
    cursor: 'pointer',
  },
  sendBtnDisabled: {
    opacity: 0.5,
    cursor: 'not-allowed',
  },
  spinner: {
    textAlign: 'center' as const,
    padding: 20,
    color: '#8b949e',
    fontSize: 13,
  },
  uncertainty: {
    fontSize: 12,
    color: '#d29922',
    background: '#d2992218',
    padding: '8px 12px',
    borderRadius: 6,
    marginTop: 12,
    lineHeight: 1.5,
  },
  nextAction: {
    fontSize: 12,
    color: '#8b949e',
    marginTop: 8,
    lineHeight: 1.5,
  },
  variableTag: {
    fontSize: 11,
    color: '#58a6ff',
    background: '#58a6ff18',
    padding: '2px 8px',
    borderRadius: 4,
    marginBottom: 12,
    display: 'inline-block',
  },
};

export default function AIChatPanel({ variable, onClose }: Props) {
  const [question, setQuestion] = useState('');
  const [loading, setLoading] = useState(false);
  const [response, setResponse] = useState<DynamicGuardrailResponse | null>(null);
  const [error, setError] = useState('');

  const handleAsk = async () => {
    if (!question.trim() || loading) return;
    setLoading(true);
    setError('');
    try {
      const res = await askGuardrail(variable || 'general', question);
      setResponse(res);
    } catch (e: any) {
      setError(e.message || '질문 처리 중 오류가 발생했습니다.');
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleAsk();
    }
  };

  return (
    <div style={styles.overlay}>
      <div style={styles.header}>
        <span style={styles.title}>AI 가이드레일</span>
        <button style={styles.closeBtn} onClick={onClose}>✕</button>
      </div>

      <div style={styles.body}>
        {variable && <span style={styles.variableTag}>{variable}</span>}

        {loading && <div style={styles.spinner}>분석 중...</div>}

        {error && (
          <div style={{ color: '#f85149', fontSize: 13, padding: 12 }}>{error}</div>
        )}

        {response && !loading && (
          <>
            {response.evidences.map((ev, i) => (
              <EvidenceCard key={i} evidence={ev} />
            ))}

            {response.uncertainty && (
              <div style={styles.uncertainty}>불확실성: {response.uncertainty}</div>
            )}

            {response.next_action && (
              <div style={styles.nextAction}>다음 단계: {response.next_action}</div>
            )}

            <ApplyButton
              low={response.recommended_range.low}
              high={response.recommended_range.high}
              unit={response.recommended_range.unit}
              onApply={(val) => {
                // Value application would be handled by parent via store
                onClose();
              }}
            />
          </>
        )}

        {!response && !loading && !error && (
          <div style={{ color: '#8b949e', fontSize: 13, textAlign: 'center', padding: 40 }}>
            변수에 대한 질문을 입력하면 AI가 근거 기반 가이드를 제공합니다.
          </div>
        )}
      </div>

      <div style={styles.inputRow}>
        <input
          style={styles.input}
          placeholder="예: 이 변수의 적정 범위는?"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          onKeyDown={handleKeyDown}
        />
        <button
          style={{
            ...styles.sendBtn,
            ...(loading ? styles.sendBtnDisabled : {}),
          }}
          disabled={loading}
          onClick={handleAsk}
        >
          질문하기
        </button>
      </div>
    </div>
  );
}
