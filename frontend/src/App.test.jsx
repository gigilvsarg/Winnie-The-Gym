import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import App from './App'

vi.mock('./components/Test', () => ({
  default: () => <div data-testid="test-screen" />,
}))

describe('<App />', () => {
  it('renders the Test screen', () => {
    render(<App />)

    expect(screen.getByTestId('test-screen')).toBeInTheDocument()
  })
})
