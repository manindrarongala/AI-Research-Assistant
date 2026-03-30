import React, { useState, useRef, useEffect } from 'react';
import { Send, Bot, User, Trash2, Search, Loader2 } from 'lucide-react';
import { clsx, type ClassValue } from 'clsx';
import { twMerge } from 'tailwind-merge';

function cn(...inputs: ClassValue[]) {
    return twMerge(clsx(inputs));
}

interface Message {
    role: 'user' | 'assistant';
    content: string;
}

export default function App() {
    const [messages, setMessages] = useState<Message[]>([]);
    const [input, setInput] = useState('');
    const [isLoading, setIsLoading] = useState(false);
    const scrollRef = useRef<HTMLDivElement>(null);

    useEffect(() => {
        if (scrollRef.current) {
            scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
        }
    }, [messages]);

    const handleSend = async () => {
        if (!input.trim() || isLoading) return;

        const userMessage = input.trim();
        setInput('');
        setMessages(prev => [...prev, { role: 'user', content: userMessage }]);
        setIsLoading(true);

        try {
            const response = await fetch('http://127.0.0.1:8000/query', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ input: userMessage }),
            });

            if (!response.ok) throw new Error('API Error');

            const data = await response.json();
            setMessages(prev => [...prev, { role: 'assistant', content: data.output }]);
        } catch (error) {
            setMessages(prev => [...prev, { role: 'assistant', content: "Error: Could not connect to the research engine." }]);
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <div className="min-h-screen chat-gradient flex font-outfit text-slate-200">
            {/* Sidebar */}
            <aside className="w-72 glass border-r border-white/5 hidden md:flex flex-col p-6">
                <div className="flex items-center gap-3 mb-10">
                    <div className="w-10 h-10 bg-gradient-to-br from-accent-blue to-accent-purple rounded-xl flex items-center justify-center shadow-lg shadow-blue-500/20">
                        <Search className="text-white w-6 h-6" />
                    </div>
                    <h1 className="text-xl font-bold tracking-tight">Research AI</h1>
                </div>

                <nav className="flex-1 space-y-2">
                    <div className="px-4 py-3 rounded-xl glass border border-white/10 text-sm">
                        <p className="font-semibold mb-1">Mode</p>
                        <p className="text-slate-400">Independent Deep-Dive</p>
                    </div>
                </nav>

                <button
                    onClick={() => setMessages([])}
                    className="flex items-center gap-2 px-4 py-3 rounded-xl hover:bg-white/5 transition-colors text-slate-400 hover:text-white"
                >
                    <Trash2 size={18} />
                    <span>Clear Conversation</span>
                </button>
            </aside>

            {/* Main Content */}
            <main className="flex-1 flex flex-col relative h-screen">
                {/* Header */}
                <header className="p-6 md:p-10">
                    <h2 className="text-4xl md:text-5xl font-bold text-gradient mb-2">AI Research Assistant</h2>
                    <p className="text-slate-400 text-lg">Expert deep-dives and independent real-time research.</p>
                </header>

                {/* Chat Area */}
                <div
                    ref={scrollRef}
                    className="flex-1 overflow-y-auto px-6 md:px-10 pb-32 space-y-6 scroll-smooth"
                >
                    {messages.length === 0 && !isLoading && (
                        <div className="h-full flex flex-col items-center justify-center opacity-20 select-none">
                            <Bot size={120} />
                            <p className="text-2xl mt-4">Start your research journey</p>
                        </div>
                    )}

                    {messages.map((msg, i) => (
                        <div
                            key={i}
                            className={cn(
                                "flex flex-col max-w-[85%] animate-in fade-in slide-in-from-bottom-2 duration-500",
                                msg.role === 'user' ? "ml-auto" : "mr-auto"
                            )}
                        >
                            <div className={cn(
                                "p-5 rounded-3xl shadow-xl leading-relaxed",
                                msg.role === 'user'
                                    ? "bg-gradient-to-br from-indigo-600 to-purple-700 text-white rounded-br-none"
                                    : "glass text-slate-200 rounded-bl-none"
                            )}>
                                {msg.content.split('\n').map((line, j) => (
                                    <p key={j} className={line.trim() === '' ? 'h-4' : 'mb-1'}>
                                        {line}
                                    </p>
                                ))}
                            </div>
                            <span className={cn(
                                "text-[10px] uppercase font-bold tracking-widest mt-2 opacity-40 px-2",
                                msg.role === 'user' ? "text-right" : "text-left"
                            )}>
                                {msg.role}
                            </span>
                        </div>
                    ))}

                    {isLoading && (
                        <div className="flex mr-auto glass p-6 rounded-3xl rounded-bl-none items-center gap-4 animate-pulse">
                            <Loader2 className="animate-spin text-accent-blue" />
                            <span className="text-slate-400">Synthesizing deep-dive report...</span>
                        </div>
                    )}
                </div>

                {/* Input Area */}
                <div className="absolute bottom-0 left-0 right-0 p-6 md:p-10 bg-gradient-to-t from-dark-900 to-transparent pt-20">
                    <div className="max-w-4xl mx-auto relative group">
                        <input
                            type="text"
                            value={input}
                            onChange={(e) => setInput(e.target.value)}
                            onKeyPress={(e) => e.key === 'Enter' && handleSend()}
                            placeholder="Ask for a detailed deep-dive..."
                            className="w-full glass bg-white/5 border-white/10 rounded-2xl py-5 pl-8 pr-16 focus:outline-none focus:ring-2 focus:ring-accent-blue/50 transition-all text-lg text-slate-100 placeholder:text-slate-500"
                        />
                        <button
                            onClick={handleSend}
                            disabled={isLoading || !input.trim()}
                            className="absolute right-3 top-1/2 -translate-y-1/2 p-3 rounded-xl bg-accent-blue text-white hover:bg-blue-400 disabled:opacity-50 disabled:grayscale transition-all shadow-lg shadow-blue-500/20"
                        >
                            <Send size={24} />
                        </button>
                    </div>
                </div>
            </main>
        </div>
    );
}
