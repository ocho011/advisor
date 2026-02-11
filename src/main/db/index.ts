import Database from 'better-sqlite3'
import { join } from 'path'
import { app } from 'electron'

let db: Database.Database | null = null

export function getDatabase(): Database.Database {
  if (!db) {
    const dbPath = join(app.getPath('userData'), 'ip-analyzer.db')
    db = new Database(dbPath)
    initializeDatabase(db)
  }
  return db
}

export function closeDatabase(): void {
  if (db) {
    db.close()
    db = null
  }
}

function initializeDatabase(database: Database.Database): void {
  database.exec(`
    CREATE TABLE IF NOT EXISTS cases (
      id TEXT PRIMARY KEY,
      title TEXT NOT NULL,
      description TEXT,
      status TEXT DEFAULT 'draft' CHECK (status IN ('draft', 'analyzing', 'completed', 'archived')),
      created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
      updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS works (
      id TEXT PRIMARY KEY,
      case_id TEXT NOT NULL,
      type TEXT NOT NULL CHECK (type IN ('text', 'image', 'code', 'mixed')),
      role TEXT NOT NULL CHECK (role IN ('original', 'target')),
      title TEXT NOT NULL,
      content TEXT,
      file_path TEXT,
      file_size INTEGER,
      file_hash TEXT,
      metadata TEXT,
      extracted_text TEXT,
      created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
      FOREIGN KEY (case_id) REFERENCES cases(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS analyses (
      id TEXT PRIMARY KEY,
      case_id TEXT NOT NULL,
      original_work_id TEXT NOT NULL,
      target_work_id TEXT NOT NULL,
      type TEXT NOT NULL CHECK (type IN ('text', 'image', 'code', 'mixed')),
      status TEXT DEFAULT 'pending' CHECK (status IN ('pending', 'running', 'completed', 'failed')),
      progress INTEGER DEFAULT 0,
      result TEXT,
      error_message TEXT,
      started_at DATETIME,
      completed_at DATETIME,
      FOREIGN KEY (case_id) REFERENCES cases(id) ON DELETE CASCADE,
      FOREIGN KEY (original_work_id) REFERENCES works(id),
      FOREIGN KEY (target_work_id) REFERENCES works(id)
    );

    CREATE TABLE IF NOT EXISTS analysis_results (
      id TEXT PRIMARY KEY,
      analysis_id TEXT NOT NULL,
      category TEXT NOT NULL CHECK (category IN (
        'copyrightability',
        'substantial_similarity',
        'idea_expression',
        'accessibility'
      )),
      score REAL,
      verdict TEXT,
      details TEXT,
      FOREIGN KEY (analysis_id) REFERENCES analyses(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS reports (
      id TEXT PRIMARY KEY,
      analysis_id TEXT NOT NULL UNIQUE,
      content TEXT NOT NULL,
      html_content TEXT,
      pdf_path TEXT,
      docx_path TEXT,
      generated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
      FOREIGN KEY (analysis_id) REFERENCES analyses(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS settings (
      key TEXT PRIMARY KEY,
      value TEXT,
      updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS analysis_logs (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      analysis_id TEXT,
      level TEXT CHECK (level IN ('info', 'warning', 'error')),
      message TEXT,
      created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    );

    CREATE INDEX IF NOT EXISTS idx_works_case_id ON works(case_id);
    CREATE INDEX IF NOT EXISTS idx_analyses_case_id ON analyses(case_id);
    CREATE INDEX IF NOT EXISTS idx_analysis_results_analysis_id ON analysis_results(analysis_id);
  `)
}
