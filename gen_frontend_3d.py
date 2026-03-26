import os

files = {
    "frontend/package.json": """{
  "name": "frontend",
  "private": true,
  "version": "0.0.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "lint": "eslint . --ext js,jsx --report-unused-disable-directives --max-warnings 0",
    "preview": "vite preview"
  },
  "dependencies": {
    "@emotion/react": "^11.11.4",
    "@emotion/styled": "^11.11.0",
    "@mui/icons-material": "^5.15.11",
    "@mui/material": "^5.15.11",
    "chart.js": "^4.4.2",
    "react": "^18.2.0",
    "react-chartjs-2": "^5.2.0",
    "react-dom": "^18.2.0",
    "three": "^0.160.0",
    "@react-three/fiber": "^8.15.12",
    "@react-three/drei": "^9.96.1",
    "framer-motion": "^11.0.8"
  },
  "devDependencies": {
    "@types/react": "^18.2.66",
    "@types/react-dom": "^18.2.22",
    "@vitejs/plugin-react": "^4.2.1",
    "eslint": "^8.57.0",
    "eslint-plugin-react": "^7.34.1",
    "eslint-plugin-react-hooks": "^4.6.0",
    "eslint-plugin-react-refresh": "^0.4.6",
    "vite": "^5.2.0"
  }
}
""",

    "frontend/src/index.css": """
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&display=swap');

html, body, #root {
  margin: 0;
  padding: 0;
  width: 100vw;
  height: 100vh;
  overflow: hidden;
  font-family: 'Outfit', sans-serif;
  background-color: #0b0f19;
  color: #fff;
}

.glass-panel {
  background: rgba(15, 23, 42, 0.45);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 16px;
  box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3);
}

/* Custom scrollbar */
::-webkit-scrollbar {
  width: 6px;
}
::-webkit-scrollbar-track {
  background: rgba(0, 0, 0, 0.2);
}
::-webkit-scrollbar-thumb {
  background: rgba(255, 255, 255, 0.2);
  border-radius: 10px;
}
""",
    
    "frontend/src/main.jsx": """import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App.jsx'
import './index.css'
import { ThemeProvider, createTheme } from '@mui/material/styles';
import { CssBaseline } from '@mui/material';

const theme = createTheme({
  palette: {
    mode: 'dark',
    primary: {
      main: '#00f2fe',
    },
    secondary: {
      main: '#4facfe',
    },
    background: {
      default: 'transparent',
      paper: 'transparent'
    }
  },
  typography: {
    fontFamily: 'Outfit, sans-serif',
  },
  components: {
    MuiPaper: {
      styleOverrides: {
        root: {
          backgroundImage: 'none'
        }
      }
    }
  }
});

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <App />
    </ThemeProvider>
  </React.StrictMode>,
)
""",

    "frontend/src/App.jsx": """import React, { useState } from 'react';
import { Box, Typography } from '@mui/material';
import Controls from './components/Controls';
import GridVisualizer3D from './components/GridVisualizer3D';
import Dashboard from './components/Dashboard';

function App() {
  const [metrics, setMetrics] = useState(null);
  const [runSignal, setRunSignal] = useState(0);
  const [clearSignal, setClearSignal] = useState(0);
  const [config, setConfig] = useState({ algorithm: 'AStar', rows: 20, cols: 20 });
  
  // App-level state for obstacles ensures React renders the overlays correctly alongside 3D
  const [isDashboardOpen, setIsDashboardOpen] = useState(false);

  return (
    <Box sx={{ width: '100vw', height: '100vh', position: 'relative' }}>
      
      {/* 3D Background / Engine Layer */}
      <Box sx={{ position: 'absolute', top: 0, left: 0, width: '100%', height: '100%', zIndex: 0 }}>
        <GridVisualizer3D 
            config={config} 
            runSignal={runSignal} 
            clearSignal={clearSignal}
            onMetricsUpdate={(m) => {
              setMetrics(m);
              setIsDashboardOpen(true);
            }} 
        />
      </Box>

      {/* Floating Header */}
      <Box sx={{ position: 'absolute', top: 30, left: '50%', transform: 'translateX(-50%)', zIndex: 10, textAlign: 'center' }}>
        <Typography variant="h3" fontWeight="800" sx={{
          background: '-webkit-linear-gradient(45deg, #00f2fe 30%, #4facfe 90%)',
          WebkitBackgroundClip: 'text',
          WebkitTextFillColor: 'transparent',
          textShadow: '0px 4px 20px rgba(0, 242, 254, 0.4)'
        }}>
          AI Adaptive Core
        </Typography>
        <Typography variant="subtitle1" color="rgba(255,255,255,0.7)" letterSpacing={2}>
          RESEARCH-GRADE PATHFINDING ENGINE
        </Typography>
      </Box>

      {/* Floating Controls Left */}
      <Box className="glass-panel" sx={{ position: 'absolute', top: '50%', left: 40, transform: 'translateY(-50%)', zIndex: 10, width: 340, p: 4 }}>
        <Controls 
           config={config} 
           setConfig={setConfig} 
           onRun={() => setRunSignal(prev => prev + 1)}
           onClear={() => {
              setClearSignal(prev => prev + 1);
              setIsDashboardOpen(false);
           }}
           onToggleDash={() => setIsDashboardOpen(!isDashboardOpen)}
        />
      </Box>

      {/* Floating Dashboard Right */}
      <Box className="glass-panel" sx={{ 
          position: 'absolute', 
          top: '50%', 
          right: isDashboardOpen ? 40 : -500, 
          transform: 'translateY(-50%)', 
          zIndex: 10, 
          width: 450, 
          maxHeight: '80vh',
          overflowY: 'auto',
          p: 3,
          transition: 'right 0.5s cubic-bezier(0.16, 1, 0.3, 1)'
      }}>
         <Dashboard currentMetrics={metrics} />
      </Box>
      
      {/* Tip Bubble */}
      <Box sx={{ position: 'absolute', bottom: 30, left: '50%', transform: 'translateX(-50%)', zIndex: 10, 
          background: 'rgba(0,0,0,0.6)', px: 3, py: 1, borderRadius: 5, border: '1px solid rgba(255,255,255,0.1)' }}>
        <Typography variant="body2" color="rgba(255,255,255,0.8)">
          Left-click grid blocks to place obstacles. Scroll to Zoom, Right-click to Pan, Left-drag area outside grid to Rotate.
        </Typography>
      </Box>

    </Box>
  );
}

export default App;
""",

    "frontend/src/components/Controls.jsx": """import React from 'react';
import { Button, FormControl, InputLabel, Select, MenuItem, Box, Typography, Divider } from '@mui/material';

const Controls = ({ config, setConfig, onRun, onClear, onToggleDash }) => {
  return (
    <Box display="flex" flexDirection="column" gap={3}>
      <Typography variant="h5" fontWeight="600" color="primary">Configuration</Typography>
      <Divider sx={{ borderColor: 'rgba(255,255,255,0.1)' }} />
      
      <FormControl fullWidth variant="outlined">
        <InputLabel sx={{ color: 'rgba(255,255,255,0.7)' }}>Algorithm Engine</InputLabel>
        <Select
          value={config.algorithm}
          label="Algorithm Engine"
          onChange={e => setConfig({ ...config, algorithm: e.target.value })}
          sx={{ color: 'white', '.MuiOutlinedInput-notchedOutline': { borderColor: 'rgba(255,255,255,0.2)' } }}
        >
          <MenuItem value="AStar">A* (Standard Heuristic)</MenuItem>
          <MenuItem value="Dijkstra">Dijkstra's Approach</MenuItem>
          <MenuItem value="WeightedAdaptiveAStar">Weighted Adaptive A* (RL)</MenuItem>
          <MenuItem value="MultiAgent">Multi-Agent Sequential</MenuItem>
        </Select>
      </FormControl>

      <Box display="flex" flexDirection="column" gap={2} mt={2}>
        <Button variant="contained" 
            sx={{ background: 'linear-gradient(45deg, #00f2fe, #4facfe)', color: '#000', fontWeight: 'bold', py: 1.5 }}
            fullWidth onClick={onRun}>
          Execute Simulation
        </Button>
        <Button variant="outlined" color="inherit" fullWidth onClick={onClear} 
            sx={{ borderColor: 'rgba(255,255,255,0.3)', py: 1.5 }}>
          Clear Environment
        </Button>
        <Button variant="text" color="primary" fullWidth onClick={onToggleDash}>
          Toggle Analytics Dashboard
        </Button>
      </Box>
    </Box>
  );
};

export default Controls;
""",

    "frontend/src/components/GridVisualizer3D.jsx": """import React, { useState, useEffect } from 'react';
import { Canvas } from '@react-three/fiber';
import { OrbitControls, Environment, Grid, Html } from '@react-three/drei';
import * as THREE from 'three';
import { runPathfinding } from '../services/api';

const BoxBlock = ({ position, type, onClick }) => {
  // Types: empty, obstacle, start, end, explored, path
  let color = '#1e293b'; 
  let opacity = 0.5;
  let emissive = '#000000';
  let emissiveIntensity = 0;
  let height = 0.2;

  if (type === 'obstacle') {
    color = '#0f172a';
    opacity = 1.0;
    height = 1.2;
  } else if (type === 'start') {
    color = '#4ade80'; // Neon green
    opacity = 1.0;
    emissive = '#4ade80';
    emissiveIntensity = 2;
    height = 0.8;
  } else if (type === 'end') {
    color = '#f43f5e'; // Neon red
    opacity = 1.0;
    emissive = '#f43f5e';
    emissiveIntensity = 2;
    height = 0.8;
  } else if (type === 'explored') {
    color = '#00f2fe';
    opacity = 0.8;
    emissive = '#0284c7';
    emissiveIntensity = 1.5;
    height = 0.3;
  } else if (type === 'path') {
    color = '#fde047'; // Gold
    opacity = 1.0;
    emissive = '#eab308';
    emissiveIntensity = 2.5;
    height = 0.5;
  }

  return (
    <mesh position={[position[0], height / 2, position[1]]} onClick={onClick}>
      <boxGeometry args={[0.9, height, 0.9]} />
      <meshStandardMaterial 
        color={color} 
        transparent 
        opacity={opacity} 
        roughness={0.2} 
        metalness={0.8}
        emissive={emissive}
        emissiveIntensity={emissiveIntensity}
      />
    </mesh>
  );
};

const GridVisualizer3D = ({ config, runSignal, clearSignal, onMetricsUpdate }) => {
  // 3D coordinates system: Map 2D rows cols to 3D Plane X, Z
  const [startNode, setStartNode] = useState([2, 5]);
  const [endNode, setEndNode] = useState([18, 15]);
  const [obstacles, setObstacles] = useState([]);
  
  // Animation states
  const [exploredAnims, setExploredAnims] = useState([]);
  const [pathAnims, setPathAnims] = useState([]);
  const [isAnimating, setIsAnimating] = useState(false);

  // Clear events
  useEffect(() => {
    setObstacles([]);
    setExploredAnims([]);
    setPathAnims([]);
  }, [clearSignal]);

  // Run events
  useEffect(() => {
    if (runSignal === 0) return;
    
    const execute = async () => {
       setIsAnimating(true);
       setExploredAnims([]);
       setPathAnims([]);

       try {
         const payload = {
           rows: config.rows,
           cols: config.cols,
           start: startNode,
           end: endNode,
           obstacles: obstacles,
           algorithm: config.algorithm,
           multiAgents: [[startNode[0], startNode[1], endNode[0], endNode[1]]] // basic default
         };
         
         const response = await runPathfinding(payload);
         if (response && response.metrics) {
            onMetricsUpdate(response.metrics);
            animateSequence(response.exploredNodes || [], response.path || []);
         }
       } catch (err) {
         console.error('API Error', err);
         setIsAnimating(false);
       }
    };
    execute();
  }, [runSignal]);

  const animateSequence = (explored, path) => {
    let index = 0;
    const interval = setInterval(() => {
      if (index < explored.length) {
        setExploredAnims(prev => [...prev, explored[index]]);
        index++;
      } else {
        clearInterval(interval);
        // Start Path animation after a pause
        setTimeout(() => {
          setPathAnims(path);
          setIsAnimating(false);
        }, 500);
      }
    }, 10); // Super fast animation for 3D wow effect
  };

  const toggleObstacle = (r, c) => {
    if (isAnimating) return;
    const isStart = (r === startNode[0] && c === startNode[1]);
    const isEnd = (r === endNode[0] && c === endNode[1]);
    if (isStart || isEnd) return;

    setObstacles(prev => {
        const exists = prev.some(obs => obs[0] === r && obs[1] === c);
        if (exists) {
            return prev.filter(obs => obs[0] !== r || obs[1] !== c);
        } else {
            return [...prev, [r, c]];
        }
    });
  };

  // Build grid components
  const blocks = [];
  const offsetX = -config.rows / 2;
  const offsetZ = -config.cols / 2;

  for (let r = 0; r < config.rows; r++) {
    for (let c = 0; c < config.cols; c++) {
        let type = 'empty';
        if (r === startNode[0] && c === startNode[1]) type = 'start';
        else if (r === endNode[0] && c === endNode[1]) type = 'end';
        else if (pathAnims.some(p => p[0] === r && p[1] === c)) type = 'path';
        else if (exploredAnims.some(e => e[0] === r && e[1] === c)) type = 'explored';
        else if (obstacles.some(o => o[0] === r && o[1] === c)) type = 'obstacle';

        blocks.push(
            <BoxBlock 
                key={`${r}-${c}`} 
                position={[r + offsetX, c + offsetZ]} 
                type={type} 
                onClick={(e) => {
                    e.stopPropagation();
                    toggleObstacle(r, c);
                }}
            />
        );
    }
  }

  return (
    <Canvas camera={{ position: [25, 20, 25], fov: 45 }}>
      <ambientLight intensity={0.5} />
      <directionalLight position={[10, 20, 5]} intensity={1.5} />
      <pointLight position={[0, -10, 0]} intensity={3} color="#00f2fe" />
      
      {/* 3D Grid helper */}
      <Grid infiniteGrid fadeDistance={50} cellColor="#334155" sectionColor="#475569" position={[0, -0.1, 0]} />
      
      <group>
         {blocks}
      </group>
      
      <OrbitControls 
         makeDefault 
         minDistance={10} 
         maxDistance={60} 
         maxPolarAngle={Math.PI / 2 - 0.1} // Prevent going below ground
      />
    </Canvas>
  );
};

export default GridVisualizer3D;
""",

    "frontend/src/components/Dashboard.jsx": """import React, { useEffect, useState } from 'react';
import { Box, Typography, Divider, Grid } from '@mui/material';
import { fetchMetrics } from '../services/api';
import { Bar, Line, Doughnut } from 'react-chartjs-2';
import 'chart.js/auto';

const Dashboard = ({ currentMetrics }) => {
  const [history, setHistory] = useState([]);

  useEffect(() => {
    const loadMetrics = async () => {
      try {
        const data = await fetchMetrics();
        setHistory(data);
      } catch (err) {
         console.warn("API not ready yet for metrics history");
      }
    };
    loadMetrics();
  }, [currentMetrics]);

  const labels = history.map((_, i) => `R${i+1}`);
  
  const chartOptions = {
    responsive: true,
    plugins: { legend: { labels: { color: '#fff' } } },
    scales: {
      x: { ticks: { color: 'rgba(255,255,255,0.7)' }, grid: { color: 'rgba(255,255,255,0.1)' } },
      y: { ticks: { color: 'rgba(255,255,255,0.7)' }, grid: { color: 'rgba(255,255,255,0.1)' } }
    }
  };

  const exeTimeData = {
    labels,
    datasets: [{
      label: 'Execution Time (ms)',
      data: history.map(m => m.executionTimeMs),
      backgroundColor: 'rgba(0, 242, 254, 0.6)',
      borderColor: '#00f2fe',
      borderWidth: 1
    }]
  };

  const nodesExploredData = {
    labels,
    datasets: [{
      label: 'Nodes Touched',
      data: history.map(m => m.nodesExplored),
      borderColor: '#f43f5e',
      backgroundColor: 'rgba(244, 63, 94, 0.1)',
      fill: true,
      tension: 0.4
    }]
  };

  return (
    <Box>
      <Typography variant="h5" fontWeight="600" color="primary" gutterBottom>
        Analytics Sandbox
      </Typography>
      <Typography variant="body2" color="rgba(255,255,255,0.6)" mb={2}>
        Live progression tracking from Spring Boot Core metrics API.
      </Typography>
      <Divider sx={{ borderColor: 'rgba(255,255,255,0.1)', mb: 3 }} />

      {currentMetrics ? (
        <Box sx={{ p: 2, background: 'linear-gradient(135deg, rgba(0, 242, 254, 0.1), rgba(79, 172, 254, 0.1))', borderRadius: 3, mb: 4, border: '1px solid rgba(0,242,254,0.3)' }}>
           <Typography variant="subtitle1" color="primary" fontWeight="bold">{currentMetrics.algorithm}</Typography>
           
           <Grid container spacing={2} mt={1}>
              <Grid item xs={6}>
                <Typography variant="overline" color="rgba(255,255,255,0.5)">Explored Nodes</Typography>
                <Typography variant="h4" fontWeight="800">{currentMetrics.nodesExplored}</Typography>
              </Grid>
              <Grid item xs={6}>
                <Typography variant="overline" color="rgba(255,255,255,0.5)">Time Overhead</Typography>
                <Typography variant="h4" fontWeight="800">{currentMetrics.executionTimeMs} <span style={{fontSize:'14px'}}>ms</span></Typography>
              </Grid>
              <Grid item xs={6}>
                <Typography variant="overline" color="rgba(255,255,255,0.5)">Path Length</Typography>
                <Typography variant="h6" fontWeight="600">{currentMetrics.pathCost.toFixed(1)}</Typography>
              </Grid>
              <Grid item xs={6}>
                <Typography variant="overline" color="rgba(255,255,255,0.5)">Adaptive RL Weight</Typography>
                <Typography variant="h6" fontWeight="600">{currentMetrics.currentHeuristicWeight.toFixed(2)}</Typography>
              </Grid>
           </Grid>
        </Box>
      ) : (
        <Typography color="rgba(255,255,255,0.4)" my={4} align="center">Execute simulation to view live metrics</Typography>
      )}

      {history.length > 0 && (
         <Grid container spacing={3}>
           <Grid item xs={12}>
             <Typography variant="subtitle2" color="rgba(255,255,255,0.7)" mb={1}>Time Efficiency</Typography>
             <Box height={180}>
                <Bar data={exeTimeData} options={{...chartOptions, maintainAspectRatio: false}} />
             </Box>
           </Grid>
           <Grid item xs={12}>
             <Typography variant="subtitle2" color="rgba(255,255,255,0.7)" mb={1}>Node Exploration Memory</Typography>
             <Box height={180}>
                <Line data={nodesExploredData} options={{...chartOptions, maintainAspectRatio: false}} />
             </Box>
           </Grid>
         </Grid>
      )}
    </Box>
  );
};

export default Dashboard;
"""
}

for path, content in files.items():
    if content:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)

print("3D React application components built!")
