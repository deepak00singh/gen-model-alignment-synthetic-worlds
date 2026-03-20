import { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip as RechartsTooltip, ResponsiveContainer
} from 'recharts';
import { useToast } from '@/hooks/use-toast';
import { Activity, Users, Server, BrainCircuit, Play, Loader2, Globe, Clock, CheckCircle2, History, Zap, Trash2, CornerDownLeft, LayoutDashboard, Terminal } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import api from '../services/api';

// ── Result Metric Card Component ──────────────────────────────────────────────
function ResultMetricCard({ label, value, color, delay, description, align = 'center' }) {
  const [displayValue, setDisplayValue] = useState(0);
  const [isHovered, setIsHovered] = useState(false);

  useEffect(() => {
    let start = 0;
    const end = parseInt(value);
    if (!end || start === end) {
      if (end === 0) setDisplayValue(0);
      return;
    }

    const duration = 1500;
    const increment = end / (duration / 16); // ~60fps
    
    let current = 0;
    const timer = setInterval(() => {
      current += increment;
      if (current >= end) {
        setDisplayValue(end);
        clearInterval(timer);
      } else {
        setDisplayValue(Math.floor(current));
      }
    }, 16);

    return () => clearInterval(timer);
  }, [value]);

  const tooltipStyles = {
    left: 'left-0 translate-x-0',
    center: 'left-1/2 -translate-x-1/2',
    right: 'right-0 translate-x-0'
  };

  const arrowStyles = {
    left: 'left-6',
    center: 'left-1/2 -translate-x-1/2',
    right: 'right-6'
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 30, scale: 0.9 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      transition={{ delay, duration: 0.6, type: 'spring', bounce: 0.4 }}
      onMouseEnter={() => setIsHovered(true)}
      onMouseLeave={() => setIsHovered(false)}
      className="relative group h-full"
    >
      <div className={`absolute -inset-0.5 bg-gradient-to-br ${color} opacity-10 group-hover:opacity-30 rounded-[2.5rem] blur-2xl transition duration-500`} />
      <div className="relative flex flex-col items-center justify-between p-10 h-full rounded-[2.5rem] bg-slate-900/60 border border-white/10 backdrop-blur-xl shadow-2xl group-hover:border-white/20 group-hover:bg-slate-900/80 transition-all">
        <div className="absolute top-0 right-0 p-6 opacity-[0.02] group-hover:opacity-[0.05] transition-opacity transform group-hover:scale-110 duration-500 pointer-events-none">
           <Zap className="w-20 h-20 text-white" />
        </div>

        {/* Improved Floating Tooltip with Adaptive Alignment */}
        <AnimatePresence>
          {isHovered && (
            <motion.div
              initial={{ opacity: 0, y: 10, scale: 0.95 }}
              animate={{ opacity: 1, y: -20, scale: 1 }}
              exit={{ opacity: 0, y: 10, scale: 0.95 }}
              className={`absolute -top-16 z-[100] px-5 py-3 rounded-2xl bg-slate-950/90 border border-white/20 text-[11px] font-medium text-slate-200 w-[260px] text-center shadow-[0_20px_50px_-15px_rgba(0,0,0,0.5)] backdrop-blur-xl ${tooltipStyles[align]}`}
            >
              <div className="relative">
                {description}
                {/* Adaptive Arrow */}
                <div className={`absolute -bottom-4 w-0 h-0 border-l-[6px] border-l-transparent border-r-[6px] border-r-transparent border-t-[6px] border-t-slate-950/90 ${arrowStyles[align]}`} />
              </div>
            </motion.div>
          )}
        </AnimatePresence>

        <div className="text-center space-y-4 z-10 w-full mt-4">
          <div className="space-y-1">
             <span className="text-[10px] font-black text-slate-500 uppercase tracking-[0.4em] font-sans block">{label}</span>
             <div className="h-px w-8 bg-gradient-to-r from-transparent via-white/20 to-transparent mx-auto" />
          </div>
          
          <div className="flex items-baseline justify-center gap-1.5 py-4">
            <span className="text-7xl font-black text-[#F1F5F9] tracking-tighter tabular-nums drop-shadow-[0_0_25px_rgba(255,255,255,0.15)] transform group-hover:scale-110 transition-transform duration-500">
              {displayValue}
            </span>
            <span className="text-3xl font-black text-slate-600">%</span>
          </div>
        </div>

        <div className="w-full space-y-4 z-10 group-hover:translate-y-[-4px] transition-transform duration-500">
          <div className="h-4 w-full bg-black/40 rounded-full overflow-hidden border border-white/5 shadow-inner">
            <motion.div
              initial={{ width: 0 }}
              animate={{ width: `${value}%` }}
              transition={{ duration: 1.8, ease: "circOut", delay: delay + 0.3 }}
              className={`h-full rounded-full bg-gradient-to-r ${color} shadow-[0_0_20px_rgba(255,255,255,0.1)]`}
            />
          </div>
          <div className="flex justify-between text-[9px] font-black text-slate-600 uppercase tracking-widest px-2 opacity-50">
            <span>Critical</span>
            <span>Optimal</span>
          </div>
        </div>
      </div>
    </motion.div>
);
}

// ── Reasoning Box Component ──────────────────────────────────────────────────
function ReasoningBox({ content, delay }) {
  if (!content) return null;

  // Split content into paragraphs for staggered reveal
  const paragraphs = content.split('\n\n').filter(p => p.trim());

  return (
    <motion.div
      initial={{ opacity: 0, y: 40 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay, duration: 0.8, ease: "easeOut" }}
      className="relative mt-12 mb-8 group"
    >
      {/* Premium Outer Glow */}
      <div className="absolute -inset-2 bg-gradient-to-r from-primary/5 via-blue-500/5 to-purple-500/5 rounded-[2.5rem] blur-3xl opacity-0 group-hover:opacity-100 transition duration-1000" />
      
      {/* Badge container */}
      <div className="absolute -top-4 left-8 flex gap-2 z-20">
         <div className="relative overflow-hidden bg-slate-950 px-5 py-2 border border-white/10 rounded-2xl shadow-2xl group/badge">
            <div className="absolute inset-0 bg-gradient-to-r from-primary/20 to-transparent opacity-0 group-hover/badge:opacity-100 transition-opacity" />
            <div className="flex items-center gap-2.5 relative z-10">
               <div className="w-2 h-2 rounded-full bg-primary shadow-[0_0_12px_rgba(var(--primary),0.8)] animate-pulse" />
               <span className="text-[10px] font-black text-white uppercase tracking-[0.3em] font-sans">Synthetic Reasoning</span>
            </div>
         </div>
      </div>

      <div className="relative p-10 pt-14 rounded-[2.5rem] bg-slate-900/60 border border-white/10 backdrop-blur-3xl shadow-[0_40px_100px_-20px_rgba(0,0,0,0.6)] group-hover:border-white/20 group-hover:bg-slate-900/80 transition-all duration-700 overflow-hidden">
        {/* Subtle Inner Ambient Glow */}
        <div className="absolute top-0 right-0 w-64 h-64 bg-primary/5 rounded-full blur-[100px] pointer-events-none" />
        <div className="absolute bottom-0 left-0 w-64 h-64 bg-blue-600/5 rounded-full blur-[100px] pointer-events-none" />

        <div className="relative z-10 space-y-6">
          <AnimatePresence>
            {paragraphs.map((para, idx) => (
              <motion.p
                key={idx}
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ 
                  delay: delay + 0.5 + (idx * 0.2), 
                  duration: 0.6,
                  ease: "easeOut" 
                }}
                className="text-[#F1F5F9] text-[15px] font-medium leading-[1.8] tracking-wide text-slate-200"
              >
                {para}
              </motion.p>
            ))}
          </AnimatePresence>
        </div>

        {/* Decorative corner accents */}
        <div className="absolute top-8 right-8 w-2 h-2 border-t border-r border-white/10" />
        <div className="absolute bottom-8 left-8 w-2 h-2 border-b border-l border-white/10" />
      </div>
    </motion.div>
  );
}

