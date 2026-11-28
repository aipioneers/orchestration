export default function DashboardPage() {
  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-8">
          AI Agent Orchestration Platform
        </h1>
        
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {/* Agents Card */}
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-xl font-semibold text-gray-900 mb-4">Agents</h2>
            <p className="text-gray-600 mb-4">Manage and monitor AI agents</p>
            <a href="/agents" className="text-primary-600 hover:text-primary-700 font-medium">
              View Agents →
            </a>
          </div>

          {/* Workflows Card */}
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-xl font-semibold text-gray-900 mb-4">Workflows</h2>
            <p className="text-gray-600 mb-4">Compose multi-agent workflows</p>
            <a href="/workflows" className="text-primary-600 hover:text-primary-700 font-medium">
              View Workflows →
            </a>
          </div>

          {/* Monitoring Card */}
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-xl font-semibold text-gray-900 mb-4">Monitoring</h2>
            <p className="text-gray-600 mb-4">Real-time observability</p>
            <a href="/monitoring" className="text-primary-600 hover:text-primary-700 font-medium">
              View Monitoring →
            </a>
          </div>
        </div>
      </div>
    </div>
  );
}
