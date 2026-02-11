import { ipcMain } from 'electron'

export function setupIpcHandlers(): void {
  ipcMain.handle('file:upload', async (_, files: File[]) => {
    console.log('File upload requested:', files)
    return []
  })

  ipcMain.handle('file:extract-text', async (_, fileId: string) => {
    console.log('Text extraction requested:', fileId)
    return ''
  })

  ipcMain.handle('analysis:start', async (_, params) => {
    console.log('Analysis started:', params)
    return 'analysis-id-placeholder'
  })

  ipcMain.handle('analysis:progress', async (_, analysisId: string) => {
    console.log('Progress check:', analysisId)
    return { id: analysisId, status: 'pending', progress: 0 }
  })

  ipcMain.handle('analysis:result', async (_, analysisId: string) => {
    console.log('Result check:', analysisId)
    return {
      id: analysisId,
      success: true,
      similarity: 85.5,
      algorithm_results: {
        levenshtein: 90.2,
        cosine: 82.3,
        jaccard: 75.1,
        sequence: 88.9
      },
      matches: [
        {
          id: 'match_1',
          match_type: 'similar',
          similarity: 92.5,
          original_text: '이것은 테스트 문장입니다. 원저작물의 내용을 담고 있습니다.',
          target_text: '이것은 테스트 문장입니다. 원저작물 내용을 담고 있습니다.'
        }
      ],
      legal_analysis: {
        copyrightability: {
          is_copyrightable: true,
          originality_score: 75.0,
          expression_score: 85.0,
          protectable_score: 80.0
        },
        similarity: {
          likelihood: 'high',
          verdict: '실질적 유사성 높음. 침해 가능성 있음.'
        }
      },
      report: '# 저작권 침해 분석 레포트\n\n## 1. 사건 개요\n분석이 완료되었습니다.'
    }
  })

  ipcMain.handle('report:generate', async (_, analysisId: string) => {
    console.log('Report generation:', analysisId)
    return { success: true }
  })

  ipcMain.handle('report:export', async (_, reportId: string, format: string) => {
    console.log('Export:', reportId, format)
    return '/path/to/export'
  })

  ipcMain.handle('db:cases:get', async () => {
    return []
  })

  ipcMain.handle('db:case:create', async (_, data) => {
    console.log('Create case:', data)
    return { id: 'case-id', ...data }
  })

  ipcMain.handle('db:works:get', async (_, caseId: string) => {
    console.log('Get works for case:', caseId)
    return []
  })

  ipcMain.handle('db:work:create', async (_, data) => {
    console.log('Create work:', data)
    return { id: 'work-id', ...data }
  })
}
