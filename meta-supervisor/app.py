"""
Meta-Supervisor Orchestration Layer

Intelligent routing system that dispatches tasks to optimal runtime engines
based on task characteristics, SLA requirements, and engine capabilities.
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import uuid
import json
import requests
from datetime import datetime
import asyncio
import time
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum

app = Flask(__name__)
CORS(app)

class EngineType(Enum):
    LANGGRAPH = "langgraph"
    CREWAI = "crewai"
    MASTRA = "mastra"
    JULEP = "julep"
    MINDSDB = "mindsdb"

@dataclass
class TaskRequest:
    """Task request data structure"""
    task_id: str
    tenant_id: str
    task_type: str
    priority: str
    sla_seconds: int
    input_data: Dict[str, Any]
    requirements: Dict[str, Any]
    metadata: Dict[str, Any]

@dataclass
class EngineCapability:
    """Engine capability definition"""
    engine_type: EngineType
    endpoint_url: str
    capabilities: List[str]
    performance_metrics: Dict[str, float]
    is_available: bool
    current_load: float

class MetaSupervisor:
    """Main orchestration and routing logic"""
    
    def __init__(self):
        self.engines = self._initialize_engines()
        self.routing_rules = self._initialize_routing_rules()
        self.execution_history = []
        self.performance_cache = {}
    
    def _initialize_engines(self) -> Dict[EngineType, EngineCapability]:
        """Initialize runtime engine configurations"""
        return {
            EngineType.LANGGRAPH: EngineCapability(
                engine_type=EngineType.LANGGRAPH,
                endpoint_url="http://langgraph-runtime:8000",
                capabilities=["interactive_chat", "tool_orchestration", "real_time", "visual_workflow"],
                performance_metrics={"avg_latency_ms": 150, "success_rate": 0.95, "throughput_rps": 50},
                is_available=True,
                current_load=0.3
            ),
            EngineType.CREWAI: EngineCapability(
                engine_type=EngineType.CREWAI,
                endpoint_url="http://crewai-runtime:8000",
                capabilities=["role_based_agents", "collaborative_solving", "python_native", "multi_agent"],
                performance_metrics={"avg_latency_ms": 200, "success_rate": 0.92, "throughput_rps": 30},
                is_available=True,
                current_load=0.4
            ),
            EngineType.MASTRA: EngineCapability(
                engine_type=EngineType.MASTRA,
                endpoint_url="http://mastra-runtime:8000",
                capabilities=["typescript_workflows", "state_machines", "rag_toolkit", "js_ecosystem"],
                performance_metrics={"avg_latency_ms": 180, "success_rate": 0.94, "throughput_rps": 40},
                is_available=True,
                current_load=0.2
            ),
            EngineType.JULEP: EngineCapability(
                engine_type=EngineType.JULEP,
                endpoint_url="http://julep-runtime:8000",
                capabilities=["batch_processing", "yaml_pipelines", "long_running", "persistent_state"],
                performance_metrics={"avg_latency_ms": 500, "success_rate": 0.98, "throughput_rps": 10},
                is_available=True,
                current_load=0.1
            ),
            EngineType.MINDSDB: EngineCapability(
                engine_type=EngineType.MINDSDB,
                endpoint_url="http://mindsdb:47334",
                capabilities=["automated_ml", "predictive_analytics", "time_series", "anomaly_detection"],
                performance_metrics={"avg_latency_ms": 300, "success_rate": 0.89, "throughput_rps": 20},
                is_available=True,
                current_load=0.5
            )
        }
    
    def _initialize_routing_rules(self) -> Dict[str, Any]:
        """Initialize routing decision rules"""
        return {
            "sla_thresholds": {
                "real_time": 30,      # < 30 seconds
                "interactive": 300,   # < 5 minutes
                "batch": 3600        # < 1 hour
            },
            "task_type_mapping": {
                "chat": EngineType.LANGGRAPH,
                "dialog": EngineType.LANGGRAPH,
                "interactive": EngineType.LANGGRAPH,
                "collaboration": EngineType.CREWAI,
                "role_playing": EngineType.CREWAI,
                "multi_agent": EngineType.CREWAI,
                "typescript": EngineType.MASTRA,
                "javascript": EngineType.MASTRA,
                "state_machine": EngineType.MASTRA,
                "batch": EngineType.JULEP,
                "pipeline": EngineType.JULEP,
                "long_running": EngineType.JULEP,
                "ml": EngineType.MINDSDB,
                "prediction": EngineType.MINDSDB,
                "analytics": EngineType.MINDSDB,
                "forecasting": EngineType.MINDSDB
            },
            "capability_requirements": {
                "real_time_response": [EngineType.LANGGRAPH, EngineType.MASTRA],
                "collaborative_agents": [EngineType.CREWAI],
                "batch_processing": [EngineType.JULEP],
                "machine_learning": [EngineType.MINDSDB],
                "visual_workflows": [EngineType.LANGGRAPH],
                "typescript_support": [EngineType.MASTRA],
                "persistent_state": [EngineType.JULEP, EngineType.MASTRA]
            }
        }
    
    def route_task(self, task: TaskRequest) -> EngineType:
        """
        Route task to optimal engine based on multiple factors
        
        Args:
            task: Task request to route
            
        Returns:
            Selected engine type
        """
        # Step 1: Check explicit task type mapping
        if task.task_type in self.routing_rules["task_type_mapping"]:
            preferred_engine = self.routing_rules["task_type_mapping"][task.task_type]
            if self._is_engine_suitable(preferred_engine, task):
                return preferred_engine
        
        # Step 2: Check SLA requirements
        sla_based_engine = self._route_by_sla(task)
        if sla_based_engine and self._is_engine_suitable(sla_based_engine, task):
            return sla_based_engine
        
        # Step 3: Check capability requirements
        capability_engines = self._route_by_capabilities(task)
        if capability_engines:
            # Select best engine from capable ones based on performance
            return self._select_best_engine(capability_engines, task)
        
        # Step 4: Fallback to load balancing
        return self._route_by_load_balancing(task)
    
    def _route_by_sla(self, task: TaskRequest) -> Optional[EngineType]:
        """Route based on SLA requirements"""
        sla_seconds = task.sla_seconds
        
        if sla_seconds <= self.routing_rules["sla_thresholds"]["real_time"]:
            # Need real-time response - prefer LangGraph
            return EngineType.LANGGRAPH
        elif sla_seconds <= self.routing_rules["sla_thresholds"]["interactive"]:
            # Interactive response - LangGraph or Mastra
            return EngineType.LANGGRAPH if self.engines[EngineType.LANGGRAPH].current_load < 0.8 else EngineType.MASTRA
        else:
            # Batch processing acceptable - Julep is optimal
            return EngineType.JULEP
    
    def _route_by_capabilities(self, task: TaskRequest) -> List[EngineType]:
        """Route based on required capabilities"""
        required_capabilities = task.requirements.get("capabilities", [])
        suitable_engines = []
        
        for capability in required_capabilities:
            if capability in self.routing_rules["capability_requirements"]:
                engines = self.routing_rules["capability_requirements"][capability]
                suitable_engines.extend(engines)
        
        # Return unique engines that support all required capabilities
        if suitable_engines:
            return list(set(suitable_engines))
        
        return []
    
    def _select_best_engine(self, candidate_engines: List[EngineType], task: TaskRequest) -> EngineType:
        """Select best engine from candidates based on performance metrics"""
        best_engine = candidate_engines[0]
        best_score = 0
        
        for engine_type in candidate_engines:
            if not self._is_engine_suitable(engine_type, task):
                continue
            
            engine = self.engines[engine_type]
            
            # Calculate composite score
            latency_score = 1.0 - (engine.performance_metrics["avg_latency_ms"] / 1000.0)  # Normalize to 0-1
            success_score = engine.performance_metrics["success_rate"]
            load_score = 1.0 - engine.current_load
            
            composite_score = (latency_score * 0.3 + success_score * 0.4 + load_score * 0.3)
            
            if composite_score > best_score:
                best_score = composite_score
                best_engine = engine_type
        
        return best_engine
    
    def _route_by_load_balancing(self, task: TaskRequest) -> EngineType:
        """Route based on current engine loads"""
        available_engines = [
            (engine_type, engine.current_load) 
            for engine_type, engine in self.engines.items() 
            if engine.is_available
        ]
        
        # Sort by load (ascending)
        available_engines.sort(key=lambda x: x[1])
        
        return available_engines[0][0] if available_engines else EngineType.LANGGRAPH
    
    def _is_engine_suitable(self, engine_type: EngineType, task: TaskRequest) -> bool:
        """Check if engine is suitable for the task"""
        engine = self.engines[engine_type]
        
        # Check availability
        if not engine.is_available:
            return False
        
        # Check load capacity
        if engine.current_load > 0.9:
            return False
        
        # Check SLA compatibility
        if task.sla_seconds < 60 and engine.performance_metrics["avg_latency_ms"] > 500:
            return False
        
        return True
    
    async def execute_task(self, task: TaskRequest) -> Dict[str, Any]:
        """
        Execute task on selected engine
        
        Args:
            task: Task to execute
            
        Returns:
            Execution result
        """
        start_time = time.time()
        
        try:
            # Route task to optimal engine
            selected_engine = self.route_task(task)
            engine = self.engines[selected_engine]
            
            # Prepare execution request
            execution_request = {
                "task_id": task.task_id,
                "tenant_id": task.tenant_id,
                "input": task.input_data,
                "metadata": task.metadata
            }
            
            # Execute on selected engine
            result = await self._call_engine(engine, execution_request)
            
            execution_time = int((time.time() - start_time) * 1000)
            
            # Record execution
            execution_record = {
                "task_id": task.task_id,
                "tenant_id": task.tenant_id,
                "selected_engine": selected_engine.value,
                "execution_time_ms": execution_time,
                "success": result.get("success", False),
                "timestamp": datetime.utcnow().isoformat()
            }
            self.execution_history.append(execution_record)
            
            # Update engine load (simplified)
            engine.current_load = min(0.9, engine.current_load + 0.1)
            
            return {
                "success": True,
                "task_id": task.task_id,
                "selected_engine": selected_engine.value,
                "execution_time_ms": execution_time,
                "result": result,
                "routing_decision": {
                    "engine": selected_engine.value,
                    "reason": "optimal_match",
                    "alternatives_considered": [e.value for e in self.engines.keys()],
                    "selection_criteria": ["sla", "capabilities", "performance", "load"]
                }
            }
            
        except Exception as e:
            execution_time = int((time.time() - start_time) * 1000)
            return {
                "success": False,
                "task_id": task.task_id,
                "error": str(e),
                "execution_time_ms": execution_time
            }
    
    async def _call_engine(self, engine: EngineCapability, request: Dict[str, Any]) -> Dict[str, Any]:
        """Call specific runtime engine"""
        # Mock engine call - in production, use actual HTTP requests
        await asyncio.sleep(engine.performance_metrics["avg_latency_ms"] / 1000.0)
        
        # Simulate success/failure based on engine success rate
        import random
        success = random.random() < engine.performance_metrics["success_rate"]
        
        if success:
            return {
                "success": True,
                "engine": engine.engine_type.value,
                "result": f"Task executed successfully on {engine.engine_type.value}",
                "tokens_used": random.randint(50, 200),
                "cost": round(random.uniform(0.001, 0.01), 4)
            }
        else:
            raise Exception(f"Engine {engine.engine_type.value} execution failed")
    
    def get_engine_status(self) -> Dict[str, Any]:
        """Get current status of all engines"""
        status = {}
        for engine_type, engine in self.engines.items():
            status[engine_type.value] = {
                "available": engine.is_available,
                "current_load": engine.current_load,
                "performance_metrics": engine.performance_metrics,
                "capabilities": engine.capabilities,
                "endpoint": engine.endpoint_url
            }
        return status
    
    def get_routing_analytics(self) -> Dict[str, Any]:
        """Get routing analytics and statistics"""
        if not self.execution_history:
            return {"message": "No execution history available"}
        
        total_executions = len(self.execution_history)
        successful_executions = len([e for e in self.execution_history if e["success"]])
        
        # Engine usage distribution
        engine_usage = {}
        for execution in self.execution_history:
            engine = execution["selected_engine"]
            engine_usage[engine] = engine_usage.get(engine, 0) + 1
        
        # Average execution times by engine
        engine_performance = {}
        for engine_type in EngineType:
            engine_executions = [e for e in self.execution_history if e["selected_engine"] == engine_type.value]
            if engine_executions:
                avg_time = sum(e["execution_time_ms"] for e in engine_executions) / len(engine_executions)
                engine_performance[engine_type.value] = {
                    "avg_execution_time_ms": round(avg_time, 2),
                    "total_executions": len(engine_executions),
                    "success_rate": len([e for e in engine_executions if e["success"]]) / len(engine_executions)
                }
        
        return {
            "total_executions": total_executions,
            "success_rate": successful_executions / total_executions,
            "engine_usage_distribution": engine_usage,
            "engine_performance": engine_performance,
            "routing_efficiency": 0.92  # Mock efficiency score
        }

# Initialize Meta-Supervisor
meta_supervisor = MetaSupervisor()

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'meta-supervisor',
        'version': '1.0.0',
        'engines_available': len([e for e in meta_supervisor.engines.values() if e.is_available]),
        'total_engines': len(meta_supervisor.engines)
    })

@app.route('/route', methods=['POST'])
def route_task():
    """Route and execute a task"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['tenant_id', 'task_type', 'input_data']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'{field} is required'
                }), 400
        
        # Create task request
        task = TaskRequest(
            task_id=str(uuid.uuid4()),
            tenant_id=data['tenant_id'],
            task_type=data['task_type'],
            priority=data.get('priority', 'normal'),
            sla_seconds=data.get('sla_seconds', 300),
            input_data=data['input_data'],
            requirements=data.get('requirements', {}),
            metadata=data.get('metadata', {})
        )
        
        # Execute task
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(meta_supervisor.execute_task(task))
        loop.close()
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/engines/status', methods=['GET'])
def get_engines_status():
    """Get status of all runtime engines"""
    try:
        status = meta_supervisor.get_engine_status()
        return jsonify({
            'success': True,
            'data': status
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/analytics', methods=['GET'])
def get_analytics():
    """Get routing analytics and performance metrics"""
    try:
        analytics = meta_supervisor.get_routing_analytics()
        return jsonify({
            'success': True,
            'data': analytics
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/routing-rules', methods=['GET'])
def get_routing_rules():
    """Get current routing rules configuration"""
    try:
        return jsonify({
            'success': True,
            'data': meta_supervisor.routing_rules
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/routing-rules', methods=['PUT'])
def update_routing_rules():
    """Update routing rules configuration"""
    try:
        data = request.get_json()
        
        # Update routing rules
        if 'sla_thresholds' in data:
            meta_supervisor.routing_rules['sla_thresholds'].update(data['sla_thresholds'])
        
        if 'task_type_mapping' in data:
            meta_supervisor.routing_rules['task_type_mapping'].update(data['task_type_mapping'])
        
        if 'capability_requirements' in data:
            meta_supervisor.routing_rules['capability_requirements'].update(data['capability_requirements'])
        
        return jsonify({
            'success': True,
            'message': 'Routing rules updated successfully',
            'data': meta_supervisor.routing_rules
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=True)

