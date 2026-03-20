import React from 'react';

export class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false, error: null, errorInfo: null };
  }

  static getDerivedStateFromError(error) {
    return { hasError: true, error };
  }

  componentDidCatch(error, errorInfo) {
    console.error("ErrorBoundary caught an error", error, errorInfo);
    this.setState({ errorInfo });
  }

  render() {
    if (this.state.hasError) {
      return (
        <div style={{ padding: '2rem', background: '#222', color: 'white', minHeight: '100vh' }}>
          <h1 style={{ color: '#ff6b6b' }}>React Render Error</h1>
          <p style={{ fontSize: '1.2rem', marginBottom: '1rem' }}>{this.state.error?.toString()}</p>
          <pre style={{ background: '#111', padding: '1rem', overflowX: 'auto', color: '#a5d6ff' }}>
            {this.state.errorInfo?.componentStack}
          </pre>
        </div>
      );
    }
    return this.props.children;
  }
}
