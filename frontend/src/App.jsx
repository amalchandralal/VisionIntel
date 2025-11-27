import React, { useState } from 'react';
import axios from 'axios';
import ChatInterface from './components/ChatInterface';
import ResearchVisualizer from './components/ResearchVisualizer';
import AccountPlan from './components/AccountPlan';
import { motion } from 'framer-motion';

function App() {
  const [messages, setMessages] = useState([
    { role: 'assistant', content: 'Welcome. I am your advanced research assistant. Which company shall we analyze today?' }
  ]);
  const [isProcessing, setIsProcessing] = useState(false);
  const [researchStatus, setResearchStatus] = useState('IDLE');
  const [accountPlan, setAccountPlan] = useState(null);

  const handleSendMessage = async (text) => {
    const newMessages = [...messages, { role: 'user', content: text }];
    setMessages(newMessages);
    setIsProcessing(true);

    try {
      const chatResponse = await axios.post('http://127.0.0.1:8000/api/chat/', {
        message: text,
        history: newMessages
      });

      const { message, action, data } = chatResponse.data;

      // Safety: Ensure message is a string to prevent React crash
      const safeMessage = typeof message === 'string' ? message : JSON.stringify(message || "");

      setMessages(prev => [...prev, { role: 'assistant', content: safeMessage }]);

      if (action === 'research_start' && data?.company) {
        await performResearch(data.company);
      }

    } catch (error) {
      console.error("Error:", error);
      setMessages(prev => [...prev, { role: 'assistant', content: "Connection error. Please ensure the backend is running." }]);
    } finally {
      setIsProcessing(false);
    }
  };

  const performResearch = async (company) => {
    setResearchStatus(`INITIALIZING SCAN: ${company.toUpperCase()}`);

    setTimeout(() => setResearchStatus(`ANALYZING FINANCIAL REPORTS...`), 1500);
    setTimeout(() => setResearchStatus(`MAPPING COMPETITIVE LANDSCAPE...`), 3000);
    setTimeout(() => setResearchStatus(`SYNTHESIZING STRATEGIC INSIGHTS...`), 4500);

    try {
      const planResponse = await axios.post('http://127.0.0.1:8000/api/plan/generate', {
        company_name: company
      });

      setAccountPlan(planResponse.data);
      setResearchStatus('COMPLETED');

      setMessages(prev => [...prev, {
        role: 'assistant',
        content: `Analysis complete. I have generated a comprehensive account plan for ${company}.`
      }]);

    } catch (error) {
      console.error("Research Error:", error);
      setResearchStatus('ERROR');
    }
  };

  return (
    <div className="h-screen w-screen text-slate-200 p-6 flex gap-6 overflow-hidden bg-black/90">
      {/* Left Panel: Chat */}
      <motion.div
        initial={{ opacity: 0, x: -20 }}
        animate={{ opacity: 1, x: 0 }}
        className="w-[400px] h-full flex flex-col border-r border-white/5 bg-black/40 backdrop-blur-2xl"
      >
        <ChatInterface
          messages={messages}
          onSendMessage={handleSendMessage}
          isProcessing={isProcessing}
        />
      </motion.div>

      {/* Right Panel: Workspace */}
      <div className="flex-1 h-full flex flex-col gap-6">
        {/* Top: Visualizer */}
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="h-[300px] glass-panel rounded-2xl overflow-hidden relative"
        >
          <ResearchVisualizer status={researchStatus} />
        </motion.div>

        {/* Bottom: Account Plan */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="flex-1 min-h-0 glass-panel rounded-2xl overflow-hidden"
        >
          <AccountPlan plan={accountPlan} />
        </motion.div>
      </div>
    </div>
  );
}

export default App;
