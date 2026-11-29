// React import not needed with new JSX transform
import { Shield, Dot } from 'lucide-react';

function Header() {
  return (
    <header className="flex items-center justify-between px-6 py-4 bg-panel-bg border-b border-low">
      <div>
        <h1 className="text-2xl font-bold flex items-center">
          <Shield className="w-6 h-6 mr-2 text-accent-cyan" />
          Security Dashboard
        </h1>
        <p className="text-sm text-muted">Real-time phishing detection &amp; threat intelligence</p>
      </div>
      <div className="flex items-center space-x-2">
        <span className="flex items-center px-3 py-1 bg-accent-green bg-opacity-20 text-accent-green rounded-full text-sm font-medium">
          <Dot className="w-3 h-3 mr-1 fill-accent-green" /> System Active
        </span>
      </div>
    </header>
  );
}

export default Header;
