import { useState, useEffect } from 'react'

interface ResultPanelProps {
  analysisId: string | null
}

interface AnalysisResult {
  success: boolean
  similarity: number
  algorithm_results: Record<string, number>
  matches: Array<{
    id: string
    match_type: string
    similarity: number
    original_text: string
    target_text: string
  }>
  legal_analysis?: {
    copyrightability: {
      is_copyrightable: boolean
      originality_score: number
      expression_score: number
      protectable_score: number
    }
    similarity: {
      likelihood: string
      verdict: string
    }
  }
  report?: string
}

export function ResultPanel({ analysisId }: ResultPanelProps) {
  const [result, setResult] = useState<AnalysisResult | null>(null)
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    if (!analysisId) return
    
    setLoading(true)
    window.api.getAnalysisResult(analysisId).then((data) => {
      setResult(data)
      setLoading(false)
    })
  }, [analysisId])

  if (!analysisId) return null
  if (loading) return <div className="p-8 text-center">분석 결과 로딩 중...</div>
  if (!result) return null

  const getSimilarityColor = (score: number) => {
    if (score >= 80) return 'text-danger'
    if (score >= 50) return 'text-warning'
    return 'text-success'
  }

  const getSimilarityLabel = (score: number) => {
    if (score >= 80) return '높음'
    if (score >= 50) return '중간'
    return '낮음'
  }

  return (
    <div className="bg-white rounded-lg shadow-lg p-6 mt-8">
      <h2 className="text-2xl font-bold mb-6">분석 결과</h2>
      
      <div className="mb-8">
        <div className="flex items-center justify-between mb-4">
          <span className="text-lg font-medium">종합 유사도</span>
          <span className={`text-3xl font-bold ${getSimilarityColor(result.similarity)}`}>
            {result.similarity.toFixed(1)}%
          </span>
        </div>
        <div className="w-full bg-gray-200 rounded-full h-4">
          <div
            className={`h-4 rounded-full transition-all duration-500 ${
              result.similarity >= 80 ? 'bg-danger' :
              result.similarity >= 50 ? 'bg-warning' : 'bg-success'
            }`}
            style={{ width: `${result.similarity}%` }}
          />
        </div>
        <p className="text-center mt-2 text-gray-600">
          유사성 수준: {getSimilarityLabel(result.similarity)}
        </p>
      </div>

      {result.legal_analysis && (
        <div className="mb-8 p-4 bg-gray-50 rounded-lg">
          <h3 className="text-lg font-semibold mb-4">법적 판단</h3>
          
          <div className="grid grid-cols-2 gap-4 mb-4">
            <div>
              <p className="text-sm text-gray-600">저작물성</p>
              <p className={`font-medium ${
                result.legal_analysis.copyrightability.is_copyrightable ? 'text-success' : 'text-danger'
              }`}>
                {result.legal_analysis.copyrightability.is_copyrightable ? '인정' : '불인정'}
              </p>
            </div>
            <div>
              <p className="text-sm text-gray-600">침해 가능성</p>
              <p className="font-medium">
                {result.legal_analysis.similarity.verdict}
              </p>
            </div>
          </div>
          
          <div className="space-y-2">
            <p className="text-sm">
              <span className="text-gray-600">창작성:</span>{' '}
              {result.legal_analysis.copyrightability.originality_score.toFixed(0)}%
            </p>
            <p className="text-sm">
              <span className="text-gray-600">표현성:</span>{' '}
              {result.legal_analysis.copyrightability.expression_score.toFixed(0)}%
            </p>
          </div>
        </div>
      )}

      <div className="mb-8">
        <h3 className="text-lg font-semibold mb-4">알고리즘별 분석</h3>
        <div className="space-y-3">
          {Object.entries(result.algorithm_results).map(([name, score]) => (
            <div key={name} className="flex items-center justify-between">
              <span className="text-sm capitalize">{name}</span>
              <div className="flex items-center gap-4">
                <div className="w-32 bg-gray-200 rounded-full h-2">
                  <div
                    className="bg-primary h-2 rounded-full"
                    style={{ width: `${score}%` }}
                  />
                </div>
                <span className="text-sm font-medium w-16 text-right">
                  {score.toFixed(1)}%
                </span>
              </div>
            </div>
          ))}
        </div>
      </div>

      {result.matches && result.matches.length > 0 && (
        <div className="mb-8">
          <h3 className="text-lg font-semibold mb-4">유사 구간</h3>
          <div className="space-y-4">
            {result.matches.slice(0, 5).map((match, index) => (
              <div key={match.id} className="p-4 border rounded-lg">
                <div className="flex items-center justify-between mb-2">
                  <span className="font-medium">유사 구간 {index + 1}</span>
                  <span className={`text-sm ${getSimilarityColor(match.similarity)}`}>
                    {match.similarity.toFixed(1)}%
                  </span>
                </div>
                <div className="grid grid-cols-2 gap-4 text-sm">
                  <div className="bg-gray-50 p-2 rounded">
                    <p className="text-gray-500 text-xs mb-1">원본</p>
                    <p>{match.original_text}...</p>
                  </div>
                  <div className="bg-gray-50 p-2 rounded">
                    <p className="text-gray-500 text-xs mb-1">대상</p>
                    <p>{match.target_text}...</p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {result.report && (
        <div className="flex gap-4">
          <button
            onClick={() => {
              const blob = new Blob([result.report!], { type: 'text/markdown' })
              const url = URL.createObjectURL(blob)
              const a = document.createElement('a')
              a.href = url
              a.download = 'analysis-report.md'
              a.click()
            }}
            className="px-4 py-2 bg-primary text-white rounded hover:bg-primary-dark"
          >
            레포트 다운로드 (Markdown)
          </button>
        </div>
      )}
    </div>
  )
}
