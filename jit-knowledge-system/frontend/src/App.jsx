import { useState, useCallback } from 'react';
import { Upload, FileText, Database, Settings } from 'lucide-react';
import CaseForm from './components/CaseForm';
import KnowledgePanel from './components/KnowledgePanel';
import CitationModal from './components/CitationModal';

export default function App() {
  const [caseContext, setCaseContext] = useState(null);
  const [selectedCitation, setSelectedCitation] = useState(null);
  const [activeField, setActiveField] = useState(null);

  const handleContextChange = useCallback((context) => {
    setCaseContext(context);
  }, []);

  const handleFieldFocus = useCallback((field) => {
    setActiveField(field);
  }, []);

  const handleViewSource = useCallback((citation) => {
    setSelectedCitation(citation);
  }, []);

  const handleCloseModal = useCallback(() => {
    setSelectedCitation(null);
  }, []);

  return (
    <div className="min-h-screen bg-gray-100">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-appian-blue rounded-lg flex items-center justify-center">
                <Database className="h-6 w-6 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-gray-900">
                  JIT Knowledge System
                </h1>
                <p className="text-xs text-gray-500">
                  Appian Case Management Integration
                </p>
              </div>
            </div>

            <nav className="flex items-center gap-4">
              <a
                href="/api/documents"
                target="_blank"
                className="flex items-center gap-2 px-3 py-2 text-sm text-gray-600 hover:text-gray-900 hover:bg-gray-100 rounded-lg transition-colors"
              >
                <FileText className="h-4 w-4" />
                Documents
              </a>
              <a
                href="http://localhost:8000/docs"
                target="_blank"
                className="flex items-center gap-2 px-3 py-2 text-sm text-gray-600 hover:text-gray-900 hover:bg-gray-100 rounded-lg transition-colors"
              >
                <Settings className="h-4 w-4" />
                API Docs
              </a>
            </nav>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Info Banner */}
        <div className="mb-6 p-4 bg-blue-50 border border-blue-200 rounded-lg">
          <div className="flex items-start gap-3">
            <Upload className="h-5 w-5 text-blue-600 mt-0.5" />
            <div>
              <h3 className="text-sm font-semibold text-blue-900">
                Getting Started
              </h3>
              <p className="text-sm text-blue-700 mt-1">
                Upload policy documents via the{' '}
                <a 
                  href="http://localhost:8000/docs#/Documents/upload_document_api_documents_upload_post"
                  target="_blank"
                  className="underline font-medium"
                >
                  API
                </a>{' '}
                or use the sample data script. Then fill in case details to see relevant policies.
              </p>
            </div>
          </div>
        </div>

        {/* Two Column Layout */}
        <div className="grid grid-cols-1 lg:grid-cols-5 gap-6">
          {/* Case Form - 3 columns */}
          <div className="lg:col-span-3">
            <CaseForm
              onContextChange={handleContextChange}
              onFieldFocus={handleFieldFocus}
            />

            {/* Active Field Indicator */}
            {activeField && (
              <div className="mt-4 p-3 bg-gray-50 rounded-lg border border-gray-200">
                <p className="text-sm text-gray-600">
                  <span className="font-medium">Active Field:</span>{' '}
                  <code className="px-2 py-0.5 bg-gray-200 rounded text-xs">
                    {activeField}
                  </code>
                  <span className="text-gray-400 ml-2">
                    — Knowledge panel updates based on this context
                  </span>
                </p>
              </div>
            )}
          </div>

          {/* Knowledge Panel - 2 columns */}
          <div className="lg:col-span-2 lg:h-[calc(100vh-200px)]">
            <KnowledgePanel
              caseContext={caseContext}
              onViewSource={handleViewSource}
            />
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="mt-12 py-6 border-t border-gray-200 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <p className="text-center text-sm text-gray-500">
            JIT Knowledge System v1.0.0 — Context-Aware Document Retrieval for Case Management
          </p>
        </div>
      </footer>

      {/* Citation Modal */}
      {selectedCitation && (
        <CitationModal
          citation={selectedCitation}
          onClose={handleCloseModal}
        />
      )}
    </div>
  );
}
