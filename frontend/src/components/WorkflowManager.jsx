import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'

export function WorkflowManager({ currentTenant }) {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900 dark:text-white">Workflow Manager</h1>
        <p className="text-gray-600 dark:text-gray-400 mt-2">
          Create and manage AI workflows for tenant: {currentTenant}
        </p>
      </div>
      
      <Card>
        <CardHeader>
          <CardTitle>Workflow Management</CardTitle>
          <CardDescription>
            This section will contain workflow creation, editing, and management tools.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <p className="text-gray-600">Workflow management interface coming soon...</p>
        </CardContent>
      </Card>
    </div>
  )
}

