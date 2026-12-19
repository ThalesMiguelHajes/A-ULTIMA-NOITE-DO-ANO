import { Component, type ReactNode } from 'react';

export class ErrorBoundary extends Component<{ children: ReactNode }, { error: boolean }> {
  state = { error: false };
  static getDerivedStateFromError() {
    return { error: true };
  }
  render() {
    if (this.state.error)
      return (
        <div className="fatal">
          <h1>Algo não saiu como esperado.</h1>
          <p>Seu progresso está salvo neste aparelho. Tente recarregar a página.</p>
          <button className="btn btn-gold" onClick={() => window.location.reload()}>
            Recarregar
          </button>
        </div>
      );
    return this.props.children;
  }
}
