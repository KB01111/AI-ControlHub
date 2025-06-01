"""
CrewAI Runtime Engine

Mock implementation of CrewAI for role-based collaborative AI
problem-solving with lean Python architecture.
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import uuid
import json
from datetime import datetime
import asyncio
import time

app = Flask(__name__)
CORS(app)

# Mock CrewAI storage
crews = {}
executions = {}

class Agent:
    """Mock CrewAI Agent"""
    
    def __init__(self, role: str, goal: str, backstory: str, tools: list = None):
        self.id = str(uuid.uuid4())
        self.role = role
        self.goal = goal
        self.backstory = backstory
        self.tools = tools or []
        self.memory = []
    
    async def execute_task(self, task: dict) -> dict:
        """Execute a task assigned to this agent"""
        start_time = time.time()
        
        # Simulate agent thinking and task execution
        await asyncio.sleep(0.2)  # Simulate processing time
        
        execution_time = int((time.time() - start_time) * 1000)
        
        result = {
            'agent_id': self.id,
            'agent_role': self.role,
            'task_id': task.get('id'),
            'task_description': task.get('description'),
            'result': f"Task completed by {self.role}: {task.get('description')}",
            'reasoning': f"As a {self.role}, I approached this task by {self.backstory}",
            'tools_used': self.tools[:2] if self.tools else [],
            'execution_time_ms': execution_time,
            'confidence': 0.85
        }
        
        # Add to agent memory
        self.memory.append({
            'task': task,
            'result': result,
            'timestamp': datetime.utcnow().isoformat()
        })
        
        return result

class Task:
    """Mock CrewAI Task"""
    
    def __init__(self, description: str, agent: Agent, expected_output: str = None):
        self.id = str(uuid.uuid4())
        self.description = description
        self.agent = agent
        self.expected_output = expected_output
        self.status = 'pending'
        self.result = None

class Crew:
    """Mock CrewAI Crew"""
    
    def __init__(self, crew_id: str, config: dict):
        self.crew_id = crew_id
        self.config = config
        self.agents = []
        self.tasks = []
        self.process = config.get('process', 'sequential')  # sequential or hierarchical
        
        # Initialize agents from config
        for agent_config in config.get('agents', []):
            agent = Agent(
                role=agent_config.get('role'),
                goal=agent_config.get('goal'),
                backstory=agent_config.get('backstory'),
                tools=agent_config.get('tools', [])
            )
            self.agents.append(agent)
        
        # Initialize tasks from config
        for task_config in config.get('tasks', []):
            # Find agent by role
            agent = next((a for a in self.agents if a.role == task_config.get('agent_role')), None)
            if agent:
                task = Task(
                    description=task_config.get('description'),
                    agent=agent,
                    expected_output=task_config.get('expected_output')
                )
                self.tasks.append(task)
    
    async def kickoff(self, input_data: dict = None) -> dict:
        """Execute the crew workflow"""
        execution_id = str(uuid.uuid4())
        start_time = time.time()
        
        try:
            if self.process == 'sequential':
                results = await self._execute_sequential(input_data)
            else:
                results = await self._execute_hierarchical(input_data)
            
            execution_time = int((time.time() - start_time) * 1000)
            
            return {
                'execution_id': execution_id,
                'crew_id': self.crew_id,
                'status': 'completed',
                'process': self.process,
                'results': results,
                'summary': self._generate_summary(results),
                'execution_time_ms': execution_time,
                'agents_involved': len(self.agents),
                'tasks_completed': len(self.tasks),
                'tokens_used': sum(120 for _ in self.tasks),
                'cost': 0.0045
            }
            
        except Exception as e:
            execution_time = int((time.time() - start_time) * 1000)
            return {
                'execution_id': execution_id,
                'crew_id': self.crew_id,
                'status': 'failed',
                'error': str(e),
                'execution_time_ms': execution_time,
                'tokens_used': 0,
                'cost': 0.0
            }
    
    async def _execute_sequential(self, input_data: dict) -> list:
        """Execute tasks sequentially"""
        results = []
        context = input_data or {}
        
        for task in self.tasks:
            # Add context from previous tasks
            task_input = {
                'id': task.id,
                'description': task.description,
                'context': context,
                'previous_results': results
            }
            
            result = await task.agent.execute_task(task_input)
            results.append(result)
            
            # Update context for next task
            context[f'task_{task.id}_result'] = result['result']
            task.status = 'completed'
            task.result = result
        
        return results
    
    async def _execute_hierarchical(self, input_data: dict) -> list:
        """Execute tasks in hierarchical manner"""
        # For simplicity, execute in parallel then aggregate
        tasks_input = []
        for task in self.tasks:
            task_input = {
                'id': task.id,
                'description': task.description,
                'context': input_data or {},
                'hierarchy_level': 1
            }
            tasks_input.append(task.agent.execute_task(task_input))
        
        results = await asyncio.gather(*tasks_input)
        
        # Mark tasks as completed
        for task, result in zip(self.tasks, results):
            task.status = 'completed'
            task.result = result
        
        return results
    
    def _generate_summary(self, results: list) -> dict:
        """Generate execution summary"""
        return {
            'total_tasks': len(results),
            'successful_tasks': len([r for r in results if 'error' not in r]),
            'average_confidence': sum(r.get('confidence', 0) for r in results) / len(results) if results else 0,
            'key_insights': [r['result'][:100] + '...' for r in results[:3]],
            'collaboration_effectiveness': 0.92
        }

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'engine': 'crewai',
        'version': '0.9.0',
        'capabilities': {
            'role_based_agents': True,
            'collaborative_problem_solving': True,
            'python_native': True,
            'high_performance': True,
            'multi_agent_coordination': True
        }
    })

@app.route('/crews', methods=['POST'])
def create_crew():
    """Create a new CrewAI crew"""
    try:
        data = request.get_json()
        
        crew_id = str(uuid.uuid4())
        crew = Crew(crew_id, data)
        crews[crew_id] = crew
        
        return jsonify({
            'success': True,
            'crew_id': crew_id,
            'agents_count': len(crew.agents),
            'tasks_count': len(crew.tasks),
            'process': crew.process,
            'message': 'CrewAI crew created successfully'
        }), 201
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/crews/<crew_id>/kickoff', methods=['POST'])
def kickoff_crew(crew_id):
    """Execute a CrewAI crew workflow"""
    try:
        if crew_id not in crews:
            return jsonify({
                'success': False,
                'error': 'Crew not found'
            }), 404
        
        data = request.get_json()
        input_data = data.get('input', {})
        
        crew = crews[crew_id]
        
        # Run async execution
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(crew.kickoff(input_data))
        loop.close()
        
        # Store execution result
        executions[result['execution_id']] = result
        
        return jsonify({
            'success': True,
            'data': result
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/crews/<crew_id>', methods=['GET'])
def get_crew(crew_id):
    """Get crew details"""
    try:
        if crew_id not in crews:
            return jsonify({
                'success': False,
                'error': 'Crew not found'
            }), 404
        
        crew = crews[crew_id]
        
        agents_info = []
        for agent in crew.agents:
            agents_info.append({
                'id': agent.id,
                'role': agent.role,
                'goal': agent.goal,
                'backstory': agent.backstory,
                'tools': agent.tools,
                'memory_count': len(agent.memory)
            })
        
        tasks_info = []
        for task in crew.tasks:
            tasks_info.append({
                'id': task.id,
                'description': task.description,
                'agent_role': task.agent.role,
                'status': task.status,
                'expected_output': task.expected_output
            })
        
        return jsonify({
            'success': True,
            'data': {
                'crew_id': crew.crew_id,
                'process': crew.process,
                'agents': agents_info,
                'tasks': tasks_info,
                'config': crew.config
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/executions/<execution_id>', methods=['GET'])
def get_execution(execution_id):
    """Get execution details"""
    try:
        if execution_id not in executions:
            return jsonify({
                'success': False,
                'error': 'Execution not found'
            }), 404
        
        execution = executions[execution_id]
        
        return jsonify({
            'success': True,
            'data': execution
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/agents/roles', methods=['GET'])
def list_agent_roles():
    """List available agent roles and templates"""
    roles = [
        {
            'role': 'researcher',
            'description': 'Conducts thorough research and analysis',
            'typical_tools': ['web_search', 'document_analyzer', 'data_collector'],
            'example_goal': 'Find comprehensive information about the given topic'
        },
        {
            'role': 'writer',
            'description': 'Creates well-structured written content',
            'typical_tools': ['text_editor', 'grammar_checker', 'style_guide'],
            'example_goal': 'Produce high-quality written content based on research'
        },
        {
            'role': 'analyst',
            'description': 'Analyzes data and provides insights',
            'typical_tools': ['data_analyzer', 'chart_generator', 'statistical_tools'],
            'example_goal': 'Analyze data and provide actionable insights'
        },
        {
            'role': 'reviewer',
            'description': 'Reviews and validates work quality',
            'typical_tools': ['quality_checker', 'fact_verifier', 'compliance_checker'],
            'example_goal': 'Ensure work meets quality and accuracy standards'
        },
        {
            'role': 'coordinator',
            'description': 'Coordinates team activities and manages workflow',
            'typical_tools': ['project_manager', 'communication_hub', 'task_tracker'],
            'example_goal': 'Ensure smooth collaboration and task completion'
        }
    ]
    
    return jsonify({
        'success': True,
        'data': roles
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=True)

