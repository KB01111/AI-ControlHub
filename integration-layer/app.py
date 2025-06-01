"""
Integration Layer Service

Handles external service integrations, webhooks, and API orchestration
for the AI-Control Hub platform.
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
import hmac
import hashlib

app = Flask(__name__)
CORS(app)

@dataclass
class ExternalService:
    """External service configuration"""
    service_id: str
    name: str
    base_url: str
    api_key: str
    webhook_secret: Optional[str]
    capabilities: List[str]
    is_active: bool

@dataclass
class Integration:
    """Integration configuration"""
    integration_id: str
    tenant_id: str
    service_id: str
    config: Dict[str, Any]
    status: str
    created_at: datetime

class IntegrationManager:
    """Manages external service integrations"""
    
    def __init__(self):
        self.services = self._initialize_services()
        self.integrations = {}
        self.webhook_handlers = {}
    
    def _initialize_services(self) -> Dict[str, ExternalService]:
        """Initialize external service configurations"""
        return {
            "pipedream": ExternalService(
                service_id="pipedream",
                name="Pipedream",
                base_url="https://api.pipedream.com/v1",
                api_key="pd_api_key_placeholder",
                webhook_secret="pd_webhook_secret",
                capabilities=["workflow_automation", "saas_integrations", "event_processing"],
                is_active=True
            ),
            "composio": ExternalService(
                service_id="composio",
                name="Composio",
                base_url="https://api.composio.dev/v1",
                api_key="composio_api_key_placeholder",
                webhook_secret="composio_webhook_secret",
                capabilities=["tool_orchestration", "action_execution", "saas_actions"],
                is_active=True
            ),
            "supabase": ExternalService(
                service_id="supabase",
                name="Supabase",
                base_url="https://your-project.supabase.co/rest/v1",
                api_key="supabase_anon_key_placeholder",
                webhook_secret=None,
                capabilities=["database", "auth", "storage", "realtime"],
                is_active=True
            ),
            "helixdb": ExternalService(
                service_id="helixdb",
                name="HelixDB",
                base_url="https://api.helix.ml/v1",
                api_key="helix_api_key_placeholder",
                webhook_secret=None,
                capabilities=["vector_storage", "embeddings", "semantic_search"],
                is_active=True
            ),
            "unstructured": ExternalService(
                service_id="unstructured",
                name="Unstructured.io",
                base_url="https://api.unstructured.io/general/v0",
                api_key="unstructured_api_key_placeholder",
                webhook_secret=None,
                capabilities=["document_processing", "text_extraction", "data_cleaning"],
                is_active=True
            ),
            "lunar": ExternalService(
                service_id="lunar",
                name="Lunar Open Banking",
                base_url="https://api.lunar.app/v1",
                api_key="lunar_api_key_placeholder",
                webhook_secret="lunar_webhook_secret",
                capabilities=["banking_data", "transaction_feeds", "account_info"],
                is_active=True
            ),
            "bokio": ExternalService(
                service_id="bokio",
                name="Bokio Accounting",
                base_url="https://api.bokio.se/v2",
                api_key="bokio_api_key_placeholder",
                webhook_secret=None,
                capabilities=["accounting", "journal_entries", "financial_data"],
                is_active=True
            )
        }
    
    async def create_integration(self, tenant_id: str, service_id: str, config: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new integration for a tenant"""
        if service_id not in self.services:
            raise ValueError(f"Service {service_id} not found")
        
        service = self.services[service_id]
        if not service.is_active:
            raise ValueError(f"Service {service_id} is not active")
        
        integration_id = str(uuid.uuid4())
        integration = Integration(
            integration_id=integration_id,
            tenant_id=tenant_id,
            service_id=service_id,
            config=config,
            status="active",
            created_at=datetime.utcnow()
        )
        
        self.integrations[integration_id] = integration
        
        # Initialize service-specific setup
        await self._setup_integration(integration)
        
        return {
            "integration_id": integration_id,
            "service": service.name,
            "status": integration.status,
            "capabilities": service.capabilities,
            "created_at": integration.created_at.isoformat()
        }
    
    async def _setup_integration(self, integration: Integration):
        """Setup service-specific integration"""
        service = self.services[integration.service_id]
        
        if integration.service_id == "pipedream":
            await self._setup_pipedream_integration(integration)
        elif integration.service_id == "composio":
            await self._setup_composio_integration(integration)
        elif integration.service_id == "supabase":
            await self._setup_supabase_integration(integration)
        # Add more service-specific setups as needed
    
    async def _setup_pipedream_integration(self, integration: Integration):
        """Setup Pipedream integration"""
        # Mock Pipedream workflow creation
        await asyncio.sleep(0.1)
        print(f"Setting up Pipedream integration for tenant {integration.tenant_id}")
    
    async def _setup_composio_integration(self, integration: Integration):
        """Setup Composio integration"""
        # Mock Composio action configuration
        await asyncio.sleep(0.1)
        print(f"Setting up Composio integration for tenant {integration.tenant_id}")
    
    async def _setup_supabase_integration(self, integration: Integration):
        """Setup Supabase integration"""
        # Mock Supabase database setup
        await asyncio.sleep(0.1)
        print(f"Setting up Supabase integration for tenant {integration.tenant_id}")
    
    async def execute_action(self, integration_id: str, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute an action through an integration"""
        if integration_id not in self.integrations:
            raise ValueError(f"Integration {integration_id} not found")
        
        integration = self.integrations[integration_id]
        service = self.services[integration.service_id]
        
        start_time = time.time()
        
        try:
            # Route to appropriate service handler
            if integration.service_id == "pipedream":
                result = await self._execute_pipedream_action(integration, action, params)
            elif integration.service_id == "composio":
                result = await self._execute_composio_action(integration, action, params)
            elif integration.service_id == "unstructured":
                result = await self._execute_unstructured_action(integration, action, params)
            elif integration.service_id == "lunar":
                result = await self._execute_lunar_action(integration, action, params)
            elif integration.service_id == "bokio":
                result = await self._execute_bokio_action(integration, action, params)
            else:
                result = await self._execute_generic_action(integration, action, params)
            
            execution_time = int((time.time() - start_time) * 1000)
            
            return {
                "success": True,
                "integration_id": integration_id,
                "service": service.name,
                "action": action,
                "result": result,
                "execution_time_ms": execution_time
            }
            
        except Exception as e:
            execution_time = int((time.time() - start_time) * 1000)
            return {
                "success": False,
                "integration_id": integration_id,
                "service": service.name,
                "action": action,
                "error": str(e),
                "execution_time_ms": execution_time
            }
    
    async def _execute_pipedream_action(self, integration: Integration, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute Pipedream workflow action"""
        await asyncio.sleep(0.2)  # Simulate API call
        
        if action == "trigger_workflow":
            return {
                "workflow_id": "wf_" + str(uuid.uuid4())[:8],
                "status": "triggered",
                "execution_url": f"https://pipedream.com/workflows/{params.get('workflow_name', 'default')}"
            }
        elif action == "list_workflows":
            return {
                "workflows": [
                    {"id": "wf_12345", "name": "Data Processing Pipeline", "status": "active"},
                    {"id": "wf_67890", "name": "Notification Handler", "status": "active"}
                ]
            }
        else:
            return {"message": f"Pipedream action {action} executed successfully"}
    
    async def _execute_composio_action(self, integration: Integration, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute Composio action"""
        await asyncio.sleep(0.15)  # Simulate API call
        
        if action == "execute_tool":
            return {
                "tool_id": params.get("tool_id", "unknown"),
                "result": f"Tool executed with params: {params}",
                "output": "Mock tool execution result"
            }
        elif action == "list_tools":
            return {
                "tools": [
                    {"id": "gmail_send", "name": "Gmail Send Email", "category": "communication"},
                    {"id": "slack_message", "name": "Slack Send Message", "category": "communication"},
                    {"id": "sheets_update", "name": "Google Sheets Update", "category": "productivity"}
                ]
            }
        else:
            return {"message": f"Composio action {action} executed successfully"}
    
    async def _execute_unstructured_action(self, integration: Integration, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute Unstructured.io document processing"""
        await asyncio.sleep(0.3)  # Simulate processing time
        
        if action == "process_document":
            return {
                "document_id": str(uuid.uuid4()),
                "extracted_text": "Mock extracted text from document",
                "metadata": {
                    "pages": 5,
                    "word_count": 1250,
                    "language": "en"
                },
                "elements": [
                    {"type": "title", "text": "Document Title"},
                    {"type": "paragraph", "text": "Document content..."}
                ]
            }
        else:
            return {"message": f"Unstructured action {action} executed successfully"}
    
    async def _execute_lunar_action(self, integration: Integration, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute Lunar Open Banking action"""
        await asyncio.sleep(0.2)  # Simulate API call
        
        if action == "get_transactions":
            return {
                "transactions": [
                    {
                        "id": "tx_001",
                        "amount": -45.67,
                        "currency": "EUR",
                        "description": "Coffee Shop Purchase",
                        "date": "2024-06-01",
                        "category": "food_drink"
                    },
                    {
                        "id": "tx_002",
                        "amount": 2500.00,
                        "currency": "EUR",
                        "description": "Salary Payment",
                        "date": "2024-06-01",
                        "category": "income"
                    }
                ],
                "total_count": 2,
                "balance": 3450.33
            }
        elif action == "get_accounts":
            return {
                "accounts": [
                    {
                        "id": "acc_001",
                        "name": "Main Account",
                        "balance": 3450.33,
                        "currency": "EUR",
                        "type": "checking"
                    }
                ]
            }
        else:
            return {"message": f"Lunar action {action} executed successfully"}
    
    async def _execute_bokio_action(self, integration: Integration, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute Bokio accounting action"""
        await asyncio.sleep(0.25)  # Simulate API call
        
        if action == "create_journal_entry":
            return {
                "journal_entry_id": "je_" + str(uuid.uuid4())[:8],
                "status": "created",
                "amount": params.get("amount", 0),
                "description": params.get("description", "Journal entry"),
                "date": datetime.utcnow().isoformat()
            }
        elif action == "get_accounts":
            return {
                "accounts": [
                    {"id": "1910", "name": "Bank Account", "balance": 15000.00},
                    {"id": "3000", "name": "Revenue", "balance": -25000.00},
                    {"id": "6000", "name": "Expenses", "balance": 8000.00}
                ]
            }
        else:
            return {"message": f"Bokio action {action} executed successfully"}
    
    async def _execute_generic_action(self, integration: Integration, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute generic action for unknown services"""
        await asyncio.sleep(0.1)
        return {
            "message": f"Generic action {action} executed",
            "params": params,
            "timestamp": datetime.utcnow().isoformat()
        }
    
    def verify_webhook_signature(self, service_id: str, payload: bytes, signature: str) -> bool:
        """Verify webhook signature"""
        if service_id not in self.services:
            return False
        
        service = self.services[service_id]
        if not service.webhook_secret:
            return True  # No signature verification required
        
        # Mock signature verification
        expected_signature = hmac.new(
            service.webhook_secret.encode(),
            payload,
            hashlib.sha256
        ).hexdigest()
        
        return hmac.compare_digest(f"sha256={expected_signature}", signature)
    
    async def handle_webhook(self, service_id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Handle incoming webhook"""
        if service_id not in self.services:
            raise ValueError(f"Service {service_id} not found")
        
        webhook_id = str(uuid.uuid4())
        timestamp = datetime.utcnow()
        
        # Process webhook based on service
        if service_id == "lunar":
            result = await self._handle_lunar_webhook(payload)
        elif service_id == "pipedream":
            result = await self._handle_pipedream_webhook(payload)
        else:
            result = await self._handle_generic_webhook(payload)
        
        return {
            "webhook_id": webhook_id,
            "service": service_id,
            "processed_at": timestamp.isoformat(),
            "result": result
        }
    
    async def _handle_lunar_webhook(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Handle Lunar webhook (e.g., new transaction)"""
        await asyncio.sleep(0.1)
        
        if payload.get("event_type") == "transaction.created":
            # Process new transaction
            transaction = payload.get("data", {})
            return {
                "action": "transaction_processed",
                "transaction_id": transaction.get("id"),
                "amount": transaction.get("amount"),
                "auto_categorized": True
            }
        
        return {"action": "webhook_processed", "event_type": payload.get("event_type")}
    
    async def _handle_pipedream_webhook(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Handle Pipedream webhook"""
        await asyncio.sleep(0.1)
        return {
            "action": "pipedream_event_processed",
            "workflow_id": payload.get("workflow_id"),
            "status": "processed"
        }
    
    async def _handle_generic_webhook(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Handle generic webhook"""
        await asyncio.sleep(0.05)
        return {
            "action": "generic_webhook_processed",
            "payload_keys": list(payload.keys())
        }

# Initialize integration manager
integration_manager = IntegrationManager()

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'integration-layer',
        'version': '1.0.0',
        'active_services': len([s for s in integration_manager.services.values() if s.is_active]),
        'total_integrations': len(integration_manager.integrations)
    })

@app.route('/services', methods=['GET'])
def list_services():
    """List available external services"""
    try:
        services = []
        for service in integration_manager.services.values():
            services.append({
                "service_id": service.service_id,
                "name": service.name,
                "capabilities": service.capabilities,
                "is_active": service.is_active
            })
        
        return jsonify({
            'success': True,
            'data': services
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/integrations', methods=['POST'])
def create_integration():
    """Create a new integration"""
    try:
        data = request.get_json()
        
        required_fields = ['tenant_id', 'service_id']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'{field} is required'
                }), 400
        
        # Create integration
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(
            integration_manager.create_integration(
                data['tenant_id'],
                data['service_id'],
                data.get('config', {})
            )
        )
        loop.close()
        
        return jsonify({
            'success': True,
            'data': result
        }), 201
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/integrations/<integration_id>/execute', methods=['POST'])
def execute_action(integration_id):
    """Execute an action through an integration"""
    try:
        data = request.get_json()
        
        if 'action' not in data:
            return jsonify({
                'success': False,
                'error': 'action is required'
            }), 400
        
        # Execute action
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(
            integration_manager.execute_action(
                integration_id,
                data['action'],
                data.get('params', {})
            )
        )
        loop.close()
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/webhooks/<service_id>', methods=['POST'])
def handle_webhook(service_id):
    """Handle incoming webhooks from external services"""
    try:
        # Verify signature if required
        signature = request.headers.get('X-Signature', '')
        if signature and not integration_manager.verify_webhook_signature(
            service_id, request.get_data(), signature
        ):
            return jsonify({
                'success': False,
                'error': 'Invalid signature'
            }), 401
        
        payload = request.get_json()
        
        # Process webhook
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(
            integration_manager.handle_webhook(service_id, payload)
        )
        loop.close()
        
        return jsonify({
            'success': True,
            'data': result
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/integrations', methods=['GET'])
def list_integrations():
    """List all integrations"""
    try:
        integrations = []
        for integration in integration_manager.integrations.values():
            service = integration_manager.services[integration.service_id]
            integrations.append({
                "integration_id": integration.integration_id,
                "tenant_id": integration.tenant_id,
                "service": {
                    "id": service.service_id,
                    "name": service.name,
                    "capabilities": service.capabilities
                },
                "status": integration.status,
                "created_at": integration.created_at.isoformat()
            })
        
        return jsonify({
            'success': True,
            'data': integrations
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=True)

