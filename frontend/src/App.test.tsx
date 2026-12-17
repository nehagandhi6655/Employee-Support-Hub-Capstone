import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import axios, { type AxiosResponse } from 'axios'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import App from './App'

vi.mock('axios', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
    patch: vi.fn(),
  },
}))

const mockGet = vi.mocked(axios.get)
const mockPost = vi.mocked(axios.post)
let activeRole: 'admin' | 'employee' = 'employee'

function response<T>(data: T): AxiosResponse<T> {
  return {
    data,
    status: 200,
    statusText: 'OK',
    headers: {},
    config: { headers: {} },
  } as AxiosResponse<T>
}

function apiUrl(path: string) {
  return `http://127.0.0.1:8012/api/v1${path}`
}

async function renderSignedInAs(role: 'admin' | 'employee') {
  activeRole = role
  localStorage.setItem('token', 'test-token')
  localStorage.setItem('role', role === 'admin' ? 'employee' : 'admin')
  render(<App />)
  await screen.findByRole('button', { name: /Sign out/ })
}

beforeEach(() => {
  localStorage.clear()
  vi.clearAllMocks()
  activeRole = 'employee'

  mockGet.mockImplementation(async (url) => {
    const requestUrl = String(url)
    if (requestUrl.endsWith('/auth/me')) {
      return response({
        id: 1,
        full_name: 'Test User',
        email: `${activeRole}@example.com`,
        role: activeRole,
        is_active: true,
      })
    }
    if (requestUrl.endsWith('/documents/')) return response([])
    if (requestUrl.endsWith('/monitoring/ai')) {
      return response({
        total_requests: 0,
        successful_requests: 0,
        failed_requests: 0,
        average_latency_ms: null,
        average_retrieval_duration_ms: null,
        input_tokens: null,
        output_tokens: null,
        token_usage_requests: 0,
        estimated_cost: null,
        cost_requests: 0,
        recent_requests: [],
      })
    }
    if (requestUrl.endsWith('/tickets') || requestUrl.endsWith('/tickets/my-tickets')) {
      return response([])
    }
    throw new Error(`Unexpected GET ${requestUrl}`)
  })

  mockPost.mockImplementation(async (url) => {
    const requestUrl = String(url)
    if (requestUrl.endsWith('/ai/ask')) {
      return response({
        answer: 'A prior user-specific answer',
        sources: [],
        supported: true,
      })
    }
    if (requestUrl.endsWith('/documents/upload')) {
      return response({
        document: {
          id: 7,
          processing_status: 'failed',
        },
      })
    }
    throw new Error(`Unexpected POST ${requestUrl}`)
  })
})

afterEach(() => cleanup())

describe('authenticated workflows', () => {
  it.each([
    ['admin', '/tickets'],
    ['employee', '/tickets/my-tickets'],
  ] as const)('loads the %s ticket endpoint with bearer authentication', async (role, endpoint) => {
    await renderSignedInAs(role)

    await waitFor(() => {
      expect(mockGet.mock.calls.some(([url]) => String(url).endsWith(endpoint))).toBe(true)
    })

    const ticketRequest = mockGet.mock.calls.find(([url]) => String(url).endsWith(endpoint))
    expect(ticketRequest?.[0]).toBe(apiUrl(endpoint))
    expect(ticketRequest?.[1]?.headers).toMatchObject({
      Authorization: 'Bearer test-token',
    })
  })

  it('clears AI conversation and stored identity on logout', async () => {
    await renderSignedInAs('employee')
    await waitFor(() => expect(mockGet).toHaveBeenCalledWith(
      apiUrl('/tickets/my-tickets'),
      expect.objectContaining({
        headers: { Authorization: 'Bearer test-token' },
      }),
    ))

    fireEvent.click(screen.getByRole('button', { name: 'AI Policy Assistant' }))
    fireEvent.change(screen.getByRole('textbox', { name: 'Ask a company policy question' }), {
      target: { value: 'A question from the first session' },
    })
    fireEvent.click(screen.getByRole('button', { name: 'Send' }))
    await screen.findByText('A prior user-specific answer')

    fireEvent.click(screen.getByRole('button', { name: /Sign out/ }))
    expect(localStorage.getItem('token')).toBeNull()
    expect(localStorage.getItem('role')).toBeNull()
    expect(await screen.findByRole('heading', { name: 'Sign in to your workspace' })).toBeTruthy()
    expect(screen.queryByText('A question from the first session')).toBeNull()
    expect(screen.queryByText('A prior user-specific answer')).toBeNull()
  })

  it('reports failed document processing as an error, not success', async () => {
    await renderSignedInAs('admin')
    fireEvent.click(await screen.findByRole('button', { name: 'Document Management' }))
    fireEvent.change(screen.getByLabelText('Document title'), {
      target: { value: 'Test Policy' },
    })
    fireEvent.change(screen.getByLabelText('PDF file'), {
      target: {
        files: [new File(['%PDF-test'], 'test.pdf', { type: 'application/pdf' })],
      },
    })
    expect(screen.getByText('test.pdf')).toBeTruthy()
    const uploadForm = screen.getByLabelText('Document title').closest('form')
    if (!uploadForm) throw new Error('Document upload form was not found.')
    fireEvent.submit(uploadForm)

    await waitFor(() => {
      expect(mockPost.mock.calls.some(([url]) => String(url).endsWith('/documents/upload'))).toBe(true)
    })
    expect(await screen.findByText(/Document was uploaded, but processing failed/)).toBeTruthy()
    expect(screen.queryByText('Document uploaded and processed successfully.')).toBeNull()

    const uploadRequest = mockPost.mock.calls.find(([url]) => String(url).endsWith('/documents/upload'))
    expect(uploadRequest?.[0]).toBe(apiUrl('/documents/upload'))
    expect(uploadRequest?.[2]?.headers).toMatchObject({
      Authorization: 'Bearer test-token',
    })
    expect(uploadRequest?.[1]).toBeInstanceOf(FormData)
  })
})
