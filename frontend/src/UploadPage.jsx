import UploadPanel from './components/UploadPanel'

function UploadPage() {
  return (
    <div className="min-h-screen bg-gray-50 py-10 px-4">
      <div className="max-w-2xl mx-auto">
        <UploadPanel onUploadSuccess={() => {}} />
      </div>
    </div>
  )
}

export default UploadPage