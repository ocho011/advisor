interface FileUploadZoneProps {
  title: string
  description: string
  onFileSelect: (file: File | null) => void
  selectedFile: File | null
}

export function FileUploadZone({
  title,
  description,
  onFileSelect,
  selectedFile
}: FileUploadZoneProps) {
  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    const file = e.dataTransfer.files[0]
    if (file) onFileSelect(file)
  }

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file) onFileSelect(file)
  }

  return (
    <div
      onDrop={handleDrop}
      onDragOver={(e) => e.preventDefault()}
      className="border-2 border-dashed border-border rounded-lg p-8
               hover:border-primary transition-colors bg-background-secondary"
    >
      <h3 className="text-lg font-semibold text-text mb-2">{title}</h3>
      
      {selectedFile ? (
        <div className="bg-white rounded-lg p-4 mb-4">
          <p className="font-medium text-text">{selectedFile.name}</p>
          <p className="text-sm text-text-secondary">
            {(selectedFile.size / 1024).toFixed(1)} KB
          </p>
          <button
            onClick={() => onFileSelect(null)}
            className="text-sm text-danger mt-2 hover:underline"
          >
            제거
          </button>
        </div>
      ) : (
        <>
          <p className="text-text-secondary mb-4">{description}</p>
          <label className="inline-block px-4 py-2 bg-primary text-white 
                          rounded-lg cursor-pointer hover:bg-primary-dark
                          transition-colors">
            파일 선택
            <input
              type="file"
              className="hidden"
              onChange={handleChange}
            />
          </label>
          <p className="text-sm text-text-secondary mt-4">
            또는 파일을 여기에 드래그하세요
          </p>
        </>
      )}
    </div>
  )
}
