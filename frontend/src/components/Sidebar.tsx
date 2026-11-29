// React import not needed with new JSX transform
import { Shield, Activity, BarChart2, Server, LogOut } from 'lucide-react';

function Sidebar() {
  return (
    <aside className="w-72 bg-panel-bg text-white flex flex-col justify-between p-4 border-r border-low">
      {/* Logo */}
      <div className="flex items-center space-x-2 mb-6">
        <Shield className="w-6 h-6 text-accent-cyan" />
        <div>
          <h1 className="text-lg font-semibold">PhishGuard</h1>
          <p className="text-xs text-muted">AI Detection System</p>
        </div>
      </div>

      {/* Status Box */}
      <div className="flex flex-col space-y-1 text-sm mb-6">
        <div className="flex items-center">
          <span className="w-2 h-2 mr-2 bg-accent-green rounded-full"></span>
          <span>ML Engine Active</span>
        </div>
        <div className="flex items-center">
          <span className="w-2 h-2 mr-2 bg-accent-cyan rounded-full"></span>
          <span>RF+XGBoost Ensemble Ready</span>
        </div>
      </div>

      {/* Nav List */}
      <nav className="flex-1 space-y-2">
        <a href="/dashboard" className="flex items-center px-3 py-2 rounded-lg bg-accent-cyan bg-opacity-20 text-accent-cyan font-medium">
          <BarChart2 className="w-5 h-5 mr-2" />
          Dashboard
        </a>
        <a href="#" className="flex items-center px-3 py-2 rounded-lg hover:bg-accent-cyan hover:bg-opacity-10">
          <Activity className="w-5 h-5 mr-2" />
          Live Monitor
        </a>
        <a href="#" className="flex items-center px-3 py-2 rounded-lg hover:bg-accent-cyan hover:bg-opacity-10">
          <Server className="w-5 h-5 mr-2" />
          Bulk Scanner
        </a>
        <a href="#" className="flex items-center px-3 py-2 rounded-lg hover:bg-accent-cyan hover:bg-opacity-10">
          <BarChart2 className="w-5 h-5 mr-2" />
          Model Stats
        </a>
        <a href="#" className="flex items-center px-3 py-2 rounded-lg hover:bg-accent-cyan hover:bg-opacity-10">
          <LogOut className="w-5 h-5 mr-2" />
          Threat Logs
        </a>
      </nav>

      {/* Session Stats Card */}
      <div className="card bg-panel-bg-alt mt-6">
        <h2 className="text-sm font-medium mb-2">Session Stats</h2>
        <div className="flex justify-between text-lg font-semibold">
          <div>
            <span className="block text-accent-green">0</span>
            <span className="text-xs text-muted">Scanned</span>
          </div>
          <div>
            <span className="block text-accent-red">0</span>
            <span className="text-xs text-muted">Threats</span>
          </div>
        </div>
      </div>
    </aside>
  );
}

export default Sidebar;
