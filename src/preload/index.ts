import { contextBridge, ipcRenderer } from 'electron'
import { electronAPI } from '@electron-toolkit/preload'

export interface AnalysisParams {
  caseId: string
  originalWorkId: string
  targetWorkId: string
  analysisType: 'text' | 'image' | 'code' | 'mixed'
}

export interface AnalysisResult {
  id: string
  status: 'pending' | 'running' | 'completed' | 'failed'
  progress: number
  result?: unknown
  error?: string
}

export interface FileUploadResult {
  fileId: string
  fileName: string
  fileSize: number
  fileType: string
  success: boolean
  error?: string
}

const api = {
  uploadFiles: (files: File[]): Promise<FileUploadResult[]> => 
    ipcRenderer.invoke('file:upload', files),
  
  extractText: (fileId: string): Promise<string> => 
    ipcRenderer.invoke('file:extract-text', fileId),
  
  startAnalysis: (params: AnalysisParams): Promise<string> => 
    ipcRenderer.invoke('analysis:start', params),
  
  getAnalysisProgress: (analysisId: string): Promise<AnalysisResult> => 
    ipcRenderer.invoke('analysis:progress', analysisId),
  
  getAnalysisResult: (analysisId: string): Promise<AnalysisResult> => 
    ipcRenderer.invoke('analysis:result', analysisId),
  
  generateReport: (analysisId: string): Promise<unknown> => 
    ipcRenderer.invoke('report:generate', analysisId),
  
  exportReport: (reportId: string, format: 'pdf' | 'docx'): Promise<string> => 
    ipcRenderer.invoke('report:export', reportId, format),
  
  getCases: () => ipcRenderer.invoke('db:cases:get'),
  createCase: (data: { title: string; description?: string }) => 
    ipcRenderer.invoke('db:case:create', data),
  getWorks: (caseId: string) => ipcRenderer.invoke('db:works:get', caseId),
  createWork: (data: unknown) => ipcRenderer.invoke('db:work:create', data),
}

if (process.contextIsolated) {
  try {
    contextBridge.exposeInMainWorld('electron', electronAPI)
    contextBridge.exposeInMainWorld('api', api)
  } catch (error) {
    console.error(error)
  }
} else {
  // @ts-ignore (define in dts)
  window.electron = electronAPI
  // @ts-ignore (define in dts)
  window.api = api
}
