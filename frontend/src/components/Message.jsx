import React, { useState } from 'react';
import ReactMarkdown from 'react-markdown';
import { Sparkles, User, Copy, Check } from 'lucide-react';

const Message = ({ role, content }) => {
  const isUser = role === 'user';
  const [copied, setCopied] = useState(false);

  const handleCopy = () => {
    navigator.clipboard.writeText(content);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className={`message ${isUser ? 'user' : 'ai'}`}>
      <div className={`avatar ${isUser ? 'user' : 'ai'}`}>
        {isUser ? <User size={18} /> : <Sparkles size={18} />}
      </div>
      
      <div className="message-content">
        <div className={`bubble ${isUser ? 'user' : 'ai'}`}>
          <ReactMarkdown>{content}</ReactMarkdown>
        </div>

        {/* Copy Button - Visible for BOTH User and AI now */}
        <div className="message-footer">
          <button onClick={handleCopy} className="copy-btn-below">
            {copied ? <Check size={14} /> : <Copy size={14} />}
            <span style={{ marginLeft: '4px' }}>{copied ? 'Copied' : 'Copy'}</span>
          </button>
        </div>
      </div>
    </div>
  );
};

export default Message;