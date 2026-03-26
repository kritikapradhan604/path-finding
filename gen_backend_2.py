import os

files = {
    "backend/src/main/java/com/ai/pathfinding/algorithms/PathfindingStrategy.java": """package com.ai.pathfinding.algorithms;

import com.ai.pathfinding.dto.PathRequestDTO;
import com.ai.pathfinding.dto.PathResponseDTO;

public interface PathfindingStrategy {
    PathResponseDTO findPath(PathRequestDTO request);
    String getAlgorithmName();
}
""",

    "backend/src/main/java/com/ai/pathfinding/algorithms/AStarStrategy.java": """package com.ai.pathfinding.algorithms;

import com.ai.pathfinding.dto.PathRequestDTO;
import com.ai.pathfinding.dto.PathResponseDTO;
import com.ai.pathfinding.model.Grid;
import com.ai.pathfinding.model.Node;
import com.ai.pathfinding.heuristics.ManhattanDistance;
import com.ai.pathfinding.analytics.PerformanceMetrics;
import org.springframework.stereotype.Component;

import java.util.*;

@Component("AStar")
public class AStarStrategy implements PathfindingStrategy {

    @Override
    public String getAlgorithmName() { return "AStar"; }

    @Override
    public PathResponseDTO findPath(PathRequestDTO request) {
        long startTime = System.currentTimeMillis();
        long startMemory = Runtime.getRuntime().totalMemory() - Runtime.getRuntime().freeMemory();

        Grid grid = new Grid(request.getRows(), request.getCols());
        grid.setObstacles(request.getObstacles());

        Node start = grid.getNode(request.getStart()[0], request.getStart()[1]);
        Node end = grid.getNode(request.getEnd()[0], request.getEnd()[1]);

        PriorityQueue<Node> openSet = new PriorityQueue<>();
        Set<Node> closedSet = new HashSet<>();
        List<int[]> exploredNodes = new ArrayList<>();

        start.setGCost(0);
        start.setHCost(ManhattanDistance.calculate(start, end));
        openSet.add(start);

        boolean pathFound = false;

        while (!openSet.isEmpty()) {
            Node current = openSet.poll();

            if (current.isExplored()) continue;
            current.setExplored(true);
            closedSet.add(current);
            exploredNodes.add(new int[]{current.getX(), current.getY()});

            if (current.equals(end)) {
                pathFound = true;
                break;
            }

            for (Node neighbor : getNeighbors(grid, current)) {
                if (neighbor.isObstacle() || closedSet.contains(neighbor)) continue;

                double tentativeGCost = current.getGCost() + 1.0;
                
                if (tentativeGCost < neighbor.getGCost()) {
                    neighbor.setParent(current);
                    neighbor.setGCost(tentativeGCost);
                    neighbor.setHCost(ManhattanDistance.calculate(neighbor, end));
                    
                    if (!openSet.contains(neighbor)) {
                        openSet.add(neighbor);
                    }
                }
            }
        }

        long endTime = System.currentTimeMillis();
        long endMemory = Runtime.getRuntime().totalMemory() - Runtime.getRuntime().freeMemory();

        PathResponseDTO response = new PathResponseDTO();
        response.setExploredNodes(exploredNodes);

        double totalCost = 0;
        if (pathFound) {
            List<int[]> path = new ArrayList<>();
            Node current = end;
            while (current != null) {
                path.add(0, new int[]{current.getX(), current.getY()});
                if (current.getParent() != null) totalCost++;
                current = current.getParent();
            }
            response.setPath(path);
            response.setMessage("Path found!");
        } else {
            response.setMessage("No path found!");
        }

        PerformanceMetrics metrics = new PerformanceMetrics(
                getAlgorithmName(),
                (endTime - startTime),
                exploredNodes.size(),
                totalCost,
                Math.max(0, endMemory - startMemory),
                1.0
        );
        response.setMetrics(metrics);
        return response;
    }

    private List<Node> getNeighbors(Grid grid, Node node) {
        List<Node> neighbors = new ArrayList<>();
        int[][] dirs = {{0, 1}, {1, 0}, {0, -1}, {-1, 0}};
        for (int[] dir : dirs) {
            Node n = grid.getNode(node.getX() + dir[0], node.getY() + dir[1]);
            if (n != null && !n.isObstacle()) {
                neighbors.add(n);
            }
        }
        return neighbors;
    }
}
""",

    "backend/src/main/java/com/ai/pathfinding/algorithms/DijkstraStrategy.java": """package com.ai.pathfinding.algorithms;

import com.ai.pathfinding.dto.PathRequestDTO;
import com.ai.pathfinding.dto.PathResponseDTO;
import com.ai.pathfinding.model.Grid;
import com.ai.pathfinding.model.Node;
import com.ai.pathfinding.analytics.PerformanceMetrics;
import org.springframework.stereotype.Component;

import java.util.*;

@Component("Dijkstra")
public class DijkstraStrategy implements PathfindingStrategy {

    @Override
    public String getAlgorithmName() { return "Dijkstra"; }

    @Override
    public PathResponseDTO findPath(PathRequestDTO request) {
        long startTime = System.currentTimeMillis();
        long startMemory = Runtime.getRuntime().totalMemory() - Runtime.getRuntime().freeMemory();

        Grid grid = new Grid(request.getRows(), request.getCols());
        grid.setObstacles(request.getObstacles());

        Node start = grid.getNode(request.getStart()[0], request.getStart()[1]);
        Node end = grid.getNode(request.getEnd()[0], request.getEnd()[1]);

        PriorityQueue<Node> openSet = new PriorityQueue<>(Comparator.comparingDouble(Node::getGCost));
        Set<Node> closedSet = new HashSet<>();
        List<int[]> exploredNodes = new ArrayList<>();

        start.setGCost(0);
        openSet.add(start);

        boolean pathFound = false;

        while (!openSet.isEmpty()) {
            Node current = openSet.poll();

            if (current.isExplored()) continue;
            current.setExplored(true);
            closedSet.add(current);
            exploredNodes.add(new int[]{current.getX(), current.getY()});

            if (current.equals(end)) {
                pathFound = true;
                break;
            }

            for (Node neighbor : getNeighbors(grid, current)) {
                if (neighbor.isObstacle() || closedSet.contains(neighbor)) continue;

                double tentativeGCost = current.getGCost() + 1.0;
                
                if (tentativeGCost < neighbor.getGCost()) {
                    neighbor.setParent(current);
                    neighbor.setGCost(tentativeGCost);
                    
                    if (!openSet.contains(neighbor)) {
                        openSet.add(neighbor);
                    }
                }
            }
        }

        long endTime = System.currentTimeMillis();
        long endMemory = Runtime.getRuntime().totalMemory() - Runtime.getRuntime().freeMemory();

        PathResponseDTO response = new PathResponseDTO();
        response.setExploredNodes(exploredNodes);

        double totalCost = 0;
        if (pathFound) {
            List<int[]> path = new ArrayList<>();
            Node current = end;
            while (current != null) {
                path.add(0, new int[]{current.getX(), current.getY()});
                if (current.getParent() != null) totalCost++;
                current = current.getParent();
            }
            response.setPath(path);
            response.setMessage("Path found!");
        } else {
            response.setMessage("No path found!");
        }

        PerformanceMetrics metrics = new PerformanceMetrics(
                getAlgorithmName(),
                (endTime - startTime),
                exploredNodes.size(),
                totalCost,
                Math.max(0, endMemory - startMemory),
                0.0
        );
        response.setMetrics(metrics);
        return response;
    }

    private List<Node> getNeighbors(Grid grid, Node node) {
        List<Node> neighbors = new ArrayList<>();
        int[][] dirs = {{0, 1}, {1, 0}, {0, -1}, {-1, 0}};
        for (int[] dir : dirs) {
            Node n = grid.getNode(node.getX() + dir[0], node.getY() + dir[1]);
            if (n != null && !n.isObstacle()) {
                neighbors.add(n);
            }
        }
        return neighbors;
    }
}
""",

    "backend/src/main/java/com/ai/pathfinding/algorithms/WeightedAdaptiveAStarStrategy.java": """package com.ai.pathfinding.algorithms;

import com.ai.pathfinding.dto.PathRequestDTO;
import com.ai.pathfinding.dto.PathResponseDTO;
import com.ai.pathfinding.model.Grid;
import com.ai.pathfinding.model.Node;
import com.ai.pathfinding.heuristics.ManhattanDistance;
import com.ai.pathfinding.analytics.PerformanceMetrics;
import com.ai.pathfinding.rl.RLAgent;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Component;

import java.util.*;

@Component("WeightedAdaptiveAStar")
public class WeightedAdaptiveAStarStrategy implements PathfindingStrategy {

    @Autowired
    private RLAgent rlAgent;

    @Override
    public String getAlgorithmName() { return "WeightedAdaptiveAStar"; }

    @Override
    public PathResponseDTO findPath(PathRequestDTO request) {
        long startTime = System.currentTimeMillis();
        long startMemory = Runtime.getRuntime().totalMemory() - Runtime.getRuntime().freeMemory();

        Grid grid = new Grid(request.getRows(), request.getCols());
        grid.setObstacles(request.getObstacles());

        Node start = grid.getNode(request.getStart()[0], request.getStart()[1]);
        Node end = grid.getNode(request.getEnd()[0], request.getEnd()[1]);

        PriorityQueue<Node> openSet = new PriorityQueue<>();
        Set<Node> closedSet = new HashSet<>();
        List<int[]> exploredNodes = new ArrayList<>();

        double weight = request.getInitialWeight() != 0 ? request.getInitialWeight() : 2.0;

        start.setGCost(0);
        start.setWeight(weight);
        start.setHCost(ManhattanDistance.calculate(start, end));
        openSet.add(start);

        boolean pathFound = false;

        while (!openSet.isEmpty()) {
            Node current = openSet.poll();

            if (current.isExplored()) continue;
            current.setExplored(true);
            closedSet.add(current);
            exploredNodes.add(new int[]{current.getX(), current.getY()});

            if (current.equals(end)) {
                pathFound = true;
                break;
            }

            for (Node neighbor : getNeighbors(grid, current)) {
                if (neighbor.isObstacle() || closedSet.contains(neighbor)) continue;

                double tentativeGCost = current.getGCost() + 1.0;
                
                if (tentativeGCost < neighbor.getGCost()) {
                    neighbor.setParent(current);
                    neighbor.setWeight(weight);
                    neighbor.setGCost(tentativeGCost);
                    neighbor.setHCost(ManhattanDistance.calculate(neighbor, end));
                    
                    if (!openSet.contains(neighbor)) {
                        openSet.add(neighbor);
                    }
                }
            }
        }

        long endTime = System.currentTimeMillis();
        long endMemory = Runtime.getRuntime().totalMemory() - Runtime.getRuntime().freeMemory();

        PathResponseDTO response = new PathResponseDTO();
        response.setExploredNodes(exploredNodes);

        double totalCost = 0;
        if (pathFound) {
            List<int[]> path = new ArrayList<>();
            Node current = end;
            while (current != null) {
                path.add(0, new int[]{current.getX(), current.getY()});
                if (current.getParent() != null) totalCost++;
                current = current.getParent();
            }
            response.setPath(path);
            response.setMessage("Path found!");
            
            // Train the RL agent based on performance
            double newWeight = rlAgent.getAdaptiveWeight(exploredNodes.size(), totalCost, weight);
            System.out.println("Adaptive Agent tuned weight to: " + newWeight);
        } else {
            response.setMessage("No path found!");
        }

        PerformanceMetrics metrics = new PerformanceMetrics(
                getAlgorithmName(),
                (endTime - startTime),
                exploredNodes.size(),
                totalCost,
                Math.max(0, endMemory - startMemory),
                weight
        );
        response.setMetrics(metrics);
        return response;
    }

    private List<Node> getNeighbors(Grid grid, Node node) {
        List<Node> neighbors = new ArrayList<>();
        int[][] dirs = {{0, 1}, {1, 0}, {0, -1}, {-1, 0}};
        for (int[] dir : dirs) {
            Node n = grid.getNode(node.getX() + dir[0], node.getY() + dir[1]);
            if (n != null && !n.isObstacle()) {
                neighbors.add(n);
            }
        }
        return neighbors;
    }
}
""",

    "backend/src/main/java/com/ai/pathfinding/algorithms/MultiAgentSequentialPlanner.java": """package com.ai.pathfinding.algorithms;

import com.ai.pathfinding.dto.PathRequestDTO;
import com.ai.pathfinding.dto.PathResponseDTO;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.context.ApplicationContext;
import org.springframework.stereotype.Component;

import java.util.ArrayList;
import java.util.List;

@Component("MultiAgent")
public class MultiAgentSequentialPlanner implements PathfindingStrategy {

    @Autowired
    private ApplicationContext context;

    @Override
    public String getAlgorithmName() { return "MultiAgentSequentialPlanner"; }

    @Override
    public PathResponseDTO findPath(PathRequestDTO request) {
        // Sequentially plan for multiple agents using A* and treat past paths as dynamic obstacles
        AStarStrategy aStar = context.getBean(AStarStrategy.class);
        
        List<int[]> combinedPath = new ArrayList<>();
        List<int[]> combinedExplored = new ArrayList<>();
        long totalTime = 0;
        double totalCost = 0;
        
        List<int[]> currentObstacles = new ArrayList<>(request.getObstacles());
        
        // Ensure we have agents to plan for, fallback to normal start/end
        List<int[]> agents = request.getMultiAgents();
        if (agents == null || agents.isEmpty()) {
            agents = new ArrayList<>();
            agents.add(new int[]{request.getStart()[0], request.getStart()[1], request.getEnd()[0], request.getEnd()[1]});
        }
        
        for (int[] agentCoords : agents) {
            PathRequestDTO agentReq = new PathRequestDTO();
            agentReq.setRows(request.getRows());
            agentReq.setCols(request.getCols());
            agentReq.setStart(new int[]{agentCoords[0], agentCoords[1]});
            agentReq.setEnd(new int[]{agentCoords[2], agentCoords[3]});
            agentReq.setObstacles(new ArrayList<>(currentObstacles));
            
            PathResponseDTO agentResp = aStar.findPath(agentReq);
            if (agentResp.getPath() != null && !agentResp.getPath().isEmpty()) {
                combinedPath.addAll(agentResp.getPath());
                combinedExplored.addAll(agentResp.getExploredNodes());
                totalTime += agentResp.getMetrics().getExecutionTimeMs();
                totalCost += agentResp.getMetrics().getPathCost();
                
                // Add this path to obstacles for next agent to avoid collisions
                currentObstacles.addAll(agentResp.getPath());
            }
        }

        PathResponseDTO response = new PathResponseDTO();
        response.setPath(combinedPath);
        response.setExploredNodes(combinedExplored);
        
        com.ai.pathfinding.analytics.PerformanceMetrics metrics = new com.ai.pathfinding.analytics.PerformanceMetrics(
                getAlgorithmName(),
                totalTime,
                combinedExplored.size(),
                totalCost,
                0,
                1.0
        );
        response.setMetrics(metrics);
        response.setMessage(combinedPath.isEmpty() ? "No paths found" : "Paths found for multi-agents");
        return response;
    }
}
""",

    "backend/src/main/java/com/ai/pathfinding/algorithms/AlgorithmFactory.java": """package com.ai.pathfinding.algorithms;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.context.ApplicationContext;
import org.springframework.stereotype.Component;

@Component
public class AlgorithmFactory {

    @Autowired
    private ApplicationContext context;

    public PathfindingStrategy getStrategy(String algorithm) {
        switch (algorithm) {
            case "Dijkstra":
                return context.getBean(DijkstraStrategy.class);
            case "WeightedAdaptiveAStar":
                return context.getBean(WeightedAdaptiveAStarStrategy.class);
            case "MultiAgent":
                return context.getBean(MultiAgentSequentialPlanner.class);
            case "AStar":
            default:
                return context.getBean(AStarStrategy.class);
        }
    }
}
""",

    "backend/src/main/java/com/ai/pathfinding/service/PathfindingService.java": """package com.ai.pathfinding.service;

import com.ai.pathfinding.algorithms.AlgorithmFactory;
import com.ai.pathfinding.algorithms.PathfindingStrategy;
import com.ai.pathfinding.dto.PathRequestDTO;
import com.ai.pathfinding.dto.PathResponseDTO;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

@Service
public class PathfindingService {

    @Autowired
    private AlgorithmFactory algorithmFactory;

    public PathResponseDTO calculatePath(PathRequestDTO request) {
        PathfindingStrategy strategy = algorithmFactory.getStrategy(request.getAlgorithm());
        return strategy.findPath(request);
    }
}
""",

    "backend/src/main/java/com/ai/pathfinding/controller/PathfindingController.java": """package com.ai.pathfinding.controller;

import com.ai.pathfinding.dto.PathRequestDTO;
import com.ai.pathfinding.dto.PathResponseDTO;
import com.ai.pathfinding.service.PathfindingService;
import com.ai.pathfinding.analytics.PerformanceMetrics;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.ArrayList;
import java.util.List;

@RestController
@RequestMapping("/api")
@CrossOrigin(origins = "*")
public class PathfindingController {

    @Autowired
    private PathfindingService pathfindingService;

    // Simulated historical metrics
    private List<PerformanceMetrics> recentMetrics = new ArrayList<>();

    @PostMapping("/run")
    public ResponseEntity<PathResponseDTO> runPathfinding(@RequestBody PathRequestDTO request) {
        // Defaults if missing
        if (request.getAlgorithm() == null) request.setAlgorithm("AStar");
        
        PathResponseDTO response = pathfindingService.calculatePath(request);
        if (response.getMetrics() != null) {
            recentMetrics.add(response.getMetrics());
            if (recentMetrics.size() > 50) recentMetrics.remove(0); // keep last 50
        }
        return ResponseEntity.ok(response);
    }

    @PostMapping("/grid")
    public ResponseEntity<String> createGrid(@RequestBody PathRequestDTO request) {
        return ResponseEntity.ok("Grid accepted and initialized.");
    }

    @GetMapping("/metrics")
    public ResponseEntity<List<PerformanceMetrics>> getMetrics() {
        return ResponseEntity.ok(recentMetrics);
    }
}
""",

    "backend/src/main/java/com/ai/pathfinding/controller/GlobalExceptionHandler.java": """package com.ai.pathfinding.controller;

import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

@RestControllerAdvice
public class GlobalExceptionHandler {
    @ExceptionHandler(Exception.class)
    public ResponseEntity<String> handleException(Exception e) {
        e.printStackTrace();
        return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).body("An error occurred: " + e.getMessage());
    }
}
"""
}

for path, content in files.items():
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

print("Backend Algorithms and Controllers generated!")
