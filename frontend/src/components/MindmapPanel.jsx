import { useEffect, useState, useCallback } from 'react'
import { ReactFlow, Background, Controls, useNodesState, useEdgesState } from '@xyflow/react'
import '@xyflow/react/dist/style.css'
import { listDocuments, getMindmap } from '../api/documents'

function layoutNodes(rawNodes) {
  const cols = Math.ceil(Math.sqrt(rawNodes.length))
  return rawNodes.map((n, i) => ({
    id: n.id,
    data: { label: n.label, page: n.page },
    position: { x: (i % cols) * 220, y: Math.floor(i / cols) * 140 },
    style: {
      background: '#ede9fe',
      border: '1px solid #a78bfa',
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
    labelStyle: { fontSize: 10, fill: '#6952b3' },
    style: { stroke: '#a78bfa' },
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
    listDocuments().then((data) => setDocuments(data.documents)).catch(console.error)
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
    <div className="glass-panel p-6">
      <h2 className="text-xl font-semibold text-gray-800 mb-4">Mind Map</h2>

      {documents.length === 0 ? (
        <p className="text-gray-500 text-sm">No documents uploaded yet.</p>
      ) : (
        <div className="space-y-3">
          <select
            value={selectedId}
            onChange={(e) => setSelectedId(e.target.value)}
            className="w-full border border-gray-200 rounded-lg px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-deep-400"
          >
            <option value="">Choose a document...</option>
            {documents.map((doc) => (
              <option key={doc.document_id} value={doc.document_id}>{doc.filename}</option>
            ))}
          </select>

          {nodes.length === 0 && (
            <button
              onClick={handleGenerate}
              disabled={!selectedId || status === 'loading'}
              className="bg-gradient-to-br from-deep-500 to-deep-700 text-white px-4 py-2.5 rounded-lg font-medium disabled:opacity-40 hover:opacity-90 transition-opacity"
            >
              {status === 'loading' ? 'Generating...' : 'Generate Mind Map'}
            </button>
          )}
        </div>
      )}

      {status === 'error' && <p className="mt-3 text-sm text-red-600">Error: {error}</p>}

      {nodes.length > 0 && (
        <>
          {selectedNode && (
            <div className="mt-3 bg-deep-100 rounded-lg p-3 text-sm text-gray-800">
              <strong>{selectedNode.label}</strong> — source page {selectedNode.page}
            </div>
          )}
          <div style={{ height: 450 }} className="mt-4 border border-gray-200 rounded-lg overflow-hidden">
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
  )
}

export default MindmapPanel