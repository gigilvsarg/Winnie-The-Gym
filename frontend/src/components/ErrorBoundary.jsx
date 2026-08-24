import { Component } from 'react'

class ErrorBoundary extends Component {
  state = { hasError: false }

  static getDerivedStateFromError() {
    return { hasError: true }
  }

  componentDidCatch(error, errorInfo) {
    console.error('Render error', { error, errorInfo })
  }

  handleReload = () => {
    window.location.reload()
  }

  render() {
    if (this.state.hasError) {
      return (
        <main className="min-h-screen flex flex-col items-center justify-center gap-4 bg-gray-50 p-4 text-center">
          <h1 className="text-xl font-semibold text-gray-900">Algo salió mal</h1>
          <p className="text-sm text-gray-500">Recarga la página para volver a intentarlo.</p>
          <button
            type="button"
            onClick={this.handleReload}
            className="rounded-lg bg-gray-900 px-4 py-2 text-sm font-medium text-white"
          >
            Recargar
          </button>
        </main>
      )
    }

    return this.props.children
  }
}

export default ErrorBoundary
