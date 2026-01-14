import React from 'react';
import { MessageSquare, Plus, Trash2 } from 'lucide-react';

const Sidebar = ({ sessions, activeSessionId, onSelectSession, onNewChat, onDeleteSession }) => {
  return (
    <div className="sidebar">
      <button onClick={onNewChat} className="new-chat-btn">
        <Plus size={20} />
        <span>New Chat</span>
      </button>

      <div className="history-list">
        <h3 style={{ fontSize: '12px', color: '#666', marginBottom: '10px', textTransform: 'uppercase' }}>
          Recent
        </h3>
        
        {sessions.map((session) => (
          <div
            key={session.id}
            onClick={() => onSelectSession(session.id)}
            className={`history-item ${activeSessionId === session.id ? 'active' : ''}`}
            // Add group class for hover effect
            style={{ position: 'relative', paddingRight: '30px' }} 
          >
            <MessageSquare size={16} />
            <span style={{ 
              whiteSpace: 'nowrap', 
              overflow: 'hidden', 
              textOverflow: 'ellipsis',
              maxWidth: '140px'
            }}>
              {session.title || "Untitled Conversation"}
            </span>

            {/* Delete Icon - Only visible on hover (handled via CSS opacity usually, but we'll keep it simple here) */}
            <button 
              onClick={(e) => {
                e.stopPropagation(); // Prevent clicking the chat itself
                if(window.confirm("Delete this chat?")) onDeleteSession(session.id);
              }}
              style={{
                position: 'absolute',
                right: '10px',
                background: 'none',
                border: 'none',
                color: '#ef4444', // Red color
                cursor: 'pointer',
                padding: '2px',
                display: 'flex',
                alignItems: 'center'
              }}
              title="Delete Chat"
            >
              <Trash2 size={14} />
            </button>
          </div>
        ))}
      </div>
      
      <div style={{ padding: '20px', fontSize: '12px', color: '#666', textAlign: 'center' }}>
        AI Assistant v1.0
      </div>
    </div>
  );
};

export default Sidebar;