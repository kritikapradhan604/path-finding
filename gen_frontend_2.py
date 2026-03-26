import os

files = {
    "frontend/src/App.jsx": """import React, { useState } from 'react';
import { Container, Grid, Typography, Paper, Box } from '@mui/material';
import Controls from './components/Controls';
import GridVisualizer from './components/GridVisualizer';
import Dashboard from './components/Dashboard';

function App() {
  const [gridData, setGridData] = useState(null);
  const [metrics, setMetrics] = useState(null);
  const [runSignal, setRunSignal] = useState(0);
  const [clearSignal, setClearSignal] = useState(0);
  const [config, setConfig] = useState({ algorithm: 'AStar', rows: 20, cols: 40 });

  return (
    <Container maxWidth="xl" sx={{ mt: 4, mb: 4 }}>
      <Typography variant="h3" gutterBottom align="center" color="primary">
        AI Adaptive Pathfinding Engine
      </Typography>
      
      <Grid container spacing={3}>
        <Grid item xs={12} md={3}>
          <Paper sx={{ p: 2, display: 'flex', flexDirection: 'column' }}>
            <Controls 
               config={config} 
               setConfig={setConfig} 
               onRun={() => setRunSignal(prev => prev + 1)}
               onClear={() => setClearSignal(prev => prev + 1)}
            />
          </Paper>
        </Grid>
        
        <Grid item xs={12} md={9}>
          <Paper sx={{ p: 2, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
            <GridVisualizer 
                config={config} 
                runSignal={runSignal} 
                clearSignal={clearSignal}
                onMetricsUpdate={setMetrics} 
            />
          </Paper>
        </Grid>
        
        <Grid item xs={12}>
          <Paper sx={{ p: 2 }}>
             <Dashboard currentMetrics={metrics} />
          </Paper>
        </Grid>
      </Grid>
    </Container>
  );
}

export default App;
""",

    "frontend/src/components/Controls.jsx": """import React from 'react';
import { Button, FormControl, InputLabel, Select, MenuItem, Box, Typography } from '@mui/material';

const Controls = ({ config, setConfig, onRun, onClear }) => {
  return (
    <Box display="flex" flexDirection="column" gap={3}>
      <Typography variant="h6">Configuration</Typography>
      
      <FormControl fullWidth>
        <InputLabel>Algorithm</InputLabel>
        <Select
          value={config.algorithm}
          label="Algorithm"
          onChange={e => setConfig({ ...config, algorithm: e.target.value })}
        >
          <MenuItem value="AStar">A*</MenuItem>
          <MenuItem value="Dijkstra">Dijkstra</MenuItem>
          <MenuItem value="WeightedAdaptiveAStar">Weighted Adaptive A* (RL)</MenuItem>
          <MenuItem value="MultiAgent">Multi-Agent Sequential</MenuItem>
        </Select>
      </FormControl>

      <Box display="flex" gap={2}>
        <Button variant="contained" color="secondary" fullWidth onClick={onClear}>
          Clear Grid
        </Button>
        <Button variant="contained" color="primary" fullWidth onClick={onRun}>
          Run Agent
        </Button>
      </Box>
      <Box mt={2}>
        <Typography variant="body2" color="textSecondary">
          * Left click & drag on grid to draw obstacles.
        </Typography>
      </Box>
    </Box>
  );
};

export default Controls;
""",

    "frontend/src/components/GridVisualizer.jsx": """import React, { useRef, useEffect, useState } from 'react';
import { runPathfinding } from '../services/api';

const CELL_SIZE = 20;

const GridVisualizer = ({ config, runSignal, clearSignal, onMetricsUpdate }) => {
  const canvasRef = useRef(null);
  
  const [startNode, setStartNode] = useState([2, 5]);
  const [endNode, setEndNode] = useState([18, 35]);
  const [obstacles, setObstacles] = useState([]);

  // Initialize and clear canvas when clearSignal changes
  useEffect(() => {
    setObstacles([]);
    drawGrid([], [], startNode, endNode, []);
  }, [clearSignal]);

  // Handle run pathfinding
  useEffect(() => {
    if (runSignal === 0) return;
    
    const execute = async () => {
       try {
         const payload = {
           rows: config.rows,
           cols: config.cols,
           start: startNode,
           end: endNode,
           obstacles: obstacles,
           algorithm: config.algorithm,
           multiAgents: [[startNode[0], startNode[1], endNode[0], endNode[1]]]
         };
         
         const response = await runPathfinding(payload);
         if (response && response.metrics) {
            onMetricsUpdate(response.metrics);
            animatePath(response.exploredNodes || [], response.path || []);
         }
       } catch (err) {
         console.error('Failed to run pathfinding', err);
       }
    };
    execute();
  }, [runSignal]);

  const drawGrid = (explored = [], path = [], start = startNode, end = endNode, obs = obstacles) => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    
    // Draw cells map
    for(let i=0; i<config.rows; i++) {
       for(let j=0; j<config.cols; j++) {
          ctx.strokeStyle = '#eeeeee';
          ctx.strokeRect(j * CELL_SIZE, i * CELL_SIZE, CELL_SIZE, CELL_SIZE);
       }
    }

    // Draw obstacles
    ctx.fillStyle = '#333';
    obs.forEach(([r, c]) => {
      ctx.fillRect(c * CELL_SIZE, r * CELL_SIZE, CELL_SIZE, CELL_SIZE);
    });

    // Draw explored
    ctx.fillStyle = 'rgba(0, 190, 255, 0.4)';
    explored.forEach(([r, c]) => {
       if ((r !== start[0] || c !== start[1]) && (r !== end[0] || c !== end[1])) {
          ctx.fillRect(c * CELL_SIZE, r * CELL_SIZE, CELL_SIZE, CELL_SIZE);
       }
    });

    // Draw path
    ctx.fillStyle = '#ffeb3b';
    path.forEach(([r, c]) => {
       if ((r !== start[0] || c !== start[1]) && (r !== end[0] || c !== end[1])) {
          ctx.fillRect(c * CELL_SIZE, r * CELL_SIZE, CELL_SIZE, CELL_SIZE);
       }
    });

    // Draw Start Node
    ctx.fillStyle = '#4caf50';
    ctx.fillRect(start[1] * CELL_SIZE, start[0] * CELL_SIZE, CELL_SIZE, CELL_SIZE);

    // Draw End Node
    ctx.fillStyle = '#f44336';
    ctx.fillRect(end[1] * CELL_SIZE, end[0] * CELL_SIZE, CELL_SIZE, CELL_SIZE);
  };

  const animatePath = (explored, path) => {
    let eIndex = 0;
    const interval = setInterval(() => {
       if (eIndex < explored.length) {
          drawGrid(explored.slice(0, eIndex), [], startNode, endNode, obstacles);
          eIndex += Math.max(1, Math.floor(explored.length / 50)); // Adaptive animation speed
       } else {
          clearInterval(interval);
          drawGrid(explored, path, startNode, endNode, obstacles);
       }
    }, 10);
  };

  // Initial and reactive draw
  useEffect(() => {
    drawGrid();
  }, [startNode, endNode, obstacles, config]);

  const handleMouseEvent = (e) => {
     const canvas = canvasRef.current;
     if (!canvas) return;
     const rect = canvas.getBoundingClientRect();
     const x = e.clientX - rect.left;
     const y = e.clientY - rect.top;
     
     const c = Math.floor(x / CELL_SIZE);
     const r = Math.floor(y / CELL_SIZE);
     
     if (r >= config.rows || c >= config.cols || r < 0 || c < 0) return;

     if (e.buttons === 1) { // Left click
       const isStart = (r === startNode[0] && c === startNode[1]);
       const isEnd = (r === endNode[0] && c === endNode[1]);
       
       if (!isStart && !isEnd) {
         // Create obstacle
         setObstacles(prev => {
            if (!prev.some(obs => obs[0] === r && obs[1] === c)) {
               return [...prev, [r, c]];
            }
            return prev;
         });
       }
     }
  };

  return (
    <canvas 
       ref={canvasRef}
       width={config.cols * CELL_SIZE} 
       height={config.rows * CELL_SIZE}
       onMouseDown={handleMouseEvent}
       onMouseMove={handleMouseEvent}
       style={{ cursor: 'crosshair', userSelect: 'none' }}
    />
  );
};

export default GridVisualizer;
""",

    "frontend/src/components/Dashboard.jsx": """import React, { useEffect, useState } from 'react';
import { Box, Typography, Grid } from '@mui/material';
import { fetchMetrics } from '../services/api';
import { Bar, Line } from 'react-chartjs-2';
import 'chart.js/auto';

const Dashboard = ({ currentMetrics }) => {
  const [history, setHistory] = useState([]);

  useEffect(() => {
    const loadMetrics = async () => {
      try {
        const data = await fetchMetrics();
        setHistory(data);
      } catch (err) {
        console.error("Failed to load metrics");
      }
    };
    loadMetrics();
  }, [currentMetrics]);

  const labels = history.map((_, i) => `Run ${i+1}`);
  
  const exeTimeData = {
    labels,
    datasets: [{
      label: 'Execution Time (ms)',
      data: history.map(m => m.executionTimeMs),
      backgroundColor: 'rgba(54, 162, 235, 0.5)'
    }]
  };

  const nodesExploredData = {
    labels,
    datasets: [{
      label: 'Nodes Explored',
      data: history.map(m => m.nodesExplored),
      borderColor: 'rgba(255, 99, 132, 1)',
      fill: false
    }]
  };

  return (
    <Box>
      <Typography variant="h5" gutterBottom color="primary">Performance Comparison Dashboard</Typography>
      <Grid container spacing={4}>
        <Grid item xs={12} md={6}>
          <Box p={2} border={1} borderColor="#eee" borderRadius={2}>
            <Typography variant="subtitle1" align="center">Execution Time by Run</Typography>
            <Bar data={exeTimeData} />
          </Box>
        </Grid>
        <Grid item xs={12} md={6}>
          <Box p={2} border={1} borderColor="#eee" borderRadius={2}>
            <Typography variant="subtitle1" align="center">Nodes Explored</Typography>
            <Line data={nodesExploredData} />
          </Box>
        </Grid>
      </Grid>
      
      {currentMetrics && (
        <Box mt={4} p={3} bgcolor="#e3f2fd" borderRadius={2}>
           <Typography variant="h6" color="secondary">Latest Run Statistics ({currentMetrics.algorithm})</Typography>
           <Grid container spacing={2} mt={1}>
              <Grid item xs={6} md={3}>
                <Typography variant="subtitle2">Execution Time</Typography>
                <Typography variant="h5">{currentMetrics.executionTimeMs} ms</Typography>
              </Grid>
              <Grid item xs={6} md={3}>
                <Typography variant="subtitle2">Nodes Explored</Typography>
                <Typography variant="h5">{currentMetrics.nodesExplored}</Typography>
              </Grid>
              <Grid item xs={6} md={3}>
                <Typography variant="subtitle2">Path Cost</Typography>
                <Typography variant="h5">{currentMetrics.pathCost}</Typography>
              </Grid>
              <Grid item xs={6} md={3}>
                <Typography variant="subtitle2">Adaptive Heuristic Weight</Typography>
                <Typography variant="h5">{currentMetrics.currentHeuristicWeight.toFixed(2)}</Typography>
              </Grid>
           </Grid>
        </Box>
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

print("React application components built!")
