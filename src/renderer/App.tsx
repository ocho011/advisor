import { useState } from 'react'
import { FileUploadZone } from './components/FileUploadZone'
import { AnalysisPanel } from './components/AnalysisPanel'
import { ResultPanel } from './components/ResultPanel'

function App() {
  const [originalFile, setOriginalFile] = useState<File | null>(null)
  const [targetFile, setTargetFile] = useState<File | null>(null)
  const [isAnalyzing, setIsAnalyzing] = useState(false)
  const [analysisId, setAnalysisId] = useState<string | null>(null)

  const handleAnalyze = async () => {
    if (!originalFile || !targetFile) return
    
    setIsAnalyzing(true)
    setAnalysisId(null)
    
    try {
      const newAnalysisId = await window.api.startAnalysis({
        caseId: 'temp-case',
        originalWorkId: 'original',
        targetWorkId: 'target',
        analysisType: 'text'
      })
      
      setAnalysisId(newAnalysisId)
    } catch (error) {
      console.error('Analysis error:', error)
    } finally {
      setIsAnalyzing(false)
    }
  }

  return (
    <div className="min-h-screen bg-background">
      <header className="border-b border-border bg-background-secondary">
        <div className="container mx-auto px-4 py-4">
          <h1 className="text-2xl font-bold text-text">
            IP Infringement Analyzer
          </h1>
          <p className="text-sm text-text-secondary mt-1">
            지적재산권 침해 판단 도구
          </p>
        </div>
      </header>

      <main className="container mx-auto px-4 py-8">
        <div className="grid grid-cols-2 gap-8 mb-8">
          <FileUploadZone
            title="원저작물"
            description="저작물 파일을 업로드하거나 텍스트를 입력하세요"
            onFileSelect={setOriginalFile}
            selectedFile={originalFile}
          />
          <FileUploadZone
            title="침해 의심물"
            description="비교 대상 파일을 업로드하거나 텍스트를 입력하세요"
            onFileSelect={setTargetFile}
            selectedFile={targetFile}
          />
        </div>

        <div className="flex justify-center mb-8">
          <button
            onClick={handleAnalyze}
            disabled={!originalFile || !targetFile || isAnalyzing}
            className="px-8 py-3 bg-primary text-white rounded-lg font-medium
                     disabled:bg-gray-300 disabled:cursor-not-allowed
                     hover:bg-primary-dark transition-colors"
          >
            {isAnalyzing ? '분석 중...' : '분석 시작'}
          </button>
        </div>

        <AnalysisPanel isVisible={isAnalyzing} />
        <ResultPanel analysisId={analysisId} />
      </main>
    </div>
  )
}

export default App
