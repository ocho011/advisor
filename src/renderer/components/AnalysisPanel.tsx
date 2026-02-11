interface AnalysisPanelProps {
  isVisible: boolean
}

export function AnalysisPanel({ isVisible }: AnalysisPanelProps) {
  if (!isVisible) return null

  return (
    <div className="bg-background-secondary rounded-lg p-6">
      <h3 className="text-lg font-semibold text-text mb-4">분석 진행 중</h3>
      <div className="space-y-4">
        <div className="flex items-center">
          <div className="w-4 h-4 border-2 border-primary border-t-transparent 
                        rounded-full animate-spin mr-3" />
          <span className="text-text">텍스트 추출 중...</span>
        </div>
        <div className="w-full bg-gray-200 rounded-full h-2">
          <div className="bg-primary h-2 rounded-full animate-pulse w-1/3" />
        </div>
      </div>
    </div>
  )
}
