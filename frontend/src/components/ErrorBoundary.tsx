import { Component, ReactNode } from "react";

interface Props {
  children: ReactNode;
}

interface State {
  hasError: boolean;
}

export class ErrorBoundary extends Component<Props, State> {
  state: State = { hasError: false };

  static getDerivedStateFromError(): State {
    return { hasError: true };
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="min-h-screen flex items-center justify-center">
          <div className="text-center p-8">
            <p className="text-red-600 text-lg font-medium">予期しないエラーが発生しました。</p>
            <button
              className="mt-4 px-4 py-2 bg-primary-600 text-white rounded"
              onClick={() => this.setState({ hasError: false })}
            >
              再試行
            </button>
          </div>
        </div>
      );
    }
    return this.props.children;
  }
}
