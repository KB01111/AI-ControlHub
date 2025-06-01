import { useState, useEffect } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Progress } from '@/components/ui/progress'
import { 
  Activity, 
  Cpu, 
  Database, 
  TrendingUp, 
  Users, 
  Workflow,
  Clock,
  CheckCircle,
  AlertCircle,
  XCircle,
  Play,
  Pause
} from 'lucide-react'
import {
  LineChart,
  Line,
  AreaChart,
  Area,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer
} from 'recharts'

const executionData = [
  { time: '00:00', langgraph: 12, crewai: 8, mastra: 15, julep: 5, mindsdb: 3 },
  { time: '04:00', langgraph: 18, crewai: 12, mastra: 22, julep: 8, mindsdb: 6 },
  { time: '08:00', langgraph: 35, crewai: 28, mastra: 31, julep: 15, mindsdb: 12 },
  { time: '12:00', langgraph: 42, crewai: 35, mastra: 38, julep: 22, mindsdb: 18 },
  { time: '16:00', langgraph: 38, crewai: 32, mastra: 35, julep: 20, mindsdb: 15 },
  { time: '20:00', langgraph: 25, crewai: 20, mastra: 28, julep: 12, mindsdb: 8 },
]

const performanceData = [
  { name: 'LangGraph', value: 95, color: '#3b82f6' },
  { name: 'CrewAI', value: 92, color: '#10b981' },
  { name: 'Mastra', value: 94, color: '#f59e0b' },
  { name: 'Julep', value: 98, color: '#8b5cf6' },
  { name: 'MindsDB', value: 89, color: '#ef4444' },
]

const costData = [
  { month: 'Jan', cost: 1250 },
  { month: 'Feb', cost: 1380 },
  { month: 'Mar', cost: 1520 },
  { month: 'Apr', cost: 1420 },
  { month: 'May', cost: 1680 },
  { month: 'Jun', cost: 1750 },
]

