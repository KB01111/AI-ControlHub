"""
Observability and Monitoring Service

Comprehensive monitoring, metrics collection, logging, and alerting
for the AI-Control Hub platform.
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import uuid
import json
import time
from datetime import datetime, timedelta
import asyncio
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from collections import defaultdict, deque
import threading
import random

app = Flask(__name__)
CORS(app)

@dataclass
class Metric:
    """Metric data structure"""
    name: str
    value: float
    timestamp: datetime
    labels: Dict[str, str]
    metric_type: str  # counter, gauge, histogram

@dataclass
class LogEntry:
    """Log entry structure"""
    timestamp: datetime
    level: str
    service: str
    message: str
    metadata: Dict[str, Any]
    trace_id: Optional[str] = None

@dataclass
class Alert:
    """Alert configuration"""
    alert_id: str
    name: str
    condition: str
    threshold: float
    severity: str
    is_active: bool
    last_triggered: Optional[datetime] = None

@dataclass
class HealthCheck:
    """Health check result"""
    service: str
    status: str
    response_time_ms: float
    timestamp: datetime
    details: Dict[str, Any]

class MetricsCollector:
    """Collects and stores metrics from all services"""
    
    def __init__(self):
        self.metrics = defaultdict(lambda: deque(maxlen=1000))  # Store last 1000 metrics per name
        self.counters = defaultdict(float)
        self.gauges = defaultdict(float)
        self.histograms = defaultdict(list)
    
    def record_metric(self, metric: Metric):
        """Record a metric"""
        self.metrics[metric.name].append(metric)
        
        if metric.metric_type == "counter":
            self.counters[metric.name] += metric.value
        elif metric.metric_type == "gauge":
            self.gauges[metric.name] = metric.value
        elif metric.metric_type == "histogram":
            self.histograms[metric.name].append(metric.value)
            # Keep only last 100 values for histograms
            if len(self.histograms[metric.name]) > 100:
                self.histograms[metric.name] = self.histograms[metric.name][-100:]
    
    def get_metrics(self, name: str, start_time: Optional[datetime] = None, end_time: Optional[datetime] = None) -> List[Metric]:
        """Get metrics by name and time range"""
        metrics = list(self.metrics[name])
        
        if start_time or end_time:
            filtered_metrics = []
            for metric in metrics:
                if start_time and metric.timestamp < start_time:
                    continue
                if end_time and metric.timestamp > end_time:
                    continue
                filtered_metrics.append(metric)
            return filtered_metrics
        
        return metrics
    
    def get_current_values(self) -> Dict[str, Any]:
        """Get current metric values"""
        return {
            "counters": dict(self.counters),
            "gauges": dict(self.gauges),
            "histograms": {name: {
                "count": len(values),
                "avg": sum(values) / len(values) if values else 0,
                "min": min(values) if values else 0,
                "max": max(values) if values else 0
            } for name, values in self.histograms.items()}
        }

class LogManager:
    """Manages application logs"""
    
    def __init__(self):
        self.logs = deque(maxlen=10000)  # Store last 10,000 log entries
        self.log_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
    
    def add_log(self, log_entry: LogEntry):
        """Add a log entry"""
        self.logs.append(log_entry)
    
    def get_logs(self, 
                 service: Optional[str] = None,
                 level: Optional[str] = None,
                 start_time: Optional[datetime] = None,
                 end_time: Optional[datetime] = None,
                 limit: int = 100) -> List[LogEntry]:
        """Get logs with filtering"""
        filtered_logs = []
        
        for log in reversed(self.logs):  # Most recent first
            if service and log.service != service:
                continue
            if level and log.level != level:
                continue
            if start_time and log.timestamp < start_time:
                continue
            if end_time and log.timestamp > end_time:
                continue
            
            filtered_logs.append(log)
            
            if len(filtered_logs) >= limit:
                break
        
        return filtered_logs

class AlertManager:
    """Manages alerts and notifications"""
    
    def __init__(self):
        self.alerts = {}
        self.alert_history = deque(maxlen=1000)
    
    def create_alert(self, alert: Alert):
        """Create a new alert"""
        self.alerts[alert.alert_id] = alert
    
    def check_alerts(self, metrics: Dict[str, Any]):
        """Check if any alerts should be triggered"""
        triggered_alerts = []
        
        for alert in self.alerts.values():
            if not alert.is_active:
                continue
            
            # Simple threshold checking (can be extended)
            if self._evaluate_alert_condition(alert, metrics):
                if not alert.last_triggered or \
                   (datetime.utcnow() - alert.last_triggered).seconds > 300:  # 5 min cooldown
                    alert.last_triggered = datetime.utcnow()
                    triggered_alerts.append(alert)
                    
                    # Add to history
                    self.alert_history.append({
                        "alert_id": alert.alert_id,
                        "name": alert.name,
                        "severity": alert.severity,
                        "triggered_at": alert.last_triggered.isoformat(),
                        "condition": alert.condition
                    })
        
        return triggered_alerts
    
    def _evaluate_alert_condition(self, alert: Alert, metrics: Dict[str, Any]) -> bool:
        """Evaluate if alert condition is met"""
        # Simple condition evaluation - can be extended with proper expression parser
        try:
            if "error_rate" in alert.condition:
                error_rate = metrics.get("gauges", {}).get("error_rate", 0)
                return error_rate > alert.threshold
            elif "response_time" in alert.condition:
                response_time = metrics.get("gauges", {}).get("avg_response_time", 0)
                return response_time > alert.threshold
            elif "cpu_usage" in alert.condition:
                cpu_usage = metrics.get("gauges", {}).get("cpu_usage", 0)
                return cpu_usage > alert.threshold
        except:
            pass
        
        return False

class HealthMonitor:
    """Monitors health of all services"""
    
    def __init__(self):
        self.health_checks = deque(maxlen=1000)
        self.service_endpoints = {
            "backend": "http://localhost:5000/health",
            "meta-supervisor": "http://localhost:8000/health",
            "data-pipeline": "http://localhost:8001/health",
            "integration-layer": "http://localhost:8002/health",
            "langgraph": "http://localhost:8003/health",
            "crewai": "http://localhost:8004/health",
            "mastra": "http://localhost:8005/health",
            "julep": "http://localhost:8006/health",
            "mindsdb": "http://localhost:8007/health"
        }
    
    async def check_service_health(self, service: str) -> HealthCheck:
        """Check health of a specific service"""
        start_time = time.time()
        
        try:
            # Mock health check - in production, make actual HTTP requests
            await asyncio.sleep(random.uniform(0.01, 0.1))  # Simulate network delay
            
            # Simulate occasional failures
            if random.random() < 0.05:  # 5% failure rate
                raise Exception("Service temporarily unavailable")
            
            response_time = (time.time() - start_time) * 1000
            
            health_check = HealthCheck(
                service=service,
                status="healthy",
                response_time_ms=response_time,
                timestamp=datetime.utcnow(),
                details={
                    "version": "1.0.0",
                    "uptime": random.randint(3600, 86400),  # 1 hour to 1 day
                    "memory_usage": random.uniform(0.3, 0.8),
                    "cpu_usage": random.uniform(0.1, 0.6)
                }
            )
            
        except Exception as e:
            response_time = (time.time() - start_time) * 1000
            health_check = HealthCheck(
                service=service,
                status="unhealthy",
                response_time_ms=response_time,
                timestamp=datetime.utcnow(),
                details={"error": str(e)}
            )
        
        self.health_checks.append(health_check)
        return health_check
    
    async def check_all_services(self) -> List[HealthCheck]:
        """Check health of all services"""
        tasks = []
        for service in self.service_endpoints.keys():
            tasks.append(self.check_service_health(service))
        
        return await asyncio.gather(*tasks)
    
    def get_service_status(self, service: str) -> Dict[str, Any]:
        """Get current status of a service"""
        recent_checks = [hc for hc in self.health_checks if hc.service == service]
        if not recent_checks:
            return {"status": "unknown", "last_check": None}
        
        latest_check = max(recent_checks, key=lambda x: x.timestamp)
        
        # Calculate uptime percentage over last hour
        one_hour_ago = datetime.utcnow() - timedelta(hours=1)
        recent_checks_hour = [hc for hc in recent_checks if hc.timestamp > one_hour_ago]
        
        if recent_checks_hour:
            healthy_checks = len([hc for hc in recent_checks_hour if hc.status == "healthy"])
            uptime_percentage = (healthy_checks / len(recent_checks_hour)) * 100
        else:
            uptime_percentage = 0
        
        return {
            "status": latest_check.status,
            "last_check": latest_check.timestamp.isoformat(),
            "response_time_ms": latest_check.response_time_ms,
            "uptime_percentage": uptime_percentage,
            "details": latest_check.details
        }

class ObservabilityManager:
    """Main observability manager"""
    
    def __init__(self):
        self.metrics_collector = MetricsCollector()
        self.log_manager = LogManager()
        self.alert_manager = AlertManager()
        self.health_monitor = HealthMonitor()
        
        # Initialize default alerts
        self._setup_default_alerts()
        
        # Start background monitoring
        self._start_background_monitoring()
    
    def _setup_default_alerts(self):
        """Setup default alerts"""
        default_alerts = [
            Alert(
                alert_id="high_error_rate",
                name="High Error Rate",
                condition="error_rate > threshold",
                threshold=5.0,  # 5% error rate
                severity="warning",
                is_active=True
            ),
            Alert(
                alert_id="high_response_time",
                name="High Response Time",
                condition="response_time > threshold",
                threshold=1000.0,  # 1 second
                severity="warning",
                is_active=True
            ),
            Alert(
                alert_id="service_down",
                name="Service Down",
                condition="service_status == unhealthy",
                threshold=1.0,
                severity="critical",
                is_active=True
            )
        ]
        
        for alert in default_alerts:
            self.alert_manager.create_alert(alert)
    
    def _start_background_monitoring(self):
        """Start background monitoring tasks"""
        def monitor_loop():
            while True:
                try:
                    # Generate mock metrics
                    self._generate_mock_metrics()
                    
                    # Check alerts
                    current_metrics = self.metrics_collector.get_current_values()
                    triggered_alerts = self.alert_manager.check_alerts(current_metrics)
                    
                    if triggered_alerts:
                        for alert in triggered_alerts:
                            self.log_manager.add_log(LogEntry(
                                timestamp=datetime.utcnow(),
                                level="WARNING",
                                service="observability",
                                message=f"Alert triggered: {alert.name}",
                                metadata={"alert_id": alert.alert_id, "severity": alert.severity}
                            ))
                    
                    time.sleep(30)  # Check every 30 seconds
                except Exception as e:
                    print(f"Monitoring error: {e}")
                    time.sleep(60)
        
        # Start monitoring in background thread
        monitor_thread = threading.Thread(target=monitor_loop, daemon=True)
        monitor_thread.start()
    
    def _generate_mock_metrics(self):
        """Generate mock metrics for demonstration"""
        now = datetime.utcnow()
        
        # System metrics
        self.metrics_collector.record_metric(Metric(
            name="cpu_usage",
            value=random.uniform(20, 80),
            timestamp=now,
            labels={"service": "system"},
            metric_type="gauge"
        ))
        
        self.metrics_collector.record_metric(Metric(
            name="memory_usage",
            value=random.uniform(40, 90),
            timestamp=now,
            labels={"service": "system"},
            metric_type="gauge"
        ))
        
        # Application metrics
        self.metrics_collector.record_metric(Metric(
            name="request_count",
            value=random.randint(1, 10),
            timestamp=now,
            labels={"service": "backend", "endpoint": "/api/workflows"},
            metric_type="counter"
        ))
        
        self.metrics_collector.record_metric(Metric(
            name="response_time",
            value=random.uniform(50, 500),
            timestamp=now,
            labels={"service": "meta-supervisor"},
            metric_type="histogram"
        ))
        
        self.metrics_collector.record_metric(Metric(
            name="error_rate",
            value=random.uniform(0, 3),
            timestamp=now,
            labels={"service": "runtime-engines"},
            metric_type="gauge"
        ))

# Initialize observability manager
observability_manager = ObservabilityManager()

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'observability',
        'version': '1.0.0',
        'metrics_count': sum(len(metrics) for metrics in observability_manager.metrics_collector.metrics.values()),
        'logs_count': len(observability_manager.log_manager.logs),
        'alerts_count': len(observability_manager.alert_manager.alerts)
    })

@app.route('/metrics', methods=['GET'])
def get_metrics():
    """Get current metrics"""
    try:
        metric_name = request.args.get('name')
        start_time_str = request.args.get('start_time')
        end_time_str = request.args.get('end_time')
        
        start_time = datetime.fromisoformat(start_time_str) if start_time_str else None
        end_time = datetime.fromisoformat(end_time_str) if end_time_str else None
        
        if metric_name:
            metrics = observability_manager.metrics_collector.get_metrics(metric_name, start_time, end_time)
            return jsonify({
                'success': True,
                'data': [asdict(metric) for metric in metrics]
            })
        else:
            current_values = observability_manager.metrics_collector.get_current_values()
            return jsonify({
                'success': True,
                'data': current_values
            })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/metrics', methods=['POST'])
def record_metric():
    """Record a new metric"""
    try:
        data = request.get_json()
        
        required_fields = ['name', 'value', 'metric_type']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'{field} is required'
                }), 400
        
        metric = Metric(
            name=data['name'],
            value=float(data['value']),
            timestamp=datetime.utcnow(),
            labels=data.get('labels', {}),
            metric_type=data['metric_type']
        )
        
        observability_manager.metrics_collector.record_metric(metric)
        
        return jsonify({
            'success': True,
            'message': 'Metric recorded successfully'
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/logs', methods=['GET'])
def get_logs():
    """Get logs with filtering"""
    try:
        service = request.args.get('service')
        level = request.args.get('level')
        start_time_str = request.args.get('start_time')
        end_time_str = request.args.get('end_time')
        limit = int(request.args.get('limit', 100))
        
        start_time = datetime.fromisoformat(start_time_str) if start_time_str else None
        end_time = datetime.fromisoformat(end_time_str) if end_time_str else None
        
        logs = observability_manager.log_manager.get_logs(
            service=service,
            level=level,
            start_time=start_time,
            end_time=end_time,
            limit=limit
        )
        
        return jsonify({
            'success': True,
            'data': [asdict(log) for log in logs]
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/logs', methods=['POST'])
def add_log():
    """Add a log entry"""
    try:
        data = request.get_json()
        
        required_fields = ['level', 'service', 'message']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'{field} is required'
                }), 400
        
        log_entry = LogEntry(
            timestamp=datetime.utcnow(),
            level=data['level'],
            service=data['service'],
            message=data['message'],
            metadata=data.get('metadata', {}),
            trace_id=data.get('trace_id')
        )
        
        observability_manager.log_manager.add_log(log_entry)
        
        return jsonify({
            'success': True,
            'message': 'Log entry added successfully'
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/health-checks', methods=['GET'])
def get_health_checks():
    """Get health status of all services"""
    try:
        service = request.args.get('service')
        
        if service:
            status = observability_manager.health_monitor.get_service_status(service)
            return jsonify({
                'success': True,
                'data': {service: status}
            })
        else:
            # Get status for all services
            all_status = {}
            for service_name in observability_manager.health_monitor.service_endpoints.keys():
                all_status[service_name] = observability_manager.health_monitor.get_service_status(service_name)
            
            return jsonify({
                'success': True,
                'data': all_status
            })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/health-checks/run', methods=['POST'])
def run_health_checks():
    """Run health checks for all services"""
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        health_checks = loop.run_until_complete(
            observability_manager.health_monitor.check_all_services()
        )
        loop.close()
        
        return jsonify({
            'success': True,
            'data': [asdict(hc) for hc in health_checks]
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/alerts', methods=['GET'])
def get_alerts():
    """Get all alerts"""
    try:
        alerts = []
        for alert in observability_manager.alert_manager.alerts.values():
            alerts.append(asdict(alert))
        
        return jsonify({
            'success': True,
            'data': alerts
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/alerts', methods=['POST'])
def create_alert():
    """Create a new alert"""
    try:
        data = request.get_json()
        
        required_fields = ['name', 'condition', 'threshold', 'severity']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'{field} is required'
                }), 400
        
        alert = Alert(
            alert_id=str(uuid.uuid4()),
            name=data['name'],
            condition=data['condition'],
            threshold=float(data['threshold']),
            severity=data['severity'],
            is_active=data.get('is_active', True)
        )
        
        observability_manager.alert_manager.create_alert(alert)
        
        return jsonify({
            'success': True,
            'data': asdict(alert)
        }), 201
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/alerts/history', methods=['GET'])
def get_alert_history():
    """Get alert history"""
    try:
        limit = int(request.args.get('limit', 100))
        history = list(observability_manager.alert_manager.alert_history)[-limit:]
        
        return jsonify({
            'success': True,
            'data': history
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/dashboard', methods=['GET'])
def get_dashboard_data():
    """Get comprehensive dashboard data"""
    try:
        # Get current metrics
        current_metrics = observability_manager.metrics_collector.get_current_values()
        
        # Get service health
        service_health = {}
        for service_name in observability_manager.health_monitor.service_endpoints.keys():
            service_health[service_name] = observability_manager.health_monitor.get_service_status(service_name)
        
        # Get recent logs
        recent_logs = observability_manager.log_manager.get_logs(limit=50)
        
        # Get recent alerts
        recent_alert_history = list(observability_manager.alert_manager.alert_history)[-10:]
        
        dashboard_data = {
            "metrics": current_metrics,
            "service_health": service_health,
            "recent_logs": [asdict(log) for log in recent_logs],
            "recent_alerts": recent_alert_history,
            "summary": {
                "total_services": len(service_health),
                "healthy_services": len([s for s in service_health.values() if s["status"] == "healthy"]),
                "total_alerts": len(observability_manager.alert_manager.alerts),
                "active_alerts": len([a for a in observability_manager.alert_manager.alerts.values() if a.is_active]),
                "log_entries_last_hour": len([log for log in recent_logs if 
                    (datetime.utcnow() - log.timestamp).seconds < 3600])
            }
        }
        
        return jsonify({
            'success': True,
            'data': dashboard_data
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=True)