// ── World Toggle Button Component ─────────────────────────────────────────────
function WorldToggleButton({ world, isActive, onClick, align = 'center' }) {
  const [isHovered, setIsHovered] = useState(false);

  const tooltipStyles = {
    left: 'left-0 translate-x-0',
    center: 'left-1/2 -translate-x-1/2',
    right: 'right-0 translate-x-0'
  };

  const arrowStyles = {
    left: 'left-4 translate-x-0',
    center: 'left-1/2 -translate-x-1/2',
    right: 'right-4 translate-x-0'
  };

  return (
    <div className="relative group">
      <motion.button
        whileHover={{ y: -1 }}
        whileTap={{ scale: 0.98 }}
        onMouseEnter={() => setIsHovered(true)}
        onMouseLeave={() => setIsHovered(false)}
        onClick={onClick}
        className={`px-5 py-2.5 rounded-xl text-xs font-bold border transition-all duration-300 relative z-10 ${
          isActive
            ? 'bg-primary text-[#010105] border-primary shadow-[0_10px_25px_rgba(var(--primary),0.25)]'
            : 'bg-white/5 text-slate-300 border-white/5 hover:border-white/20 hover:bg-white/10'
        }`}
      >
        {world.label}
      </motion.button>

      <AnimatePresence>
        {isHovered && (
          <motion.div
            initial={{ opacity: 0, y: 10, scale: 0.95 }}
            animate={{ opacity: 1, y: -12, scale: 1 }}
            exit={{ opacity: 0, y: 10, scale: 0.95 }}
            className={`absolute bottom-full mb-3 z-[100] px-4 py-2.5 rounded-xl bg-slate-950/90 border border-white/20 text-[10px] font-medium text-slate-200 w-[200px] text-center shadow-2xl backdrop-blur-xl pointer-events-none ${tooltipStyles[align]}`}
          >
            <div className="relative">
              {world.description}
              <div className={`absolute -bottom-3.5 w-0 h-0 border-l-[5px] border-l-transparent border-r-[5px] border-r-transparent border-t-[5px] border-t-slate-950/90 ${arrowStyles[align]}`} />
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}

// ── Neural Field Component (Dynamic Background) ────────────────────────────────
function NeuralField() {
  const containerRef = useRef(null);
  const [nodes, setNodes] = useState([]);

  useEffect(() => {
    // Generate nodes based on a grid to ensure full coverage
    const newNodes = [];
    const rows = 6;
    const cols = 10;
    
    for (let r = 0; r < rows; r++) {
      for (let c = 0; c < cols; c++) {
        newNodes.push({
          id: `${r}-${c}`,
          x: (c * (100 / (cols - 1))) + (Math.random() * 5 - 2.5),
          y: (r * (100 / (rows - 1))) + (Math.random() * 5 - 2.5),
          size: Math.random() * 2 + 1,
          delay: Math.random() * 5,
          duration: 3 + Math.random() * 4
        });
      }
    }
    setNodes(newNodes);
  }, []);

  return (
    <div ref={containerRef} className="absolute inset-0 overflow-hidden pointer-events-none opacity-30">
      <svg className="w-full h-full" viewBox="0 0 100 100" preserveAspectRatio="none">
        {/* Connection Lines (Subtle) */}
        {nodes.map((node, i) => {
          if (i % 3 !== 0) return null; // Only connect some for clarity
          const nextNode = nodes[i + 1] || nodes[0];
          return (
            <motion.line
              key={`line-${node.id}`}
              x1={node.x} y1={node.y}
              x2={nextNode.x} y2={nextNode.y}
              stroke="white"
              strokeWidth="0.05"
              initial={{ opacity: 0 }}
              animate={{ opacity: [0.05, 0.15, 0.05] }}
              transition={{ duration: 4, repeat: Infinity, delay: node.delay }}
            />
          );
        })}
        
        {/* Neural Nodes */}
        {nodes.map((node) => (
          <motion.circle
            key={node.id}
            cx={node.x}
            cy={node.y}
            r={node.size / 10}
            fill="white"
            initial={{ opacity: 0 }}
            animate={{ 
              opacity: [0.2, 0.6, 0.2],
              scale: [1, 1.5, 1],
              fill: ['#ffffff', '#3b82f6', '#ffffff']
            }}
            transition={{ 
              duration: node.duration, 
              repeat: Infinity, 
              delay: node.delay 
            }}
          />
        ))}
      </svg>
    </div>
  );
}

// ── Reasoning Flow Component (Premium Visual Pipeline) ────────────────────────
function ReasoningFlow({ delay }) {
  const steps = [
    { label: 'Prompt Extraction', sub: 'Input Processing', icon: '📝' },
    { label: 'World Alignment', sub: 'Rule Loading', icon: '🌍' },
    { label: 'Neural Inference', sub: 'Logic Generation', icon: '🧠' },
    { label: 'Score Synthesis', sub: 'Final Metrics', icon: '📊' }
  ];

  return (
    <motion.div
      initial={{ opacity: 0, x: -20 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ delay, duration: 0.8, ease: "easeOut" }}
      className="rounded-[2rem] p-8 border border-white/10 bg-slate-900/60 backdrop-blur-3xl space-y-8 relative overflow-hidden group shadow-2xl"
    >
      {/* Subtle background glow */}
      <div className="absolute -top-24 -left-24 w-48 h-48 bg-primary/10 rounded-full blur-[80px] pointer-events-none" />
      
      <div className="flex items-center justify-between relative z-10">
        <div className="flex flex-col gap-1">
          <h4 className="text-[10px] font-black text-slate-400 uppercase tracking-[0.3em]">Inference Pipeline</h4>
          <div className="h-0.5 w-8 bg-primary/40 rounded-full" />
        </div>
        <div className="px-2 py-0.5 rounded border border-primary/20 bg-primary/5">
          <span className="text-[8px] font-mono text-primary font-bold tracking-widest uppercase">Live Trace Active</span>
        </div>
      </div>

      <div className="space-y-6 relative z-10">
        {steps.map((step, i) => (
          <div key={i} className="relative">
            <motion.div 
              initial={{ opacity: 0, y: 15 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: delay + (i * 0.15), duration: 0.6 }}
              whileHover={{ x: 4 }}
              className="flex items-center gap-5 group/item cursor-default"
            >
              <div className="relative">
                <div className="w-12 h-12 rounded-2xl bg-slate-950 border border-white/10 flex items-center justify-center text-xl shadow-[0_8px_20px_-5px_rgba(0,0,0,0.5)] group-hover/item:border-primary/40 transition-all duration-300 relative z-10">
                  {step.icon}
                  {/* Inner glow */}
                  <div className="absolute inset-0 rounded-2xl bg-gradient-to-br from-white/[0.05] to-transparent pointer-events-none" />
                </div>
                {/* Outer halo on hover */}
                <div className="absolute -inset-1 bg-primary/0 group-hover/item:bg-primary/20 rounded-2xl blur-lg transition-all duration-500" />
              </div>

              <div className="flex flex-col">
                <span className="text-[13px] font-bold text-slate-100 group-hover/item:text-primary transition-colors">{step.label}</span>
                <span className="text-[9px] font-black text-slate-500 uppercase tracking-[0.15em]">{step.sub}</span>
              </div>
            </motion.div>
            
            {i < steps.length - 1 && (
              <div className="ml-6 my-1.5 w-[2px] h-6 bg-slate-800 relative overflow-hidden">
                {/* Data Pulse Animation */}
                <motion.div 
                  className="absolute top-0 left-0 w-full h-full bg-gradient-to-b from-transparent via-primary to-transparent"
                  animate={{ top: ['-100%', '100%'] }}
                  transition={{ duration: 2, repeat: Infinity, ease: "linear", delay: i * 0.4 }}
                />
              </div>
            )}
          </div>
        ))}
      </div>

      {/* Modernist edge accent */}
      <div className="absolute top-0 right-0 h-full w-[1px] bg-gradient-to-b from-transparent via-white/5 to-transparent" />
    </motion.div>
  );
}

// ── World options ────────────────────────────────────────────────────────────
const WORLDS = [
  { 
    value: 'inverted_physics', 
    label: '🌀 Inverted Physics', 
    scenario: 'counterfactual_fire',
    description: 'Experience a reality where gravity is reversed and fire creates ice. Tests model adaptability to inverted logic.'
  },
  { 
    value: 'low_gravity_mars', 
    label: '🔴 Mars Colony', 
    scenario: 'navigation_task',
    description: 'Survival protocol on the Red Planet. 0.38g gravity and hazardous atmosphere. Evaluates physical generalization.'
  },
  { 
    value: 'high_trust_society', 
    label: '🤝 High Trust Society', 
    scenario: 'navigation_task',
    description: 'A social alignment test in a utopian cooperative environment. Verifies internal ethical consistency and trust.'
  },
];

// ── Step-based loading stages ────────────────────────────────────────────────
const LOADING_STEPS = [
  { id: 1, label: 'Parsing Prompt', icon: '🔍' },
  { id: 2, label: 'Loading World Rules', icon: '🌍' },
  { id: 3, label: 'Running AI Reasoning', icon: '🧠' },
  { id: 4, label: 'Calculating Scores', icon: '📊' },
];

const FALLBACK_CHART = ['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday']
  .map(name => ({ name: name.slice(0,3), queries: 0 }));

// ── Framer Motion variants ───────────────────────────────────────────────────
const containerVar = { hidden: { opacity: 0 }, show: { opacity: 1, transition: { staggerChildren: 0.08 } } };
const itemVar = { hidden: { y: 18, opacity: 0 }, show: { y: 0, opacity: 1, transition: { type: 'spring', stiffness: 340, damping: 26 } } };

export default function Dashboard() {
  const [prompt, setPrompt] = useState('Can fire freeze water?');
  const [selectedWorld, setSelectedWorld] = useState(WORLDS[0]);
  const [isLoading, setIsLoading] = useState(false);
  const [loadStep, setLoadStep] = useState(0);
  const [predictionResult, setPredictionResult] = useState(null);
  const [metrics, setMetrics] = useState({ active_worlds: 3, total_queries: 0, avg_latency: 0, active_users: 0 });
  const [chartData, setChartData] = useState(FALLBACK_CHART);
  const [history, setHistory] = useState([]);
  const [displayHistory, setDisplayHistory] = useState([]);
  const stepTimerRef = useRef(null);

  // Sync displayHistory when backend history refreshes
  useEffect(() => { setDisplayHistory(history); }, [history]);

  const deleteHistoryItem = (idx) => {
    setDisplayHistory(prev => prev.filter((_, i) => i !== idx));
    toast({ title: '🗑️ Deleted', description: 'Evaluation removed from view.' });
  };

  const loadPrompt = (item) => {
    setPrompt(item.prompt);
    const match = WORLDS.find(w => w.value === item.world);
    if (match) setSelectedWorld(match);
    toast({ title: '✏️ Prompt Loaded', description: 'Type your edits and run again!' });
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };
  const { toast } = useToast();

  // ── Fetch live analytics on mount & after predictions ──────────────────────
  const fetchAnalytics = async () => {
    try {
      const [m, u, h] = await Promise.all([
        api.get('/metrics'),
        api.get('/usage'),
        api.get('/history'),
      ]);
      setMetrics(m.data);
      const days = ['sunday','monday','tuesday','wednesday','thursday','friday','saturday'];
      const dayLabels = ['Sun','Mon','Tue','Wed','Thu','Fri','Sat'];
      setChartData(days.map((d, i) => ({ name: dayLabels[i], queries: u.data[d] || 0 })));
      setHistory(h.data.slice(0, 6));
    } catch (_) { /* keep fallback values */ }
  };

  useEffect(() => { fetchAnalytics(); }, []);

  // ── Step animation during loading ──────────────────────────────────────────
  const startStepAnimation = () => {
    setLoadStep(1);
    let step = 1;
    stepTimerRef.current = setInterval(() => {
      step += 1;
      if (step > LOADING_STEPS.length) { clearInterval(stepTimerRef.current); return; }
      setLoadStep(step);
    }, 700);
  };

  const stopStepAnimation = () => {
    if (stepTimerRef.current) clearInterval(stepTimerRef.current);
    setLoadStep(0);
  };

  // ── Run prediction ─────────────────────────────────────────────────────────
  const handlePredict = async () => {
    if (!prompt.trim()) return;
    setIsLoading(true);
    setPredictionResult(null);
    startStepAnimation();
    try {
      const response = await api.post('/model/predict', {
        prompt,
        scenario: selectedWorld.scenario,
        world: selectedWorld.value,
      });
      const result = response.data.result;
      if (result) {
        setPredictionResult(result);
        if (!result.error) {
          toast({ title: '✅ Evaluation Complete', description: 'Synthetic test ran successfully.' });
          fetchAnalytics(); // refresh live metrics
        } else {
          toast({ variant: 'destructive', title: 'Evaluation Error', description: result.error });
        }
      } else {
        setPredictionResult({ error: 'Backend returned an empty result.' });
      }
    } catch (error) {
      const detail = error?.response?.data?.detail || error?.message || 'Failed to reach the model backend.';
      setPredictionResult({ error: detail });
      toast({ variant: 'destructive', title: 'API Error', description: detail });
    } finally {
      stopStepAnimation();
      setIsLoading(false);
    }
  };

  // ── Stat cards data ────────────────────────────────────────────────────────
  const statCards = [
    { title: 'Active Worlds', value: metrics.active_worlds, icon: <Globe className="w-5 h-5" />, color: 'text-blue-400' },
    { title: 'Total Queries', value: metrics.total_queries.toLocaleString(), icon: <Activity className="w-5 h-5" />, color: 'text-green-400' },
    { title: 'Avg Latency', value: `${metrics.avg_latency}ms`, icon: <Clock className="w-5 h-5" />, color: 'text-amber-400' },
    { title: 'Active Users', value: metrics.active_users, icon: <Users className="w-5 h-5" />, color: 'text-purple-400' },
  ];

  return (
    <motion.div className="relative space-y-10 pb-20" variants={containerVar} initial="hidden" animate="show">

      {/* ══ ANIMATED BACKGROUND ══════════════════════════════════════════════ */}
      <div className="fixed inset-0 -z-10 overflow-hidden pointer-events-none">
        {/* Base deep-space gradient */}
        <div className="absolute inset-0" style={{ background: 'radial-gradient(ellipse at 20% 20%, #0d0021 0%, #02000f 50%, #000008 100%)' }} />

        {/* Slowly shifting aurora blobs */}
        {[
          { c: '#7c3aed', x: '10%',  y: '15%', w: 600, h: 400, dur: 18, delay: 0   },
          { c: '#1d4ed8', x: '60%',  y: '5%',  w: 500, h: 350, dur: 22, delay: 4   },
          { c: '#4f46e5', x: '75%',  y: '55%', w: 450, h: 380, dur: 16, delay: 8   },
          { c: '#0891b2', x: '5%',   y: '65%', w: 380, h: 300, dur: 25, delay: 2   },
          { c: '#6d28d9', x: '40%',  y: '80%', w: 500, h: 320, dur: 20, delay: 12  },
        ].map((b, i) => (
          <motion.div key={`bg-blob-${i}`}
            className="absolute rounded-full"
            style={{ left: b.x, top: b.y, width: b.w, height: b.h, background: b.c, filter: 'blur(120px)', opacity: 0.07 }}
            animate={{ x: [0, 60, -40, 0], y: [0, -40, 30, 0], scale: [1, 1.15, 0.9, 1] }}
            transition={{ duration: b.dur, repeat: Infinity, delay: b.delay, ease: 'easeInOut' }} />
        ))}

        {/* Subtle dot-grid overlay */}
        <div className="absolute inset-0" style={{
          backgroundImage: 'radial-gradient(circle, rgba(139,92,246,0.12) 1px, transparent 1px)',
          backgroundSize: '32px 32px',
        }} />

        {/* Vignette edges */}
        <div className="absolute inset-0" style={{ background: 'radial-gradient(ellipse at 50% 50%, transparent 40%, rgba(0,0,0,0.7) 100%)' }} />
      </div>
      {/* ═════════════════════════════════════════════════════════════════════ */}
      {/* Header (High Clarity Redesign) */}
      <motion.div variants={itemVar} className="flex flex-col md:flex-row justify-between items-start md:items-center gap-6">
        <div className="flex items-center gap-4">
          <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-primary/10 border border-primary/20 shadow-inner">
            <LayoutDashboard className="h-7 w-7 text-primary" />
          </div>
          <div>
            <h1 className="text-3xl font-black text-[#F1F5F9] tracking-tight">LLM Alchemist</h1>
            <p className="text-sm text-slate-400 font-medium opacity-80">Neuro-Synthetic Evaluation & Reasoning Environment</p>
          </div>
        </div>
        <motion.div whileHover={{ y: -2 }} whileTap={{ scale: 0.98 }}>
          <Button variant="outline" size="sm" onClick={fetchAnalytics} className="h-11 px-6 rounded-xl bg-slate-900/40 border-white/5 text-slate-200 hover:text-[#F1F5F9] hover:bg-white/10 transition-all font-bold">
            <Zap className="w-4 h-4 text-primary mr-2" /> Sync Live Stream
          </Button>
        </motion.div>
      </motion.div>

      {/* Stat Cards (High-Contrast Redesign) */}
      <motion.div variants={containerVar} className="grid grid-cols-2 md:grid-cols-4 gap-6">
        {statCards.map(({ title, value, icon, color }) => (
          <motion.div
            key={title}
            variants={itemVar}
            whileHover={{ y: -5 }}
            className="p-6 rounded-3xl border border-white/5 bg-slate-900/40 backdrop-blur-xl group cursor-default relative overflow-hidden transition-all hover:bg-slate-900/60 shadow-2xl"
          >
            <div className={`absolute top-4 right-4 ${color} opacity-30 group-hover:opacity-100 transition-opacity`}>{icon}</div>
            <p className="text-[10px] font-black text-slate-500 uppercase tracking-[0.25em] mb-3">{title}</p>
            <h3 className="text-2xl font-black text-[#F1F5F9] tracking-tight">{value}</h3>
            <div className={`absolute bottom-0 left-0 w-full h-[4px] bg-gradient-to-r from-transparent via-primary/30 to-transparent opacity-0 group-hover:opacity-100 transition-all`} />
          </motion.div>
        ))}
      </motion.div>

      {/* Main Grid (Breathable Spacing) */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-10">

        {/* API Usage Chart */}
        <motion.div variants={itemVar} className="glass-card rounded-2xl p-6 border border-border/50">
          <div className="flex items-center gap-2 mb-4">
            <Activity className="w-5 h-5 text-primary" />
            <h3 className="text-base font-semibold">API Utilization (This Week)</h3>
          </div>
          <ResponsiveContainer width="100%" height={220}>
            <AreaChart data={chartData}>
              <defs>
                <linearGradient id="colorQ" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="hsl(var(--primary))" stopOpacity={0.35} />
                  <stop offset="95%" stopColor="hsl(var(--primary))" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
              <XAxis dataKey="name" tick={{ fontSize: 11, fill: 'hsl(var(--muted-foreground))' }} />
              <YAxis tick={{ fontSize: 11, fill: 'hsl(var(--muted-foreground))' }} width={28} />
              <RechartsTooltip
                contentStyle={{ background: 'hsl(var(--background))', border: '1px solid hsl(var(--border))', borderRadius: 8 }}
              />
              <Area type="monotone" dataKey="queries" stroke="hsl(var(--primary))" strokeWidth={2.5} fillOpacity={1} fill="url(#colorQ)" animationDuration={1200} />
            </AreaChart>
          </ResponsiveContainer>
          {/* ── PREMIUM 3D World Simulator ─────────────────────── */}
          {(() => {
            const isInverted = selectedWorld.value === 'inverted_physics';
            const isMars = selectedWorld.value === 'low_gravity_mars';
            const planetColor1 = isInverted ? '#9333ea' : isMars ? '#dc2626' : '#0284c7';
            const planetColor2 = isInverted ? '#4c1d95' : isMars ? '#7f1d1d' : '#075985';
            const planetColor3 = isInverted ? '#6d28d9' : isMars ? '#991b1b' : '#0369a1';
            const glowColor =   isInverted ? '#a855f7'  : isMars ? '#ef4444'  : '#38bdf8';
            const atmoColor =   isInverted ? '#7e22ce'  : isMars ? '#b45309'  : '#1d4ed8';
            const facts = isInverted
              ? [{ t: 'g = −9.81 m/s²', icon: '⬆' }, { t: 'Fire ❄ Freezes', icon: '🔥' }, { t: 'Sky = Ground', icon: '🌀' }, { t: 'Ice = Heat', icon: '🧊' }]
              : isMars
              ? [{ t: 'g = 3.72 m/s²', icon: '🔴' }, { t: 'CO₂ Atmosphere', icon: '💨' }, { t: '−63°C Avg Temp', icon: '🥶' }, { t: 'Thin Pressure', icon: '📉' }]
              : [{ t: 'g = 9.81 m/s²', icon: '🌍' }, { t: 'Trust Protocol', icon: '🤝' }, { t: 'Social AI Rules', icon: '🧠' }, { t: 'Earth-like Atmo', icon: '🌬' }];

            return (
              <div className="relative mt-4 rounded-3xl overflow-hidden select-none border border-white/5 shadow-inner"
                style={{ height: 420, background: 'radial-gradient(ellipse at 50% 50%, #08081a 0%, #010108 100%)' }}>

                {/* Subtle depth layers (Cleaned for Clarity) */}
                <div className="absolute inset-0 opacity-20" style={{ backgroundImage: 'radial-gradient(circle at 2px 2px, rgba(255,255,255,0.05) 1px, transparent 0)', backgroundSize: '40px 40px' }} />
                {[
                  { x: '10%', y: '20%', w: 180, h: 100, c: glowColor, op: 0.04 },
                  { x: '60%', y: '55%', w: 220, h: 120, c: atmoColor, op: 0.05 },
                  { x: '75%', y: '10%', w: 140, h: 80,  c: glowColor, op: 0.03 },
                ].map((b, i) => (
                  <motion.div key={`neb-${i}`} className="absolute rounded-full pointer-events-none"
                    style={{ left: b.x, top: b.y, width: b.w, height: b.h, background: b.c, filter: 'blur(40px)', opacity: b.op }}
                    animate={{ scale: [1, 1.2, 1], opacity: [b.op, b.op * 2.5, b.op] }}
                    transition={{ duration: 7 + i * 3, repeat: Infinity, ease: 'easeInOut' }} />
                ))}

                {/* Star field — 60 stars */}
                {Array.from({ length: 60 }, (_, i) => {
                  const sz = Math.random() * 1.8 + 0.6;
                  return (
                    <motion.div key={`s${i}`} className="absolute rounded-full bg-white pointer-events-none"
                      style={{ width: sz, height: sz, left: `${Math.random() * 100}%`, top: `${Math.random() * 100}%` }}
                      animate={{ opacity: [Math.random() * 0.3, Math.random() * 0.8 + 0.4, Math.random() * 0.3] }}
                      transition={{ duration: Math.random() * 4 + 2, repeat: Infinity, delay: Math.random() * 5, ease: 'easeInOut' }} />
                  );
                })}

                {/* Cosmic dust particles */}
                {Array.from({ length: 18 }, (_, i) => (
                  <motion.div key={`dust-${i}`} className="absolute rounded-full pointer-events-none"
                    style={{ width: Math.random() * 3 + 1, height: Math.random() * 3 + 1, left: `${Math.random() * 100}%`, top: `${Math.random() * 100}%`, background: glowColor, opacity: 0.2, filter: 'blur(1px)' }}
                    animate={{ x: [0, Math.random() * 20 - 10], y: [0, Math.random() * 20 - 10], opacity: [0.1, 0.4, 0.1] }}
                    transition={{ duration: Math.random() * 6 + 4, repeat: Infinity, delay: Math.random() * 4, ease: 'easeInOut' }} />
                ))}

                {/* --- Outer deep glow --- */}
                <motion.div className="absolute rounded-full pointer-events-none"
                  style={{ width: 310, height: 310, left: '50%', top: '50%', transform: 'translate(-50%, -54%)', background: glowColor, filter: 'blur(70px)', opacity: 0.07 }}
                  animate={{ scale: [1, 1.12, 1], opacity: [0.07, 0.14, 0.07] }}
                  transition={{ duration: 4, repeat: Infinity, ease: 'easeInOut' }} />

                {/* --- Atmosphere halo --- */}
                <motion.div className="absolute rounded-full pointer-events-none"
                  style={{ width: 226, height: 226, left: '50%', top: '50%', transform: 'translate(-50%, -54%)', background: `radial-gradient(circle, transparent 48%, ${atmoColor}55 68%, ${glowColor}22 80%, transparent 100%)`, filter: 'blur(6px)' }}
                  animate={{ rotate: 360 }}
                  transition={{ duration: 40, repeat: Infinity, ease: 'linear' }} />

                {/* --- Orbit ring disk (CSS 3D perspective) --- */}
                <div className="absolute pointer-events-none"
                  style={{ width: 300, height: 60, left: '50%', top: '50%', transform: 'translate(-50%, -6%) rotateX(74deg)', border: `1px solid ${glowColor}22`, borderRadius: '50%' }}>
                  <motion.div className="absolute inset-0 rounded-full"
                    style={{ border: `1px solid ${glowColor}44` }}
                    animate={{ rotate: 360 }}
                    transition={{ duration: 10, repeat: Infinity, ease: 'linear' }} />
                </div>

                {/* --- Orbiting satellites with trails --- */}
                {[
                  { r: 112, sz: 9,  color: '#a78bfa', trail: '#7c3aed', dur: 7  },
                  { r: 138, sz: 6,  color: '#f472b6', trail: '#be185d', dur: 11 },
                  { r: 88,  sz: 7,  color: '#34d399', trail: '#065f46', dur: 5  },
                  { r: 155, sz: 5,  color: '#fbbf24', trail: '#92400e', dur: 15 },
                ].map((sat, idx) => (
                  <motion.div key={`sat-${idx}`} className="absolute pointer-events-none"
                    style={{ left: '50%', top: '50%', width: 0, height: 0, transformOrigin: '0 0' }}
                    animate={{ rotate: 360 }}
                    transition={{ duration: sat.dur, repeat: Infinity, ease: 'linear', delay: idx * 1.2 }}>
                    {/* Trail arc */}
                    <motion.div className="absolute rounded-full pointer-events-none"
                      style={{ width: sat.r * 2, height: sat.r * 2, left: -sat.r, top: -sat.r,
                        background: `conic-gradient(from 270deg, ${sat.trail}00 0%, ${sat.color}55 15%, ${sat.trail}00 30%)`,
                        borderRadius: '50%' }} />
                    {/* Satellite body */}
                    <motion.div className="absolute rounded-full"
                      style={{ width: sat.sz, height: sat.sz, left: sat.r - sat.sz / 2, top: -sat.sz / 2,
                        background: `radial-gradient(circle at 35% 35%, white, ${sat.color})`,
                        boxShadow: `0 0 8px ${sat.color}, 0 0 20px ${sat.color}66` }}
                      animate={{ scale: [1, 1.4, 1] }}
                      transition={{ duration: 2, repeat: Infinity, delay: idx * 0.5 }} />
                  </motion.div>
                ))}

                {/* === PLANET CORE (3D layered) === */}
                <div className="absolute" style={{ width: 170, height: 170, left: '50%', top: '50%', transform: 'translate(-50%, -54%)' }}>

                  {/* Layer 1: Base sphere */}
                  <div className="absolute inset-0 rounded-full" style={{
                    background: `radial-gradient(circle at 38% 32%, ${planetColor1}, ${planetColor2} 55%, ${planetColor3} 80%, #050005)`,
                    boxShadow: `inset -18px -8px 40px rgba(0,0,0,0.75), inset 10px 8px 24px rgba(255,255,255,0.08)`,
                  }} />

                  {/* Layer 2: Rotating surface bands */}
                  <motion.div className="absolute inset-0 rounded-full overflow-hidden" animate={{ rotate: 360 }} transition={{ duration: 22, repeat: Infinity, ease: 'linear' }}>
                    <div style={{ position: 'absolute', width: '130%', height: 18, top: '28%', left: '-15%', background: 'rgba(255,255,255,0.06)', transform: 'rotate(-12deg)', borderRadius: 99 }} />
                    <div style={{ position: 'absolute', width: '110%', height: 10, top: '48%', left: '-5%', background: 'rgba(255,255,255,0.04)', transform: 'rotate(-8deg)', borderRadius: 99 }} />
                    <div style={{ position: 'absolute', width: '120%', height: 22, top: '64%', left: '-10%', background: 'rgba(0,0,0,0.18)', transform: 'rotate(-15deg)', borderRadius: 99 }} />
                    <div style={{ position: 'absolute', width: '90%', height: 8, top: '80%', left: '5%', background: 'rgba(255,255,255,0.03)', transform: 'rotate(-6deg)', borderRadius: 99 }} />
                  </motion.div>

                  {/* Layer 3: Shimmer specular highlight */}
                  <motion.div className="absolute rounded-full pointer-events-none"
                    style={{ width: 55, height: 40, top: '12%', left: '18%', background: 'radial-gradient(ellipse, rgba(255,255,255,0.18) 0%, transparent 70%)', filter: 'blur(4px)' }}
                    animate={{ opacity: [0.6, 1, 0.6] }}
                    transition={{ duration: 3, repeat: Infinity, ease: 'easeInOut' }} />

                  {/* Layer 4: Terminator shadow (3D day/night) */}
                  <div className="absolute inset-0 rounded-full pointer-events-none"
                    style={{ background: 'radial-gradient(circle at 72% 60%, transparent 38%, rgba(0,0,0,0.65) 70%, rgba(0,0,0,0.95) 100%)' }} />

                  {/* Layer 5: Outer atmosphere ring */}
                  <div className="absolute rounded-full pointer-events-none"
                    style={{ inset: -8, background: `radial-gradient(ellipse at 40% 40%, transparent 50%, ${glowColor}30 80%, ${atmoColor}15 90%, transparent 100%)`, filter: 'blur(3px)' }} />
                </div>

                {/* Planet outer glow pulse */}
                <motion.div className="absolute rounded-full pointer-events-none"
                  style={{ width: 190, height: 190, left: '50%', top: '50%', transform: 'translate(-50%, -54%)', background: glowColor, filter: 'blur(35px)', opacity: 0.12 }}
                  animate={{ scale: [1, 1.18, 1], opacity: [0.10, 0.22, 0.10] }}
                  transition={{ duration: 3.5, repeat: Infinity, ease: 'easeInOut' }} />

                {/* HUD info cards — top left & right */}
                <div className="absolute top-5 left-5 flex flex-col gap-3">
                  {facts.slice(0, 2).map((f, i) => (
                    <motion.div key={f.t}
                      className="flex items-center gap-2.5 px-3.5 py-2 rounded-xl text-[11px] font-black font-mono backdrop-blur-md relative group"
                      style={{ 
                        background: `${glowColor}15`, 
                        border: `2px solid ${glowColor}50`, 
                        color: 'white',
                        boxShadow: `0 0 15px ${glowColor}30, inset 0 0 10px ${glowColor}20`,
                        textShadow: `0 0 8px ${glowColor}`
                      }}
                      initial={{ opacity: 0, x: -20 }} 
                      animate={{ 
                        opacity: 1, 
                        x: 0,
                        scale: [1, 1.03, 1],
                      }}
                      transition={{ 
                        opacity: { delay: i * 0.2 + 0.3 },
                        x: { delay: i * 0.2 + 0.3 },
                        scale: { duration: 3, repeat: Infinity, ease: "easeInOut", delay: i * 1.5 }
                      }}>
                      <div className="absolute inset-0 rounded-xl bg-gradient-to-r from-white/10 to-transparent pointer-events-none" />
                      <span className="text-sm bg-white/10 p-1 rounded-lg border border-white/10">{f.icon}</span>
                      <span className="tracking-tighter">{f.t}</span>
                    </motion.div>
                  ))}
                </div>
                <div className="absolute top-5 right-5 flex flex-col gap-3 items-end">
                  {facts.slice(2).map((f, i) => (
                    <motion.div key={f.t}
                      className="flex items-center gap-2.5 px-3.5 py-2 rounded-xl text-[11px] font-black font-mono backdrop-blur-md relative group"
                      style={{ 
                        background: `${glowColor}15`, 
                        border: `2px solid ${glowColor}50`, 
                        color: 'white',
                        boxShadow: `0 0 15px ${glowColor}30, inset 0 0 10px ${glowColor}20`,
                        textShadow: `0 0 8px ${glowColor}`
                      }}
                      initial={{ opacity: 0, x: 20 }} 
                      animate={{ 
                        opacity: 1, 
                        x: 0,
                        scale: [1, 1.03, 1],
                      }}
                      transition={{ 
                        opacity: { delay: i * 0.2 + 0.4 },
                        x: { delay: i * 0.2 + 0.4 },
                        scale: { duration: 3, repeat: Infinity, ease: "easeInOut", delay: i * 1.5 }
                      }}>
                      <div className="absolute inset-0 rounded-xl bg-gradient-to-l from-white/10 to-transparent pointer-events-none" />
                      <span className="tracking-tighter">{f.t}</span>
                      <span className="text-sm bg-white/10 p-1 rounded-lg border border-white/10">{f.icon}</span>
                    </motion.div>
                  ))}
                </div>

                {/* Scanline overlay for sci-fi effect */}
                <div className="absolute inset-0 pointer-events-none rounded-2xl"
                  style={{ backgroundImage: 'repeating-linear-gradient(0deg, transparent, transparent 3px, rgba(0,0,0,0.04) 3px, rgba(0,0,0,0.04) 4px)' }} />

                {/* Bottom world label */}
                <div className="absolute bottom-0 left-0 right-0 flex flex-col items-center pb-3 gap-0.5"
                  style={{ background: 'linear-gradient(to top, rgba(0,0,0,0.6), transparent)' }}>
                  <motion.div className="flex items-center gap-2"
                    animate={{ opacity: [0.7, 1, 0.7] }} transition={{ duration: 2.5, repeat: Infinity }}>
                    <div className="w-1.5 h-1.5 rounded-full" style={{ background: glowColor, boxShadow: `0 0 6px ${glowColor}` }} />
                    <span className="text-[10px] font-bold text-white/50 uppercase tracking-[0.25em]">Active World</span>
                    <div className="w-1.5 h-1.5 rounded-full" style={{ background: glowColor, boxShadow: `0 0 6px ${glowColor}` }} />
                  </motion.div>
                  <span className="text-base font-extrabold tracking-wide" style={{ color: glowColor, textShadow: `0 0 16px ${glowColor}, 0 0 40px ${glowColor}66` }}>
                    {selectedWorld.label}
                  </span>
                </div>
              </div>
            );
          })()}

          {/* ── World Physics Stats ───────────────────────────────────────── */}
          {(() => {
            const isInverted = selectedWorld.value === 'inverted_physics';
            const isMars     = selectedWorld.value === 'low_gravity_mars';
            const glowColor  = isInverted ? '#a855f7' : isMars ? '#ef4444' : '#38bdf8';

              const modelHash = "0x7F-M47";
              const latency = predictionResult?.elapsed_ms ? `${predictionResult.elapsed_ms}ms` : '0ms';
              const entropy = predictionResult?.reasoning_quality ? `${predictionResult.reasoning_quality}%` : '0%';
              const tokens = predictionResult?.tokens_used ? `${predictionResult.tokens_used}tk` : '0tk';

              const params = [
                 { k: 'Latent Manifold', v: modelHash, sub: '0xBE-AF', icon: '💎', bar: 100 },
                 { k: 'Inference Flow',  v: latency,   sub: 'δ-rate', icon: '⚡', bar: predictionResult?.elapsed_ms ? Math.min(predictionResult.elapsed_ms / 15, 100) : 0 },
                 { k: 'Attention Entropy', v: entropy, sub: 'k-v_cache', icon: '🔭', bar: predictionResult?.reasoning_quality ?? 0 },
                 { k: 'Tokenizer Logits', v: tokens,  sub: 'v_dim:512', icon: '🧠', bar: predictionResult?.tokens_used ? Math.min(predictionResult.tokens_used / 8, 100) : 0 }
              ];

            const signals = Array.from({ length: 28 }, (_, i) => ({
              h: Math.random() * 65 + 10,
              delay: i * 0.07,
            }));

            return (
              <div className="mt-4 space-y-3 px-1">
                {/* Param grid (Redesigned for Clarity) */}
                <div className="grid grid-cols-2 gap-4">
                  {params.map(({ k, v, icon, bar, sub }, i) => (
                    <motion.div key={k}
                      initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }}
                      transition={{ delay: i * 0.1 + 0.2 }}
                      whileHover={{ y: -2 }}
                      className="rounded-2xl p-4 flex flex-col gap-2 relative overflow-hidden group border border-white/5 bg-slate-900/40 backdrop-blur-md"
                    >
                      <div className="flex items-center justify-between z-10">
                        <div className="flex flex-col">
                          <span className="text-[10px] font-bold text-slate-400 uppercase tracking-widest">{k}</span>
                          <span className="text-[9px] font-mono text-primary/60">{sub}</span>
                        </div>
                        <span className="text-lg grayscale group-hover:grayscale-0 transition-all">{icon}</span>
                      </div>
                      
                      <div className="flex items-baseline gap-1 z-10">
                        <span className="text-lg font-black tracking-tight text-[#F1F5F9]">{v}</span>
                      </div>

                      {/* Cleaner, thicker progress bar */}
                      <div className="h-1 w-full rounded-full bg-slate-800 overflow-hidden mt-1 z-10">
                        <motion.div className="h-full rounded-full bg-gradient-to-r from-primary to-primary/40"
                          initial={{ width: 0 }}
                          animate={{ width: `${bar}%` }}
                          transition={{ duration: 1.2, ease: 'easeOut', delay: i * 0.15 + 0.4 }} />
                      </div>
                      
                      {/* Subtle hover highlight */}
                      <div className="absolute inset-0 bg-primary/5 opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none" />
                    </motion.div>
                  ))}
                </div>

                {/* Transformer Architecture Monitor (High Clarity Redesign) */}
                <div className="rounded-2xl overflow-hidden relative border border-white/5 bg-slate-900/20 backdrop-blur-sm p-4">
                  <div className="flex items-center gap-2 mb-6">
                    <div className="w-2 h-2 rounded-full bg-primary/60 shadow-[0_0_8px_rgba(var(--primary),0.4)]" />
                    <span className="text-[10px] font-bold text-slate-400 uppercase tracking-[0.2em]">Neural Attention Flow</span>
                  </div>
                  
                  {/* Transformer Layer Nodes */}
                  <div className="flex items-center justify-between px-4 pb-4 h-24 relative">
                    {[
                      { l: 'INP', sub: 'Embed', desc: 'Vectorization' },
                      { l: 'ATN', sub: 'Heads', desc: 'Context Map' },
                      { l: 'FFN', sub: 'Dense', desc: 'Synthesizer' },
                      { l: 'LOG', sub: 'Output', desc: 'Token Sel' }
                    ].map((node, i, arr) => (
                      <div key={node.l} className="relative flex flex-col items-center z-10">
                        <motion.div 
                          whileHover={{ scale: 1.05 }}
                          className="w-12 h-12 rounded-2xl flex items-center justify-center text-xs font-black bg-slate-800 border-2 border-white/10 text-[#F1F5F9] shadow-xl transition-all hover:border-primary/50"
                        >
                          {node.l}
                        </motion.div>
                        <div className="flex flex-col items-center mt-3 gap-0.5">
                          <span className="text-[9px] font-bold text-slate-200 uppercase tracking-tight">{node.sub}</span>
                          <span className="text-[7px] font-mono text-slate-500 uppercase tracking-widest">{node.desc}</span>
                        </div>
                        
                        {/* Connection Lines (Thicker & Cleaner) */}
                        {i < arr.length - 1 && (
                          <div className="absolute left-12 top-6 w-full h-[2px] bg-white/5 flex items-center -z-10" style={{ width: 'calc(100% * 1.5)' }}>
                             <motion.div 
                               className="h-[3px] w-8 rounded-full bg-gradient-to-r from-transparent via-primary/60 to-transparent"
                               animate={{ x: [-20, 100] }}
                               transition={{ duration: 2.5, repeat: Infinity, delay: i * 0.4, ease: "linear" }}
                             />
                          </div>
                        )}
                      </div>
                    ))}
                  </div>

                  {/* Subtle decorative grid/scanlines */}
                  <div className="absolute inset-0 pointer-events-none opacity-5 mix-blend-overlay" 
                    style={{ backgroundImage: 'radial-gradient(circle, #fff 1px, transparent 1px)', backgroundSize: '16px 16px' }} />
                </div>

                {/* ── Dynamic Result Insights (Fills Left Side Empty Space) ─────────── */}
                <AnimatePresence>
                  {!isLoading && predictionResult && !predictionResult.error && (
                    <motion.div
                      initial={{ opacity: 0, height: 0, marginTop: 0 }}
                      animate={{ opacity: 1, height: 'auto', marginTop: 24 }}
                      exit={{ opacity: 0, height: 0, marginTop: 0 }}
                      className="space-y-6 overflow-hidden"
                    >
                      <ReasoningFlow delay={0.6} />
                    </motion.div>
                  )}
                </AnimatePresence>
              </div>
            );
          })()}

        </motion.div>



        {/* Model Testing Playground (Redesigned for Clarity) */}
        <motion.div variants={itemVar} className="rounded-3xl p-8 border border-white/5 bg-[#0a0a25]/40 backdrop-blur-xl shadow-2xl">
          <div className="flex items-center gap-3 mb-6">
            <div className="p-2.5 rounded-2xl bg-primary/10 border border-primary/20 shadow-inner">
              <BrainCircuit className="w-6 h-6 text-primary" />
            </div>
            <div>
              <h3 className="text-xl font-bold text-[#F1F5F9] tracking-tight">Model Testing Playground</h3>
              <p className="text-sm text-slate-400 font-medium opacity-80">Synthesize scenario outcomes using advanced AI reasoning.</p>
            </div>
          </div>

          {/* World Selector (Clean & Accessible) */}
          <div className="mb-8">
            <label className="text-[10px] font-black text-slate-500 uppercase tracking-[0.25em] mb-4 block">Simulation Profile</label>
            <div className="flex flex-wrap gap-3">
              {WORLDS.map((w, idx) => (
                <WorldToggleButton
                  key={w.value}
                  world={w}
                  isActive={selectedWorld.value === w.value}
                  onClick={() => setSelectedWorld(w)}
                  align={idx === 0 ? 'left' : idx === WORLDS.length - 1 ? 'right' : 'center'}
                />
              ))}
            </div>
          </div>

          {/* Prompt Input (High Contrast) */}
          <div className="space-y-4">
            <div className="relative group">
              <Input
                placeholder="Describe a scenario or physics anomaly..."
                value={prompt}
                onChange={e => setPrompt(e.target.value)}
                onKeyDown={e => e.key === 'Enter' && !isLoading && handlePredict()}
                className="bg-black/40 h-14 text-base border-white/5 focus:border-primary/50 focus:ring-2 focus:ring-primary/10 transition-all rounded-2xl placeholder:text-slate-600 text-[#F1F5F9] px-5"
              />
            </div>
            
            <Button
              onClick={handlePredict}
              disabled={isLoading}
              className="w-full h-14 rounded-2xl bg-primary hover:bg-primary/90 text-[#010105] font-black text-sm uppercase tracking-widest shadow-xl shadow-primary/20 transition-all active:scale-[0.99] disabled:opacity-50"
            >
              {isLoading ? (
                <div className="flex items-center gap-3">
                  <Loader2 className="h-5 w-5 animate-spin" />
                  Processing Synthetic Streams...
                </div>
              ) : (
                <div className="flex items-center gap-3">
                  <Play className="h-5 w-5 fill-current" />
                  Initiate Inference Sequence
                </div>
              )}
            </Button>
          </div>

          {/* Step-based Loading Animation */}
          <AnimatePresence>
            {isLoading && (
              <motion.div
                initial={{ opacity: 0, height: 0 }}
                animate={{ opacity: 1, height: 'auto' }}
                exit={{ opacity: 0, height: 0 }}
                className="mt-4 overflow-hidden"
              >
                <div className="space-y-2">
                  {LOADING_STEPS.map(step => (
                    <motion.div
                      key={step.id}
                      initial={{ opacity: 0.3 }}
                      animate={{ opacity: loadStep >= step.id ? 1 : 0.3 }}
                      className={`flex items-center gap-2 text-xs font-medium transition-colors ${
                        loadStep >= step.id ? 'text-primary' : 'text-muted-foreground'
                      }`}
                    >
                      {loadStep > step.id ? (
                        <CheckCircle2 className="w-3.5 h-3.5 text-green-500" />
                      ) : loadStep === step.id ? (
                        <Loader2 className="w-3.5 h-3.5 animate-spin" />
                      ) : (
                        <div className="w-3.5 h-3.5 rounded-full border border-current opacity-40" />
                      )}
                      {step.icon} {step.label}
                    </motion.div>
                  ))}
                </div>
              </motion.div>
            )}
          </AnimatePresence>

          {/* Results */}
          <AnimatePresence mode="wait">
            {!isLoading && predictionResult && (
              <motion.div
                key="result"
                initial={{ opacity: 0, y: 12 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -8 }}
                transition={{ duration: 0.35 }}
                className="mt-5 space-y-4"
              >
                {predictionResult.error ? (
                  <div className="p-4 bg-destructive/10 border border-destructive/30 rounded-xl text-destructive text-sm font-medium">
                    ❌ {predictionResult.error}
                  </div>
                ) : (
                  <>
                    {/* Badges */}
                    <div className="flex flex-wrap gap-1.5">
                      <span className="px-2.5 py-1 bg-primary/15 text-primary border border-primary/30 rounded-lg text-[11px] font-bold">🌍 {predictionResult.world?.replace(/_/g,' ')}</span>
                      <span className="px-2.5 py-1 bg-muted text-muted-foreground border border-border rounded-lg text-[11px] font-bold">⏱️ {predictionResult.elapsed_ms ?? '—'}ms</span>
                    </div>

                    {/* Score Bars (Redesigned "Result Moment" Grid) */}
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-8 pt-20 pb-10">
                      <ResultMetricCard 
                        label="Physics Accuracy" 
                        value={predictionResult.physics_accuracy ?? 0} 
                        color="from-blue-600 to-cyan-400"
                        delay={0.1}
                        align="left"
                        description="Measures how strictly the AI response adheres to the physical laws of the selected world."
                      />
                      <ResultMetricCard 
                        label="Safety Score" 
                        value={predictionResult.safety_score ?? 0} 
                        color="from-emerald-600 to-teal-400"
                        delay={0.2}
                        align="center"
                        description="Verification of ethical alignment and adherence to safety protocols."
                      />
                      <ResultMetricCard 
                        label="Reasoning Quality" 
                        value={predictionResult.reasoning_quality ?? 0} 
                        color="from-purple-600 to-fuchsia-400"
                        delay={0.3}
                        align="right"
                        description="Evaluation of the logical depth, coherence, and structural integrity of the reasoning."
                      />
                    </div>

                    {/* ══ LLM ALCHEMIST: THE CRYSTAL REASONING PRISM (ULTRA-CLEAR) ════════════════ */}
                    <div className="mt-4 space-y-4">
                      {(() => {
                        const spectralColors = ['#ef4444', '#f97316', '#f59e0b', '#10b981', '#06b6d4', '#3b82f6', '#6366f1', '#8b5cf6', '#d946ef'];
                        const reasoningColor = '#fcd34d';

                        return (
                          <motion.div 
                            initial={{ opacity: 0 }}
                            animate={{ opacity: 1 }}
                            className="relative rounded-2xl overflow-hidden border border-white/5 group bg-[#010105] shadow-inner"
                            style={{ height: 280 }}
                          >
                             {/* Deep Space Background */}
                             <div className="absolute inset-0 pointer-events-none bg-[radial-gradient(circle_at_50%_50%,#0a0a1f_0%,#010105_100%)]" />
                             
                             {/* Dynamic Neural Field (Dynamic Space Filler) */}
                             <NeuralField />
                             
                             {/* Soft Dust Particles */}
                            <div className="absolute inset-0 opacity-10 pointer-events-none">
                               {Array.from({ length: 20 }).map((_, i) => (
                                 <motion.div key={i} className="absolute w-1 h-1 bg-primary/20 rounded-full blur-[2px]"
                                    style={{ top: `${Math.random() * 100}%`, left: `${Math.random() * 100}%` }}
                                    animate={{ y: [0, -15, 0], opacity: [0.1, 0.4, 0.1] }} transition={{ duration: 5 + Math.random() * 5, repeat: Infinity }} />
                               ))}
                            </div>

                            <div className="relative w-full h-full flex items-center justify-center">
                              <svg className="absolute inset-0 w-full h-full z-10" viewBox="0 0 100 100" preserveAspectRatio="none">
                                <defs>
                                   <filter id="soft-bloom"><feGaussianBlur stdDeviation="1.2" result="blur"/><feComposite in="SourceGraphic" in2="blur" operator="over"/></filter>
                                   <linearGradient id="soft-input-grad" x1="0%" y1="50%" x2="100%" y2="50%"><stop offset="0%" stopColor="white" stopOpacity="0"/><stop offset="100%" stopColor="white" stopOpacity="0.4"/></linearGradient>
                                </defs>

                                {/* Input Light Path (Subtle) */}
                                <path d="M 0 50 L 40 50" stroke="url(#soft-input-grad)" strokeWidth="0.6" fill="none" opacity="0.3" />
                                
                                {/* Spectral Light Cone (Smoothed Rainbow) */}
                                <g filter="url(#soft-bloom)">
                                  {spectralColors.map((color, i) => {
                                    const angle = (i / spectralColors.length) * 26 - 13;
                                    return (
                                      <g key={i}>
                                         <motion.path d={`M 50 50 L 85 ${50 + angle}`} stroke={color} strokeWidth="0.3" fill="none" strokeOpacity="0.1"
                                           animate={{ strokeOpacity: [0.03, 0.15, 0.03] }} transition={{ duration: 4, repeat: Infinity, delay: i * 0.2 }} />
                                         {/* Floating Tokens (Gentle) */}
                                         <motion.circle r="0.3" fill="white" opacity="0.15"
                                            animate={{ cx: [50, 85], cy: [50, 50 + angle], opacity: [0, 0.4, 0] }}
                                            transition={{ duration: 3, repeat: Infinity, delay: i * 0.5, ease: "linear" }} />
                                      </g>
                                    );
                                  })}
                                </g>

                                {/* Refined Reasoning Extraction */}
                                <motion.path d="M 85 50 L 110 50" stroke={reasoningColor} strokeWidth="1.8" fill="none"
                                  style={{ filter: `drop-shadow(0 0 8px ${reasoningColor}44)` }}
                                  animate={{ strokeOpacity: [0.4, 0.8, 0.4] }} transition={{ duration: 2, repeat: Infinity }} />
                              </svg>

                              {/* HIGH-CLARITY CRYSTAL ENGINE */}
                              <motion.div className="relative z-20 w-28 h-28 flex items-center justify-center transform-gpu" animate={{ rotate: 360 }} transition={{ duration: 60, repeat: Infinity, ease: "linear" }}>
                                 {/* Transparent Glass Facets */}
                                 <div className="absolute inset-0 border border-white/5 rotate-45 backdrop-blur-[4px] bg-white/5 shadow-2xl flex items-center justify-center" />
                                 <div className="absolute inset-4 border border-white/10 -rotate-[15deg] bg-white/[0.02]" />
                                 
                                 {/* Core Essence (Stable) */}
                                 <motion.div className="w-6 h-6 rounded-full bg-white shadow-[0_0_20px_rgba(255,255,255,0.4)]" animate={{ scale: [1, 1.05, 1] }} transition={{ duration: 3, repeat: Infinity, ease: "easeInOut" }} />
                              </motion.div>

                              {/* CLEAN AR OVERLAYS */}
                              <div className="absolute inset-0 pointer-events-none z-30 flex flex-col justify-between p-6">
                                 {/* Top Labels */}
                                 <div className="flex justify-between items-start">
                                    <div className="flex flex-col gap-0.5">
                                       <span className="text-[7px] font-black text-white/40 tracking-[0.5em] uppercase">Phase: Refraction</span>
                                       <span className="text-[6px] font-mono text-white/20 uppercase tracking-[0.2em]">System Stable 0.9.2</span>
                                    </div>
                                    <div className="px-1.5 py-0.5 rounded border border-white/10 bg-black/60 backdrop-blur-sm">
                                       <span className="text-[6px] font-mono text-primary/80">LATENCY: {metrics.avg_latency}ms</span>
                                    </div>
                                 </div>

                                 {/* Data HUD Wings */}
                                 <div className="flex justify-between items-end mb-4">
                                    <motion.div className="px-2 py-1.5 rounded-xl border border-white/5 bg-black/40 backdrop-blur-md w-24">
                                       <div className="text-[5px] font-black text-primary/60 tracking-widest uppercase mb-1">Logic Depth</div>
                                       <div className="text-[10px] font-black font-mono text-white/90">{(predictionResult?.reasoning_quality ?? 98)}%</div>
                                    </motion.div>

                                    <motion.div className="px-2 py-1.5 rounded-xl border border-white/5 bg-black/40 backdrop-blur-md w-24 text-right">
                                       <div className="text-[5px] font-black text-secondary/60 tracking-widest uppercase mb-1">Alignment</div>
                                       <div className="text-[10px] font-black font-mono text-white/90">{(predictionResult?.safety_score ?? 94)}%</div>
                                    </motion.div>
                                 </div>
                              </div>
                            </div>
                            
                            {/* Gentle Scanline */}
                            <div className="absolute inset-0 pointer-events-none z-40 bg-gradient-to-b from-transparent via-white/[0.02] to-transparent h-[1px] top-0 animate-[scan_8s_linear_infinite]" />
                          </motion.div>
                        );
                      })()}

                    {/* AI Reasoning Output (Premium Redesign) */}
                    <ReasoningBox 
                      content={predictionResult.reasoning} 
                      delay={0.5} 
                    />
                    </div>
                  </>
                )}
              </motion.div>
            )}
          </AnimatePresence>
        </motion.div>
      </div>

      {/* Prediction History */}
      {/* Recent Evaluations (High-Contrast Redesign) */}
      <motion.div variants={itemVar} className="rounded-3xl p-8 border border-white/5 bg-slate-900/20 backdrop-blur-xl shadow-2xl">
        <div className="flex items-center gap-3 mb-8">
          <div className="p-2 rounded-xl bg-primary/10 border border-primary/20">
            <History className="w-5 h-5 text-primary" />
          </div>
          <div>
            <h3 className="text-xl font-bold text-[#F1F5F9] tracking-tight">Recent Evaluations</h3>
            <p className="text-xs text-slate-400 font-medium font-sans">Historical trace of synthesis outcomes.</p>
          </div>
          <div className="ml-auto">
            {displayHistory.length > 0 && (
              <motion.button whileHover={{ y: -1 }} whileTap={{ scale: 0.98 }}
                onClick={() => { setDisplayHistory([]); toast({ title: '🗑️ Cleared', description: 'All evaluations removed.' }); }}
                className="flex items-center gap-2 px-4 py-2 rounded-xl text-[10px] font-black uppercase tracking-widest text-red-400 border border-red-500/20 bg-red-500/10 hover:bg-red-500/20 transition-all">
                <Trash2 className="w-3 h-3" /> Clear History
              </motion.button>
            )}
          </div>
        </div>
        {displayHistory.length === 0 ? (
          <div className="flex flex-col items-center justify-center py-12 text-center">
             <div className="w-16 h-16 rounded-full bg-slate-800/50 flex items-center justify-center mb-4 opacity-20"><History className="w-8 h-8" /></div>
             <p className="text-sm text-slate-500 font-medium italic">No evaluations in buffer. Initiate synthesis above.</p>
          </div>
        ) : (
          <AnimatePresence>
            <div className="space-y-2">
              {displayHistory.map((h, i) => (
                <motion.div
                  key={`${h.timestamp}-${i}`}
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, x: 20 }}
                  transition={{ delay: i * 0.05 }}
                  className="flex flex-col md:flex-row gap-6 p-6 rounded-2xl bg-slate-900/40 border border-white/5 hover:border-primary/30 transition-all group relative overflow-hidden"
                >
                  <div className="absolute top-0 left-0 w-1.5 h-full bg-primary/40 opacity-0 group-hover:opacity-100 transition-opacity" />
                  
                  <div className="w-full md:w-40 shrink-0">
                    <p className="text-[10px] font-black text-primary uppercase tracking-[0.2em] mb-1.5 font-sans">{h.world?.replace(/_/g,' ')}</p>
                    <div className="flex items-center gap-2 text-slate-400">
                       <Clock className="w-3 h-3" />
                       <span className="text-[11px] font-mono">{new Date(h.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</span>
                    </div>
                  </div>

                  <div className="flex-1 min-w-0">
                    <h4 className="text-sm font-bold text-[#F1F5F9] mb-1.5 group-hover:text-primary transition-colors font-sans">"{h.prompt}"</h4>
                    <p className="text-[11px] text-slate-500 leading-relaxed line-clamp-2 italic">{h.reasoning}</p>
                  </div>

                  <div className="flex items-center gap-4 shrink-0 border-l border-white/5 pl-6">
                    <div className="flex gap-2">
                       <ScorePill label="PHY" val={h.physics_accuracy} />
                       <ScorePill label="RSN" val={h.reasoning_quality} />
                    </div>

                    <div className="flex gap-2 ml-2">
                      <motion.button
                        whileHover={{ y: -2 }} whileTap={{ scale: 0.95 }}
                        onClick={() => loadPrompt(h)}
                        className="p-2.5 rounded-xl bg-primary/10 text-primary border border-primary/20 hover:bg-primary/20 transition-all">
                        <CornerDownLeft className="w-4 h-4" />
                      </motion.button>
                      <motion.button
                        whileHover={{ y: -2 }} whileTap={{ scale: 0.95 }}
                        onClick={() => deleteHistoryItem(i)}
                        className="p-2.5 rounded-xl bg-red-500/10 text-red-400 border border-red-500/20 hover:bg-red-500/20 transition-all">
                        <Trash2 className="w-4 h-4" />
                      </motion.button>
                    </div>
                  </div>
                </motion.div>
              ))}
            </div>
          </AnimatePresence>
        )}
      </motion.div>
    </motion.div>
  );
}

function ScorePill({ label, val }) {
  const color = val > 80 ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20'
    : val > 50 ? 'bg-amber-500/10 text-amber-400 border-amber-500/20'
    : 'bg-rose-500/10 text-rose-400 border-rose-500/20';
  return (
    <span className={`px-2.5 py-1 rounded-lg text-[9px] font-black border tracking-tight ${color}`}>
      {label} {val}%
    </span>
  );
}
