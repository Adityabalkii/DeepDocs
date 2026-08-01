import UploadPanel from './components/UploadPanel'

function UploadPage() {
  return (
    <div className="min-h-[calc(100vh-88px)] py-10 px-4">
      <div className="max-w-2xl mx-auto">
        <UploadPanel onUploadSuccess={() => {}} />
      </div>
    </div>
  )
}

export default UploadPage