export function Dashboard({ currentTenant }) {
  const [stats, setStats] = useState({
    totalWorkflows: 247,
    activeExecutions: 23,
    totalExecutions: 15678,
    successRate: 94.2,
    avgExecutionTime: 2340,
    totalCost: 1750.45
  })

  const [recentExecutions, setRecentExecutions] = useState([
    {
      id: 'exec-001',
      workflow: 'Customer Data Analysis',
      engine: 'CrewAI',
      status: 'completed',
      duration: '2.3s',
      cost: '$0.0045',
      timestamp: '2 min ago'
    },
    {
      id: 'exec-002',
      workflow: 'Document Processing',
      engine: 'LangGraph',
      status: 'running',
      duration: '1.8s',
      cost: '$0.0032',
      timestamp: '5 min ago'
    },
    {
      id: 'exec-003',
      workflow: 'Batch ML Training',
      engine: 'Julep',
      status: 'completed',
      duration: '45.2s',
      cost: '$0.0234',
      timestamp: '8 min ago'
    },
    {
      id: 'exec-004',
      workflow: 'Time Series Forecast',
      engine: 'MindsDB',
      status: 'failed',
      duration: '3.1s',
      cost: '$0.0012',
      timestamp: '12 min ago'
    },
    {
      id: 'exec-005',
      workflow: 'State Machine Flow',
      engine: 'Mastra',
      status: 'completed',
      duration: '1.9s',
      cost: '$0.0028',
      timestamp: '15 min ago'
    }
  ])

  const getStatusIcon = (status) => {
    switch (status) {
      case 'completed':
        return <CheckCircle className="h-4 w-4 text-green-500" />
      case 'running':
        return <Play className="h-4 w-4 text-blue-500" />
      case 'failed':
        return <XCircle className="h-4 w-4 text-red-500" />
      case 'paused':
        return <Pause className="h-4 w-4 text-yellow-500" />
      default:
        return <Clock className="h-4 w-4 text-gray-500" />
    }
  }

  const getStatusBadge = (status) => {
    const variants = {
      completed: 'default',
      running: 'secondary',
      failed: 'destructive',
      paused: 'outline'
    }
    return <Badge variant={variants[status] || 'outline'}>{status}</Badge>
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900 dark:text-white">Dashboard</h1>
        <p className="text-gray-600 dark:text-gray-400 mt-2">
          Overview of your AI-Control Hub for tenant: <span className="font-medium">{currentTenant}</span>
        </p>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Workflows</CardTitle>
            <Workflow className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{stats.totalWorkflows}</div>
            <p className="text-xs text-muted-foreground">
              +12% from last month
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Active Executions</CardTitle>
            <Activity className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{stats.activeExecutions}</div>
            <p className="text-xs text-muted-foreground">
              Real-time running workflows
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Success Rate</CardTitle>
            <TrendingUp className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{stats.successRate}%</div>
            <Progress value={stats.successRate} className="mt-2" />
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Monthly Cost</CardTitle>
            <Database className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">${stats.totalCost}</div>
            <p className="text-xs text-muted-foreground">
              +8% from last month
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Execution Trends */}
        <Card>
          <CardHeader>
            <CardTitle>Execution Trends by Engine</CardTitle>
            <CardDescription>
              Number of executions over the last 24 hours
            </CardDescription>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <AreaChart data={executionData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="time" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Area type="monotone" dataKey="langgraph" stackId="1" stroke="#3b82f6" fill="#3b82f6" fillOpacity={0.6} />
                <Area type="monotone" dataKey="crewai" stackId="1" stroke="#10b981" fill="#10b981" fillOpacity={0.6} />
                <Area type="monotone" dataKey="mastra" stackId="1" stroke="#f59e0b" fill="#f59e0b" fillOpacity={0.6} />
                <Area type="monotone" dataKey="julep" stackId="1" stroke="#8b5cf6" fill="#8b5cf6" fillOpacity={0.6} />
                <Area type="monotone" dataKey="mindsdb" stackId="1" stroke="#ef4444" fill="#ef4444" fillOpacity={0.6} />
              </AreaChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        {/* Engine Performance */}
        <Card>
          <CardHeader>
            <CardTitle>Engine Performance</CardTitle>
            <CardDescription>
              Success rate by runtime engine
            </CardDescription>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={performanceData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis domain={[80, 100]} />
                <Tooltip />
                <Bar dataKey="value" fill="#3b82f6" />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </div>

      {/* Recent Executions and Cost Trends */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Recent Executions */}
        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle>Recent Executions</CardTitle>
            <CardDescription>
              Latest workflow executions across all engines
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {recentExecutions.map((execution) => (
                <div key={execution.id} className="flex items-center justify-between p-3 border rounded-lg">
                  <div className="flex items-center space-x-3">
                    {getStatusIcon(execution.status)}
                    <div>
                      <p className="font-medium">{execution.workflow}</p>
                      <p className="text-sm text-gray-500">
                        {execution.engine} • {execution.duration} • {execution.cost}
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center space-x-2">
                    {getStatusBadge(execution.status)}
                    <span className="text-sm text-gray-500">{execution.timestamp}</span>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        {/* Cost Trends */}
        <Card>
          <CardHeader>
            <CardTitle>Cost Trends</CardTitle>
            <CardDescription>
              Monthly spending over time
            </CardDescription>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={200}>
              <LineChart data={costData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="month" />
                <YAxis />
                <Tooltip formatter={(value) => [`$${value}`, 'Cost']} />
                <Line type="monotone" dataKey="cost" stroke="#3b82f6" strokeWidth={2} />
              </LineChart>
            </ResponsiveContainer>
            
            <div className="mt-4 space-y-2">
              <div className="flex justify-between text-sm">
                <span>Current Month</span>
                <span className="font-medium">${stats.totalCost}</span>
              </div>
              <div className="flex justify-between text-sm">
                <span>Avg. per Execution</span>
                <span className="font-medium">$0.0089</span>
              </div>
              <div className="flex justify-between text-sm">
                <span>Projected</span>
                <span className="font-medium text-blue-600">$1,890</span>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}

