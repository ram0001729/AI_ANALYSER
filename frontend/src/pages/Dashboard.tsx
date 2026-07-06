import React, { useState, useEffect, useRef } from 'react';
import { motion } from 'framer-motion';
import Editor from '@monaco-editor/react';

const Dashboard = () => {
  const [code, setCode] = useState('// Write or paste some code here to get an AI review!\n\ndef hello_world():\n    print("Hello AI!")\n');
  const [language, setLanguage] = useState('python');
  const [githubUrl, setGithubUrl] = useState('');
  const [review, setReview] = useState('');
  const [loading, setLoading] = useState(false);
  const [statusStream, setStatusStream] = useState<string[]>([]);
  const [historicalReviews, setHistoricalReviews] = useState<any[]>([]);
  const [activeTab, setActiveTab] = useState<'editor' | 'chat'>('editor');
  const [chatMessages, setChatMessages] = useState<{role: string, content: string}[]>([]);
  const [chatInput, setChatInput] = useState('');
  const [isChatting, setIsChatting] = useState(false);
  const [issues, setIssues] = useState<any[]>([]);
  const ws = useRef<WebSocket | null>(null);

  useEffect(() => {
    // Fetch historical reviews
    fetch('http://localhost:8000/api/v1/reviews')
      .then(res => res.json())
      .then(data => setHistoricalReviews(data))
      .catch(console.error);

    // Connect to WebSocket using a random client ID
    const clientId = Math.random().toString(36).substring(7);
    ws.current = new WebSocket(`ws://localhost:8000/ws/${clientId}`);
    
    ws.current.onmessage = (event) => {
      const data = JSON.parse(event.data);
      if (data.type === 'progress') {
        setStatusStream(prev => [...prev, data.message]);
      } else if (data.type === 'result') {
        setReview(`Code Score: ${data.score}/100\nSeverity: ${data.severity}\n\nSummary:\n${data.summary}`);
        setIssues(data.all_issues || []);
        setLoading(false);
        setActiveTab('chat');
        setChatMessages([{ role: 'ai', content: 'Repository indexed successfully. What would you like to know about it?' }]);
      } else if (data.type === 'chat_response') {
        setChatMessages(prev => [...prev, { role: 'ai', content: data.message }]);
        setIsChatting(false);
      } else if (data.type === 'error') {
        setReview(`Error: ${data.message}`);
        setLoading(false);
        setIsChatting(false);
      }
    };

    return () => {
      if (ws.current) {
        const socket = ws.current;
        if (socket.readyState === WebSocket.OPEN) {
          socket.close();
        } else if (socket.readyState === WebSocket.CONNECTING) {
          socket.onopen = () => socket.close();
        }
      }
    };
  }, []);

  const handleReview = () => {
    if (!ws.current || ws.current.readyState !== WebSocket.OPEN) {
      setReview('WebSocket is not connected. Please refresh the page.');
      return;
    }
    setLoading(true);
    setReview('');
    setStatusStream(['Starting analysis...']);
    // Send analysis request through WebSocket
    ws.current.send(JSON.stringify({ action: 'analyze', code, language }));
  };

  const handleAnalyzeRepo = () => {
    if (!ws.current || ws.current.readyState !== WebSocket.OPEN) {
      setReview('WebSocket is not connected. Please refresh the page.');
      return;
    }
    if (!githubUrl.trim()) return;
    
    setLoading(true);
    setReview('');
    setStatusStream([`Initializing GitHub ingestion for ${githubUrl}...`]);
    ws.current.send(JSON.stringify({ action: 'analyze_repo', github_url: githubUrl }));
  };

  const handleSendMessage = () => {
    if (!ws.current || ws.current.readyState !== WebSocket.OPEN || !chatInput.trim() || !githubUrl) return;
    
    setChatMessages(prev => [...prev, { role: 'user', content: chatInput }]);
    setIsChatting(true);
    ws.current.send(JSON.stringify({ action: 'chat_repo', query: chatInput, github_url: githubUrl }));
    setChatInput('');
  };

  const applyFix = (originalCode: string, improvedCode: string, lineNumber: number) => {
    if (originalCode && code.includes(originalCode)) {
      setCode(code.replace(originalCode, improvedCode));
    } else {
      const lines = code.split('\n');
      if (lineNumber > 0 && lineNumber <= lines.length) {
        lines[lineNumber - 1] = improvedCode;
        setCode(lines.join('\n'));
      }
    }
  };

  return (
    <div className="min-h-screen bg-black text-[#ffff00] p-4 md:p-8">
      <motion.div 
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, ease: "easeOut" }}
        className="max-w-7xl mx-auto space-y-6"
      >
        <header className="flex flex-col md:flex-row justify-between items-center mb-8 gap-4">
          <h1 className="text-3xl font-bold text-[#ffff00]">
            Friendly Hypatia Enterprise
          </h1>
          <div className="flex items-center gap-4 w-full md:w-auto">
            <input 
              type="text" 
              placeholder="Paste GitHub URL..." 
              value={githubUrl}
              onChange={(e) => setGithubUrl(e.target.value)}
              className="bg-black border border-[#ffff00] text-[#ffff00] px-4 py-2 rounded-lg w-full md:w-64 focus:outline-none focus:ring-2 focus:ring-[#ffff00] transition-colors placeholder-[#ffff00]/50"
            />
            <button 
              onClick={handleAnalyzeRepo}
              disabled={loading || !githubUrl}
              className="bg-black hover:bg-[#ffff00] text-[#ffff00] hover:text-black border border-[#ffff00] px-4 py-2 rounded-lg font-semibold transition-colors disabled:opacity-50 whitespace-nowrap"
            >
              Analyze Repo
            </button>
            <button 
              onClick={handleReview}
              disabled={loading}
              className="bg-[#ffff00] hover:bg-black text-black hover:text-[#ffff00] border border-[#ffff00] px-6 py-2 rounded-lg font-bold transition-colors disabled:opacity-50 shadow-[0_0_15px_rgba(255,255,0,0.3)] hover:shadow-[0_0_25px_rgba(255,255,0,0.5)] whitespace-nowrap"
            >
              {loading && !githubUrl ? 'Reviewing...' : 'Analyze Snippet'}
            </button>
          </div>
        </header>

        <div className="flex flex-col lg:flex-row gap-6 h-[75vh]">
          {/* Sidebar */}
          <div className="w-full lg:w-72 glass-card rounded-2xl flex flex-col hidden lg:flex overflow-hidden relative">
            <div className="absolute top-0 left-0 w-full h-1 bg-[#ffff00]" />
            <div className="bg-black px-4 py-4 border-b border-[#ffff00] text-sm font-semibold tracking-wider text-[#ffff00] uppercase">
              Recent Reviews
            </div>
            <div className="flex-1 overflow-y-auto p-2 space-y-2">
              {historicalReviews.map(hr => (
                <div key={hr.id} className="p-3 bg-black hover:bg-[#ffff00]/10 rounded-lg cursor-pointer transition-colors border border-[#ffff00]">
                  <div className="text-sm font-medium text-[#ffff00] truncate" title={hr.repository}>{hr.repository}</div>
                  <div className="flex justify-between items-center mt-1">
                    <span className="text-xs text-[#ffff00]/70">{new Date(hr.created_at).toLocaleDateString()}</span>
                    <span className={`text-xs font-bold px-2 py-0.5 rounded-full border border-[#ffff00] text-[#ffff00]`}>
                      {hr.score}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="flex-1 grid grid-cols-1 lg:grid-cols-2 gap-6 h-full">
            <motion.div 
              whileHover={{ scale: 1.01 }}
              transition={{ duration: 0.2 }}
              className="glass-card rounded-2xl flex flex-col overflow-hidden relative"
            >
              <div className="absolute top-0 left-0 w-full h-1 bg-[#ffff00]" />
              <div className="bg-black px-4 py-3 border-b border-[#ffff00] flex justify-between items-center">
                <div className="flex gap-4">
                  <button 
                    onClick={() => setActiveTab('editor')}
                    className={`text-sm font-semibold tracking-wider uppercase transition-colors ${activeTab === 'editor' ? 'text-[#ffff00]' : 'text-[#ffff00]/50 hover:text-[#ffff00]/80'}`}
                  >
                    Code Editor
                  </button>
                  <button 
                    onClick={() => setActiveTab('chat')}
                    className={`text-sm font-semibold tracking-wider uppercase transition-colors ${activeTab === 'chat' ? 'text-[#ffff00]' : 'text-[#ffff00]/50 hover:text-[#ffff00]/80'}`}
                  >
                    Repo Chat
                  </button>
                </div>
                {activeTab === 'editor' && (
                  <select 
                    value={language} 
                    onChange={(e) => setLanguage(e.target.value)}
                    className="bg-black text-[#ffff00] border border-[#ffff00] rounded px-2 py-1 outline-none font-semibold cursor-pointer text-sm"
                  >
                    <option value="python">Python</option>
                    <option value="javascript">JavaScript</option>
                    <option value="java">Java</option>
                    <option value="c">C</option>
                    <option value="cpp">C++</option>
                  </select>
                )}
              </div>
              <div className="flex-1 overflow-hidden flex flex-col">
                {activeTab === 'editor' ? (
                  <Editor
                    height="100%"
                    language={language}
                    theme="vs-dark"
                    value={code}
                    onChange={(value) => setCode(value || '')}
                    options={{
                      minimap: { enabled: false },
                      fontSize: 14,
                      padding: { top: 16 }
                    }}
                  />
                ) : (
                  <div className="flex flex-col h-full bg-black">
                    <div className="flex-1 p-4 overflow-y-auto space-y-4">
                      {chatMessages.length === 0 ? (
                        <div className="h-full flex flex-col items-center justify-center text-[#ffff00]/50 text-center">
                          <svg className="w-12 h-12 mb-4 opacity-50" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" /></svg>
                          <p>Analyze a repository to start chatting with its codebase.</p>
                        </div>
                      ) : (
                        chatMessages.map((msg, i) => (
                          <div key={i} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                            <div className={`max-w-[85%] rounded-2xl px-4 py-2 ${msg.role === 'user' ? 'bg-[#ffff00] text-black font-semibold' : 'bg-[#ffff00]/10 text-[#ffff00] border border-[#ffff00]/30'}`}>
                              <p className="whitespace-pre-wrap text-sm">{msg.content}</p>
                            </div>
                          </div>
                        ))
                      )}
                      {isChatting && (
                        <div className="flex justify-start">
                          <div className="max-w-[85%] rounded-2xl px-4 py-2 bg-[#ffff00]/10 text-[#ffff00] border border-[#ffff00]/30">
                            <motion.div animate={{ opacity: [1, 0.5, 1] }} transition={{ repeat: Infinity, duration: 1.5 }} className="text-sm">
                              Thinking...
                            </motion.div>
                          </div>
                        </div>
                      )}
                    </div>
                    <div className="p-4 border-t border-[#ffff00]/30">
                      <div className="flex gap-2">
                        <input
                          type="text"
                          value={chatInput}
                          onChange={(e) => setChatInput(e.target.value)}
                          onKeyDown={(e) => e.key === 'Enter' && handleSendMessage()}
                          placeholder="Ask a question about the repository..."
                          className="flex-1 bg-black border border-[#ffff00] text-[#ffff00] px-4 py-2 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#ffff00] placeholder-[#ffff00]/50 text-sm"
                          disabled={!githubUrl || isChatting}
                        />
                        <button
                          onClick={handleSendMessage}
                          disabled={!chatInput.trim() || !githubUrl || isChatting}
                          className="bg-[#ffff00] text-black px-4 py-2 rounded-lg font-bold disabled:opacity-50 hover:shadow-[0_0_15px_rgba(255,255,0,0.4)] transition-all"
                        >
                          Send
                        </button>
                      </div>
                    </div>
                  </div>
                )}
              </div>
            </motion.div>
            
            <motion.div 
              whileHover={{ scale: 1.01 }}
              transition={{ duration: 0.2 }}
              className="glass-card rounded-2xl flex flex-col overflow-hidden relative"
            >
              <div className="absolute top-0 left-0 w-full h-1 bg-[#ffff00]" />
              <div className="bg-black px-4 py-3 border-b border-[#ffff00] text-sm font-semibold tracking-wider text-[#ffff00] uppercase">
                AI Review Output
              </div>
              <div className="flex-1 p-6 overflow-y-auto whitespace-pre-wrap font-sans text-[#ffff00]">
                {loading && statusStream.length > 0 && (
                  <div className="mb-4 text-[#ffff00] font-mono text-sm space-y-1 border-b border-[#ffff00] pb-4">
                    {statusStream.map((msg, i) => (
                      <motion.div 
                        key={i} 
                        initial={{ opacity: 0, x: -10 }} 
                        animate={{ opacity: 1, x: 0 }}
                      >
                        {'>'} {msg}
                      </motion.div>
                    ))}
                    <motion.div
                      animate={{ opacity: [1, 0, 1] }}
                      transition={{ repeat: Infinity, duration: 1.5 }}
                    >
                      {'>'} ...
                    </motion.div>
                  </div>
                )}
                {review && (
                  <div className="mb-6 pb-6 border-b border-[#ffff00]/30 text-sm whitespace-pre-wrap">
                    {review}
                  </div>
                )}
                {issues.length > 0 && (
                  <div className="space-y-4">
                    {issues.map((issue, idx) => (
                      <div key={idx} className="border border-[#ffff00]/50 rounded-xl p-4 bg-black relative">
                        <div className="flex justify-between items-start mb-4">
                          <h3 className={`font-bold text-lg ${issue.severity === 'Critical' || issue.severity === 'High' ? 'text-red-500' : issue.severity === 'Medium' ? 'text-yellow-500' : 'text-[#ffff00]'}`}>
                            {issue.severity} Issue ({issue.tool})
                          </h3>
                          <span className="text-xs font-mono bg-[#ffff00]/10 px-2 py-1 rounded border border-[#ffff00]/30">Line {issue.line}</span>
                        </div>
                        
                        <div className="space-y-4 text-sm">
                          <div>
                            <span className="font-semibold text-[#ffff00]/70 uppercase text-xs tracking-wider">Problem</span>
                            <p className="mt-1">{issue.message}</p>
                          </div>
                          
                          {issue.explanation && (
                            <div>
                              <span className="font-semibold text-[#ffff00]/70 uppercase text-xs tracking-wider">Explanation</span>
                              <p className="mt-1 text-[#ffff00]/90">{issue.explanation}</p>
                            </div>
                          )}
                          
                          {issue.suggestion && (
                            <div>
                              <span className="font-semibold text-[#ffff00]/70 uppercase text-xs tracking-wider">Suggested Fix</span>
                              <p className="mt-1 text-green-400">{issue.suggestion}</p>
                            </div>
                          )}
                          
                          {issue.improved_code && (
                            <div className="mt-4 pt-4 border-t border-[#ffff00]/20">
                              <span className="font-semibold text-[#ffff00]/70 uppercase text-xs tracking-wider">Improved Code</span>
                              <div className="mt-2 bg-[#ffff00]/10 border border-[#ffff00]/30 rounded-lg p-3 font-mono text-xs overflow-x-auto">
                                {issue.improved_code}
                              </div>
                              <button 
                                onClick={() => applyFix(issue.code, issue.improved_code, issue.line)}
                                className="mt-3 bg-[#ffff00] text-black px-4 py-2 rounded-lg font-bold text-xs hover:shadow-[0_0_15px_rgba(255,255,0,0.4)] transition-all"
                              >
                                Apply Fix to Editor
                              </button>
                            </div>
                          )}
                        </div>
                      </div>
                    ))}
                  </div>
                )}
                {!review && !loading && (
                  <div className="h-full flex items-center justify-center text-[#ffff00]/50 italic text-center px-4">
                    Select a recent review or analyze new code/repo.
                  </div>
                )}
              </div>
            </motion.div>
          </div>
        </div>
      </motion.div>
    </div>
  );
};

export default Dashboard;
