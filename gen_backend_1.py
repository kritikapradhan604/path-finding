import os

files = {
    "backend/pom.xml": """<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
    <modelVersion>4.0.0</modelVersion>
    <parent>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-parent</artifactId>
        <version>3.2.3</version>
        <relativePath/>
    </parent>
    <groupId>com.ai</groupId>
    <artifactId>pathfinding-engine</artifactId>
    <version>0.0.1-SNAPSHOT</version>
    <name>AI Adaptive Pathfinding Engine</name>
    <description>Research-grade full-stack pathfinding engine</description>

    <properties>
        <java.version>17</java.version>
    </properties>

    <dependencies>
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-web</artifactId>
        </dependency>
        <dependency>
            <groupId>org.projectlombok</groupId>
            <artifactId>lombok</artifactId>
            <optional>true</optional>
        </dependency>
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-test</artifactId>
            <scope>test</scope>
        </dependency>
    </dependencies>

    <build>
        <plugins>
            <plugin>
                <groupId>org.springframework.boot</groupId>
                <artifactId>spring-boot-maven-plugin</artifactId>
                <configuration>
                    <excludes>
                        <exclude>
                            <groupId>org.projectlombok</groupId>
                            <artifactId>lombok</artifactId>
                        </exclude>
                    </excludes>
                </configuration>
            </plugin>
        </plugins>
    </build>
</project>
""",

    "backend/src/main/resources/application.properties": """server.port=8080
spring.application.name=pathfinding-engine
""",

    "backend/src/main/java/com/ai/pathfinding/Application.java": """package com.ai.pathfinding;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

@SpringBootApplication
public class Application {
    public static void main(String[] args) {
        SpringApplication.run(Application.class, args);
    }
}
""",

    "backend/src/main/java/com/ai/pathfinding/config/CorsConfig.java": """package com.ai.pathfinding.config;

import org.springframework.context.annotation.Configuration;
import org.springframework.web.servlet.config.annotation.CorsRegistry;
import org.springframework.web.servlet.config.annotation.WebMvcConfigurer;

@Configuration
public class CorsConfig implements WebMvcConfigurer {
    @Override
    public void addCorsMappings(CorsRegistry registry) {
        registry.addMapping("/**").allowedMethods("*").allowedOrigins("*");
    }
}
""",

    "backend/src/main/java/com/ai/pathfinding/dto/PathRequestDTO.java": """package com.ai.pathfinding.dto;

import lombok.Data;
import java.util.List;

@Data
public class PathRequestDTO {
    private int rows;
    private int cols;
    private int[] start;
    private int[] end;
    private List<int[]> obstacles;
    private String algorithm;
    private List<int[]> multiAgents;
    private double initialWeight = 1.0;
}
""",

    "backend/src/main/java/com/ai/pathfinding/dto/PathResponseDTO.java": """package com.ai.pathfinding.dto;

import lombok.Data;
import com.ai.pathfinding.analytics.PerformanceMetrics;
import java.util.List;
import java.util.ArrayList;

@Data
public class PathResponseDTO {
    private List<int[]> path = new ArrayList<>();
    private List<int[]> exploredNodes = new ArrayList<>();
    private PerformanceMetrics metrics;
    private String message;
}
""",

    "backend/src/main/java/com/ai/pathfinding/analytics/PerformanceMetrics.java": """package com.ai.pathfinding.analytics;

import lombok.Data;
import lombok.AllArgsConstructor;
import lombok.NoArgsConstructor;

@Data
@AllArgsConstructor
@NoArgsConstructor
public class PerformanceMetrics {
    private String algorithm;
    private long executionTimeMs;
    private int nodesExplored;
    private double pathCost;
    private long memoryUsedBytes;
    private double currentHeuristicWeight;
}
""",

    "backend/src/main/java/com/ai/pathfinding/model/Node.java": """package com.ai.pathfinding.model;

import lombok.Data;
import java.util.Objects;

@Data
public class Node implements Comparable<Node> {
    private int x, y;
    private double gCost = Double.MAX_VALUE;
    private double hCost = 0;
    private double weight = 1.0;
    private Node parent;
    private boolean isObstacle = false;
    private boolean isExplored = false;

    public Node(int x, int y) {
        this.x = x;
        this.y = y;
    }

    public double getFCost() {
        return gCost + (hCost * weight);
    }

    @Override
    public int compareTo(Node other) {
        return Double.compare(this.getFCost(), other.getFCost());
    }

    @Override
    public boolean equals(Object o) {
        if (this == o) return true;
        if (o == null || getClass() != o.getClass()) return false;
        Node node = (Node) o;
        return x == node.x && y == node.y;
    }

    @Override
    public int hashCode() {
        return Objects.hash(x, y);
    }
}
""",

    "backend/src/main/java/com/ai/pathfinding/model/Grid.java": """package com.ai.pathfinding.model;

import lombok.Data;
import java.util.List;

@Data
public class Grid {
    private int rows;
    private int cols;
    private Node[][] nodes;

    public Grid(int rows, int cols) {
        this.rows = rows;
        this.cols = cols;
        initGrid();
    }

    private void initGrid() {
        nodes = new Node[rows][cols];
        for (int i = 0; i < rows; i++) {
            for (int j = 0; j < cols; j++) {
                nodes[i][j] = new Node(i, j);
            }
        }
    }

    public void setObstacles(List<int[]> obstacles) {
        if (obstacles == null) return;
        for (int[] obs : obstacles) {
            if (isValid(obs[0], obs[1])) {
                nodes[obs[0]][obs[1]].setObstacle(true);
            }
        }
    }

    public Node getNode(int x, int y) {
        if (isValid(x, y)) return nodes[x][y];
        return null;
    }

    public boolean isValid(int x, int y) {
        return x >= 0 && x < rows && y >= 0 && y < cols;
    }
    
    public void resetCosts() {
        for (int i = 0; i < rows; i++) {
            for (int j = 0; j < cols; j++) {
                nodes[i][j].setGCost(Double.MAX_VALUE);
                nodes[i][j].setHCost(0);
                nodes[i][j].setParent(null);
                nodes[i][j].setExplored(false);
            }
        }
    }
}
""",

    "backend/src/main/java/com/ai/pathfinding/heuristics/ManhattanDistance.java": """package com.ai.pathfinding.heuristics;

import com.ai.pathfinding.model.Node;

public class ManhattanDistance {
    public static double calculate(Node current, Node target) {
        return Math.abs(current.getX() - target.getX()) + Math.abs(current.getY() - target.getY());
    }
}
""",

    "backend/src/main/java/com/ai/pathfinding/rl/QTable.java": """package com.ai.pathfinding.rl;

import org.springframework.stereotype.Component;
import java.util.HashMap;
import java.util.Map;

// Basic implementation of a Q-Table for Adaptive Heuristic tuning
@Component
public class QTable {
    private Map<String, double[]> qTable = new HashMap<>();
    private final double learningRate = 0.1;
    private final double discountFactor = 0.9;
    
    // Actions: 0 -> Increase weight, 1 -> Decrease weight, 2 -> Keep
    public static final int ACTIONS = 3;

    public int getBestAction(String state) {
        if (!qTable.containsKey(state)) {
            qTable.put(state, new double[ACTIONS]);
        }
        double[] actions = qTable.get(state);
        int best = 0;
        for (int i = 1; i < actions.length; i++) {
            if (actions[i] > actions[best]) {
                best = i;
            }
        }
        return best;
    }

    public void update(String state, int action, double reward, String nextState) {
        if (!qTable.containsKey(state)) {
            qTable.put(state, new double[ACTIONS]);
        }
        if (!qTable.containsKey(nextState)) {
            qTable.put(nextState, new double[ACTIONS]);
        }
        
        double currentQ = qTable.get(state)[action];
        double maxNextQ = 0;
        for (double q : qTable.get(nextState)) {
             maxNextQ = Math.max(maxNextQ, q);
        }
        
        qTable.get(state)[action] = currentQ + learningRate * (reward + discountFactor * maxNextQ - currentQ);
    }
}
""",

    "backend/src/main/java/com/ai/pathfinding/rl/RLAgent.java": """package com.ai.pathfinding.rl;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

@Service
public class RLAgent {
    
    @Autowired
    private QTable qTable;

    public double getAdaptiveWeight(int nodesExplored, double pathCost, double currentWeight) {
        String state = getState(nodesExplored, pathCost);
        int action = qTable.getBestAction(state);
        
        // 0 -> increase, 1 -> decrease, 2 -> maintain
        double newWeight = currentWeight;
        if (action == 0 && currentWeight < 5.0) {
            newWeight += 0.5;
        } else if (action == 1 && currentWeight > 1.0) {
            newWeight -= 0.5;
        }
        return newWeight;
    }

    public void train(int prevNodes, double prevCost, double currentWeight, int currentNodes, double currentCost) {
        String prevState = getState(prevNodes, prevCost);
        String currentState = getState(currentNodes, currentCost);
        
        // Reward function: minimize both nodes explored and path cost
        double reward = (prevNodes - currentNodes) + (prevCost - currentCost);
        int action = determineActionTaken(currentWeight);
        
        qTable.update(prevState, action, reward, currentState);
    }

    private String getState(int nodesExplored, double pathCost) {
        int nodeBucket = nodesExplored / 100;
        int costBucket = (int) (pathCost / 10);
        return nodeBucket + "-" + costBucket;
    }
    
    private int determineActionTaken(double weight) {
        return 2; // Simplified action retrieval
    }
}
"""
}

for path, content in files.items():
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

print("Backend Models and Core logic created!")
