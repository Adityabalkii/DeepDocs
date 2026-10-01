import { useEffect, useState, useCallback } from 'react'
import { ReactFlow, Background, Controls, useNodesState, useEdgesState } from '@xyflow/react'
import '@xyflow/react/dist/style.css'
import { Loader2 } from 'lucide-react'
import { listDocuments, getMindmap } from '../api/documents'

const BUTTON_STYLE = { backgroundColor: '#4f46e5', color: '#ffffff' }
const BUTTON_CLASS =
  'px-5 py-2.5 rounded-lg font-medium text-sm hover:opacity-90 transition-opacity disabled:opacity-40 disabled:cursor-not-allowed'

function layoutNodes(rawNodes) {
  const cols = Math.ceil(Math.sqrt(rawNodes.length))
  return rawNodes.map((n, i) => ({
    id: n.id,
    data: { label: n.label, page: n.page },
    position: { x: (i % cols) * 220, y: Math.floor(i / cols) * 140 },
    style: {
      background: '#eef2ff',
      border: '1px solid #818cf8',
      borderRadius: 8,
      padding: 8,
      fontSize: 12,
      width: 180,
    },
  }))
}

function layoutEdges(rawEdges) {
  return rawEdges.map((e, i) => ({
    id: `e${i}`,
    source: e.source,
    target: e.target,
    label: e.relation,
    labelStyle: { fontSize: 10, fill: '#4f46e5' },
    style: { stroke: '#818cf8' },
  }))
}

function MindmapPanel() {
  const [documents, setDocuments] = useState([])
  const [selectedId, setSelectedId] = useState('')
  const [status, setStatus] = useState('idle')
  const [error, setError] = useState('')
  const [selectedNode, setSelectedNode] = useState(null)

  const [nodes, setNodes, onNodesChange] = useNodesState([])
  const [edges, setEdges, onEdgesChange] = useEdgesState([])

  useEffect(() => {
    listDocuments()
      .then((data) => setDocuments(data.documents))
      .catch(console.error)
  }, [])

  useEffect(() => {
    setNodes([])
    setEdges([])
    setSelectedNode(null)
    setStatus('idle')
  }, [selectedId])

  async function handleGenerate() {
    if (!selectedId) return
    setStatus('loading')
    setError('')
    try {
      const result = await getMindmap(selectedId)
      setNodes(layoutNodes(result.nodes))
      setEdges(layoutEdges(result.edges))
      setStatus('success')
    } catch (err) {
      setError(err.response?.data?.detail || err.message)
      setStatus('error')
    }
  }

  const onNodeClick = useCallback((_, node) => {
    setSelectedNode({ label: node.data.label, page: node.data.page })
  }, [])

  return (
    <div className="max-w-5xl mx-auto px-8 py-10 space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Mind Map</h1>
        <p className="text-sm text-gray-500 mt-1">
          See how the concepts in your document connect. Drag, zoom, and click nodes to explore.
        </p>
      </div>

      {documents.length === 0 ? (
        <div className="card p-10 text-center text-sm text-gray-400">
          Upload a document first.
        </div>
      ) : (
        <div className="card p-6">
          <select
            value={selectedId}
            onChange={(e) => setSelectedId(e.target.value)}
            className="input-field mb-4"
          >
            <option value="">Choose a document...</option>
            {documents.map((doc) => (
              <option key={doc.document_id} value={doc.document_id}>
                {doc.filename}
              </option>
            ))}
          </select>

          {nodes.length === 0 && (
            <button
              onClick={handleGenerate}
              disabled={!selectedId || status === 'loading'}
              className={BUTTON_CLASS}
              style={BUTTON_STYLE}
            >
              {status === 'loading' ? (
                <span className="flex items-center gap-2">
                  <Loader2 className="w-4 h-4 animate-spin" /> Generating...
                </span>
              ) : (
                'Generate Mind Map'
              )}
            </button>
          )}

          {status === 'error' && <p className="mt-3 text-sm text-red-600">{error}</p>}

          {nodes.length > 0 && (
            <>
              {selectedNode && (
                <div
                  className="mb-3 rounded-lg p-3 text-sm text-gray-800"
                  style={{ backgroundColor: '#eef2ff' }}
                >
                  <strong>{selectedNode.label}</strong> — source page {selectedNode.page}
                </div>
              )}
              <div
                style={{ height: 500 }}
                className="border border-gray-200 rounded-lg overflow-hidden"
              >
                <ReactFlow
                  nodes={nodes}
                  edges={edges}
                  onNodesChange={onNodesChange}
                  onEdgesChange={onEdgesChange}
                  onNodeClick={onNodeClick}
                  fitView
                >
                  <Background />
                  <Controls />
                </ReactFlow>
              </div>
            </>
          )}
        </div>
      )}
    </div>
  )
}

export default MindmapPanel