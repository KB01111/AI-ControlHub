#!/bin/bash

# AI-Control Hub Deployment Script
# This script deploys the complete AI-Control Hub platform

set -e

echo "🚀 Starting AI-Control Hub Deployment..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Docker and Docker Compose are installed
check_dependencies() {
    print_status "Checking dependencies..."
    
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed. Please install Docker first."
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        print_error "Docker Compose is not installed. Please install Docker Compose first."
        exit 1
    fi
    
    print_success "Dependencies check passed"
}

# Create necessary directories
create_directories() {
    print_status "Creating necessary directories..."
    
    mkdir -p deployment/ssl
    mkdir -p deployment/logs
    mkdir -p deployment/backups
    mkdir -p monitoring/prometheus
    mkdir -p monitoring/grafana/dashboards
    mkdir -p monitoring/grafana/datasources
    
    print_success "Directories created"
}

# Generate configuration files
generate_configs() {
    print_status "Generating configuration files..."
    
    # Create Prometheus configuration
    cat > monitoring/prometheus.yml << EOF
global:
  scrape_interval: 15s
  evaluation_interval: 15s

rule_files:
  # - "first_rules.yml"
  # - "second_rules.yml"

scrape_configs:
  - job_name: 'prometheus'
    static_configs:
      - targets: ['localhost:9090']

  - job_name: 'ai-control-hub-backend'
    static_configs:
      - targets: ['backend:5000']
    metrics_path: '/metrics'

  - job_name: 'ai-control-hub-meta-supervisor'
    static_configs:
      - targets: ['meta-supervisor:8000']
    metrics_path: '/metrics'

  - job_name: 'ai-control-hub-monitoring'
    static_configs:
      - targets: ['monitoring:8000']
    metrics_path: '/metrics'
EOF

    # Create Grafana datasource configuration
    cat > monitoring/grafana/datasources/prometheus.yml << EOF
apiVersion: 1

datasources:
  - name: Prometheus
    type: prometheus
    access: proxy
    url: http://prometheus:9090
    isDefault: true
EOF

    # Create basic Grafana dashboard
    cat > monitoring/grafana/dashboards/ai-control-hub.json << EOF
{
  "dashboard": {
    "id": null,
    "title": "AI-Control Hub Dashboard",
    "tags": ["ai-control-hub"],
    "timezone": "browser",
    "panels": [
      {
        "id": 1,
        "title": "Service Health",
        "type": "stat",
        "targets": [
          {
            "expr": "up",
            "legendFormat": "{{job}}"
          }
        ],
        "gridPos": {"h": 8, "w": 12, "x": 0, "y": 0}
      }
    ],
    "time": {
      "from": "now-1h",
      "to": "now"
    },
    "refresh": "5s"
  }
}
EOF

    print_success "Configuration files generated"
}

# Build and start services
start_services() {
    print_status "Building and starting services..."
    
    # Stop any existing services
    docker-compose down --remove-orphans
    
    # Build and start all services
    docker-compose up --build -d
    
    print_success "Services started"
}

# Wait for services to be healthy
wait_for_services() {
    print_status "Waiting for services to be healthy..."
    
    local services=("postgres" "redis" "backend" "meta-supervisor" "frontend")
    local max_attempts=30
    local attempt=0
    
    for service in "${services[@]}"; do
        print_status "Checking $service..."
        attempt=0
        
        while [ $attempt -lt $max_attempts ]; do
            if docker-compose ps $service | grep -q "healthy\|Up"; then
                print_success "$service is ready"
                break
            fi
            
            attempt=$((attempt + 1))
            print_status "Waiting for $service... (attempt $attempt/$max_attempts)"
            sleep 10
        done
        
        if [ $attempt -eq $max_attempts ]; then
            print_error "$service failed to start properly"
            docker-compose logs $service
            exit 1
        fi
    done
    
    print_success "All core services are healthy"
}

# Test the deployment
test_deployment() {
    print_status "Testing deployment..."
    
    # Test backend health
    if curl -f http://localhost:5000/health > /dev/null 2>&1; then
        print_success "Backend health check passed"
    else
        print_error "Backend health check failed"
        return 1
    fi
    
    # Test meta-supervisor health
    if curl -f http://localhost:8005/health > /dev/null 2>&1; then
        print_success "Meta-Supervisor health check passed"
    else
        print_error "Meta-Supervisor health check failed"
        return 1
    fi
    
    # Test frontend accessibility
    if curl -f http://localhost:3000 > /dev/null 2>&1; then
        print_success "Frontend accessibility check passed"
    else
        print_warning "Frontend may still be starting up"
    fi
    
    print_success "Deployment tests completed"
}

# Show deployment status
show_status() {
    print_status "Deployment Status:"
    echo ""
    echo "🌐 Frontend:           http://localhost:3000"
    echo "🔧 Backend API:        http://localhost:5000"
    echo "🧠 Meta-Supervisor:    http://localhost:8005"
    echo "📊 Monitoring:         http://localhost:8008"
    echo "📈 Grafana:            http://localhost:3001 (admin/admin)"
    echo "🔍 Prometheus:         http://localhost:9090"
    echo ""
    echo "🐳 Docker Services:"
    docker-compose ps
    echo ""
    print_success "AI-Control Hub is now running!"
    echo ""
    echo "To stop the services, run: docker-compose down"
    echo "To view logs, run: docker-compose logs -f [service-name]"
}

# Main deployment flow
main() {
    echo "╔══════════════════════════════════════════════════════════════╗"
    echo "║                    AI-Control Hub Deployment                 ║"
    echo "║              Multi-Tenant AI Orchestration Platform         ║"
    echo "╚══════════════════════════════════════════════════════════════╝"
    echo ""
    
    check_dependencies
    create_directories
    generate_configs
    start_services
    wait_for_services
    test_deployment
    show_status
}

# Handle script arguments
case "${1:-}" in
    "start")
        main
        ;;
    "stop")
        print_status "Stopping AI-Control Hub..."
        docker-compose down
        print_success "AI-Control Hub stopped"
        ;;
    "restart")
        print_status "Restarting AI-Control Hub..."
        docker-compose down
        main
        ;;
    "logs")
        docker-compose logs -f "${2:-}"
        ;;
    "status")
        docker-compose ps
        ;;
    "clean")
        print_warning "This will remove all containers, networks, and volumes!"
        read -p "Are you sure? (y/N): " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            docker-compose down -v --remove-orphans
            docker system prune -f
            print_success "Cleanup completed"
        fi
        ;;
    *)
        echo "Usage: $0 {start|stop|restart|logs [service]|status|clean}"
        echo ""
        echo "Commands:"
        echo "  start    - Deploy the complete AI-Control Hub platform"
        echo "  stop     - Stop all services"
        echo "  restart  - Restart all services"
        echo "  logs     - View logs (optionally for specific service)"
        echo "  status   - Show status of all services"
        echo "  clean    - Remove all containers, networks, and volumes"
        exit 1
        ;;
esac

